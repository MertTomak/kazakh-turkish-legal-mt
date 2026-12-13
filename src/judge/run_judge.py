"""LLM judge runner: one script, three providers, three rounds.

Example:
  python -m src.judge.run_judge --judge gemini --a nllb600m_direct --b nllb600m_pivot_en \
      --split test --ids data/sets/judge_ids.txt --round 1 --vendor Google

Round 1: source + A + B (system names hidden, seeded A/B assignment).
Round 2: same items with A and B swapped, in a fresh request.
Round 3: source + A + B + human reference (same assignment as round 1).
Files: results/judge/<a>__vs__<b>/mapping.json (shared by all judges and the labelling
sheets, made with src.eval.calibration.make_mapping over the first run's ids, so the
first run must use the full --ids file) and .../<judge>/round{1,2,3}.jsonl.
The raw verdicts are stored as displayed (A/B/tie/review). The mapping is only
used to resolve winners after the runs (conflicts.tsv, summarize.py).
"""

from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path

from src.judge.decisions import (
    VERDICTS,
    comparison_name,
    consistent_decision,
    is_conflict,
    make_mapping,
    to_system,
)
from src.judge.providers import JUDGE_CODES, DEFAULT_VENDORS, Provider, QuotaExhausted, TEMPERATURE, build_provider

ROUND3_NOTE = "The reference is a human translation; it can also contain errors."
MAX_RETRIES = 3


class ParseError(ValueError):
    pass


# --------------------------------------------------------------------------- data


def read_jsonl(path: Path) -> list[dict]:
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def find_split_file(data_dir: Path, split: str) -> Path:
    for name in (f"{split}.jsonl.gz", f"{split}.jsonl"):
        if (data_dir / name).exists():
            return data_dir / name
    raise FileNotFoundError(f"no {split}.jsonl(.gz) in {data_dir}")


def read_predictions(pred_dir: Path, system: str, seed: int, split: str, n_rows: int) -> list[str]:
    path = pred_dir / f"{system}__seed{seed}__{split}.txt"
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != n_rows:
        raise ValueError(f"{path}: {len(lines)} lines but the {split} file has {n_rows} rows")
    return lines


def load_items(args) -> tuple[list[dict], dict[str, dict]]:
    """Return (ordered item list, by_id) with kk, reference and both translations."""
    rows = read_jsonl(find_split_file(Path(args.data_dir), args.split))
    pred_a = read_predictions(Path(args.pred_dir), args.a, args.seed_a, args.split, len(rows))
    pred_b = read_predictions(Path(args.pred_dir), args.b, args.seed_b, args.split, len(rows))
    by_id = {
        row["id"]: {"id": row["id"], "source": row["kk"], "reference": row["tr"],
                    "out": {args.a: pa, args.b: pb}}
        for row, pa, pb in zip(rows, pred_a, pred_b)
    }
    if args.ids:
        ids = [l.strip() for l in Path(args.ids).read_text(encoding="utf-8").splitlines() if l.strip()]
        missing = [i for i in ids if i not in by_id]
        if missing:
            raise ValueError(f"{len(missing)} ids not in {args.split}, e.g. {missing[0]}")
    else:
        ids = list(by_id)
    if args.limit:
        ids = ids[: args.limit]
    return [by_id[i] for i in ids], by_id


# ------------------------------------------------------------------------ parsing


def parse_response(text: str, expected_ids: list[str]) -> dict[str, tuple[str, str]]:
    """Parse the judge answer into {id: (verdict, reason)} or raise ParseError."""
    # reasoning models (e.g. qwen3 on Ollama) may put a <think>...</think> block before the answer
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("["), text.rfind("]")
        if start == -1 or end <= start:
            raise ParseError("no JSON list found")
        try:
            data = json.loads(text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise ParseError(f"invalid JSON: {exc}") from exc
    if isinstance(data, dict):
        lists = [v for v in data.values() if isinstance(v, list)]
        data = lists[0] if lists else [data]
    if not isinstance(data, list) or not all(isinstance(d, dict) for d in data):
        raise ParseError("expected a list of objects")
    result: dict[str, tuple[str, str]] = {}
    for obj in data:
        item_id = obj.get("id")
        verdict = str(obj.get("verdict", "")).strip()
        verdict = verdict.upper() if verdict.upper() in ("A", "B") else verdict.lower()
        if verdict not in VERDICTS:
            raise ParseError(f"bad verdict {obj.get('verdict')!r} for {item_id}")
        if item_id in result:
            raise ParseError(f"duplicate id {item_id}")
        result[item_id] = (verdict, str(obj.get("reason", "")).strip())
    if sorted(result, key=str) != sorted(expected_ids):
        raise ParseError("ids in the answer do not match the request")
    return result


# ---------------------------------------------------------------------- the runner


def build_system_prompt(prompt_path: Path, round_no: int) -> str:
    system = prompt_path.read_text(encoding="utf-8").strip()
    if round_no == 3:
        system += "\n" + ROUND3_NOTE
    return system


def build_user_payload(items: list[dict], shown_maps: dict[str, dict[str, str]], round_no: int) -> str:
    payload = []
    for item in items:
        shown = shown_maps[item["id"]]
        entry = {"id": item["id"], "source": item["source"],
                 "A": item["out"][shown["A"]], "B": item["out"][shown["B"]]}
        if round_no == 3:
            entry["reference"] = item["reference"]
        payload.append(entry)
    return json.dumps(payload, ensure_ascii=False)


def call_with_retries(provider: Provider, system: str, user: str, ids: list[str],
                      max_retries: int = MAX_RETRIES) -> tuple[dict[str, tuple[str, str]], int, bool]:
    """Return (parsed answer, number of retries used, parse_failed)."""
    retries = 0
    while True:
        try:
            return parse_response(provider.complete(system, user), ids), retries, False
        except ParseError:
            if retries >= max_retries:
                return {i: ("review", "parse_failure") for i in ids}, retries, True
            retries += 1


def read_round(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    return {r["id"]: r for r in (json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip())}


def ensure_mapping(comp_dir: Path, args, ids: list[str]) -> dict:
    """Load the comparison's mapping.json, or create it (seeded) over the given ids.

    The file is shared by all judges and the labelling sheets, so it is never
    regenerated: every requested id must already be in it.
    """
    path = comp_dir / "mapping.json"
    if path.exists():
        mapping = json.loads(path.read_text(encoding="utf-8"))
        if sorted(mapping["systems"]) != sorted([args.a, args.b]) or mapping["seed"] != args.seed:
            raise SystemExit(f"{path} was made for other systems or another seed; refusing to continue")
        missing = [i for i in ids if i not in mapping["round1"]]
        if missing:
            raise SystemExit(f"{len(missing)} ids are not in {path}, e.g. {missing[0]}")
        return mapping
    mapping = make_mapping(ids, args.a, args.b, args.seed)
    comp_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")
    return mapping


def drop_parse_failed(path: Path) -> int:
    """Remove rows stored as parse failures so a rerun asks for those items again."""
    if not path.exists():
        return 0
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    keep = [r for r in rows if not r.get("parse_failed")]
    if len(keep) != len(rows):
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    return len(rows) - len(keep)


def prompt_sha256(prompt_path: Path) -> str:
    """SHA256 of the prompt with LF line endings, so a Windows (CRLF) checkout gives the same hash."""
    return hashlib.sha256(prompt_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def update_meta(out_dir: Path, args, provider: Provider, prompt_path: Path, n_items: int,
                n_requests: int, n_retries: int) -> None:
    path = out_dir / "judge_meta.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"rounds": {}}
    meta.update({
        "judge": JUDGE_CODES[args.judge], "provider": args.judge, "vendor": args.vendor,
        "model": provider.model, "comparison": args.comparison,
        "prompt_version": prompt_path.stem,
        "prompt_sha256": prompt_sha256(prompt_path),
        "items_per_request": args.batch_size, "temperature": TEMPERATURE,
        "provider_settings": getattr(provider, "settings", lambda: {})(),
    })
    prev = meta["rounds"].get(str(args.round), {"n_requests": 0, "n_parse_retries": 0})
    meta["rounds"][str(args.round)] = {
        "n_items": n_items,
        "n_requests": prev["n_requests"] + n_requests,
        "n_parse_retries": prev["n_parse_retries"] + n_retries,
        "date": dt.date.today().isoformat(),
    }
    path.write_text(json.dumps(meta, indent=1), encoding="utf-8")


def write_conflicts(out_dir: Path, mapping: dict, ids: list[str]) -> int:
    rounds = {n: read_round(out_dir / f"round{n}.jsonl") for n in (1, 2, 3)}
    rows = []
    for item_id in ids:
        if not all(item_id in rounds[n] for n in (1, 2, 3)):
            continue
        winners = [to_system(rounds[n][item_id]["verdict"], mapping[f"round{n}"][item_id]) for n in (1, 2, 3)]
        if is_conflict(*winners):
            rows.append([item_id, *winners, consistent_decision(winners[0], winners[1])])
    with open(out_dir / "conflicts.tsv", "w", encoding="utf-8") as fh:
        fh.write("id\tround1_winner\tround2_winner\tround3_winner\tdecision_r1_r2\n")
        for row in rows:
            fh.write("\t".join(row) + "\n")
    return len(rows)


def run(args, provider: Provider, sleep=time.sleep) -> dict:
    items, _ = load_items(args)
    ids = [i["id"] for i in items]
    comp_dir = Path(args.out_root) / args.comparison
    mapping = ensure_mapping(comp_dir, args, ids)
    out_dir = comp_dir / args.judge
    out_dir.mkdir(parents=True, exist_ok=True)

    prompt_path = Path(args.prompt)
    system = build_system_prompt(prompt_path, args.round)
    round_path = out_dir / f"round{args.round}.jsonl"
    if args.retry_parse_failed:
        drop_parse_failed(round_path)
    done = read_round(round_path)
    todo = [i for i in items if i["id"] not in done]
    random.Random(f"{args.seed}:round{args.round}:{len(done)}").shuffle(todo)
    shown_maps = {i["id"]: mapping[f"round{args.round}"][i["id"]] for i in items}

    n_requests = n_retries = 0
    stopped = None
    for start in range(0, len(todo), args.batch_size):
        chunk = todo[start : start + args.batch_size]
        chunk_ids = [c["id"] for c in chunk]
        user = build_user_payload(chunk, shown_maps, args.round)
        try:
            parsed, retries, failed = call_with_retries(provider, system, user, chunk_ids, args.max_retries)
        except QuotaExhausted as exc:
            stopped = str(exc)
            break
        n_requests += 1 + retries
        n_retries += retries
        with open(round_path, "a", encoding="utf-8") as fh:
            for item_id in chunk_ids:
                verdict, reason = parsed[item_id]
                fh.write(json.dumps({"id": item_id, "verdict": verdict, "reason": reason,
                                     "parse_failed": failed}, ensure_ascii=False) + "\n")
        if args.sleep:
            sleep(args.sleep)

    done = read_round(round_path)
    update_meta(out_dir, args, provider, prompt_path, len(done), n_requests, n_retries)
    n_conflicts = None
    if args.round == 3 and not stopped:
        # all mapped ids, not only this run's: the file must cover every run of the comparison
        n_conflicts = write_conflicts(out_dir, mapping, sorted(mapping["round1"]))
    return {"done": len(set(done) & set(ids)), "total": len(ids), "stopped": stopped,
            "requests": n_requests, "parse_retries": n_retries, "conflicts": n_conflicts}


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--judge", required=True, choices=sorted(JUDGE_CODES))
    p.add_argument("--a", required=True, help="first system name, e.g. nllb600m_direct")
    p.add_argument("--b", required=True, help="second system name, e.g. nllb600m_pivot_en")
    p.add_argument("--split", required=True, choices=["dev", "test"])
    p.add_argument("--ids", help="file with one item id per line (default: whole split)")
    p.add_argument("--round", required=True, type=int, choices=[1, 2, 3])
    p.add_argument("--comparison", help="folder name (default: <a>__vs__<b>)")
    p.add_argument("--model", help="model name (or GEMINI_MODEL / GROQ_MODEL / OLLAMA_MODEL)")
    p.add_argument("--vendor", help="company that made the model, recorded in judge_meta.json")
    p.add_argument("--seed", type=int, default=13, help="seed of the A/B assignment")
    p.add_argument("--seed-a", type=int, default=0, help="seed in the prediction file name of --a")
    p.add_argument("--seed-b", type=int, default=0, help="seed in the prediction file name of --b")
    p.add_argument("--batch-size", type=int, default=10)
    p.add_argument("--max-retries", type=int, default=MAX_RETRIES)
    p.add_argument("--sleep", type=float, default=0.0, help="seconds to wait between requests")
    p.add_argument("--retry-parse-failed", action="store_true",
                   help="drop rows stored as parse failures first, so those items are asked again")
    p.add_argument("--limit", type=int, default=0, help="only the first N ids (smoke tests)")
    p.add_argument("--prompt", default="prompts/judge_v1.txt")
    p.add_argument("--data-dir", default="data/clean")
    p.add_argument("--pred-dir", default="results/predictions")
    p.add_argument("--out-root", default="results/judge")
    args = p.parse_args(argv)
    args.comparison = args.comparison or comparison_name(args.a, args.b)
    args.vendor = args.vendor or DEFAULT_VENDORS.get(args.judge)
    if not args.vendor:
        p.error("--vendor is required for groq and ollama (who made the model, e.g. Meta, Alibaba)")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    provider = build_provider(args.judge, args.model)
    summary = run(args, provider)
    print(json.dumps(summary, indent=1))
    return 2 if summary["stopped"] else 0


if __name__ == "__main__":
    sys.exit(main())
