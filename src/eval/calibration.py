"""Judge calibration: A/B mapping, judge decisions, council vote, human labels and kappa.

One comparison (for example nllb600m_direct vs nllb600m_pivot_en) lives in one folder:

    results/judge/<comparison>/mapping.json            which system is A and B, per round
    results/judge/<comparison>/<judge>/round{1,2,3}.jsonl   {"id": ..., "verdict": "A"|"B"|"tie"|"review", ...}

Verdicts are turned into system names with the mapping of their round, so round 1 and round 2
(A and B swapped) can be compared. A judge's decision on an item is its round-1 choice when
round 2 picks the same system (or both rounds say tie), otherwise "review" (position flip).
The council decision is the majority of the judges' decisions, "review" when there is none.

Human labels (data/calibration/labels.tsv: id, labeler, choice, note) use the round-1 mapping.
Items labelled by two people give the human-human kappa; when the two disagree the item is left
out of the judge-human comparison and listed in the disagreement table.

Usage:
    python -m src.eval.calibration sheets  --a nllb600m_direct --b nllb600m_pivot_en   # labelling sheets
    python -m src.eval.calibration collect                                              # sheets -> labels.tsv
    python -m src.eval.calibration report  --a nllb600m_direct --b nllb600m_pivot_en --judges gemini groq ollama
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from itertools import combinations
from pathlib import Path

from src.eval import kappa as K

TIE, REVIEW = "tie", "review"
POSITIONS = ("A", "B")
LABELERS = ("batuhan", "mert", "zeynep", "gorkem")
MAPPING_SEED = 13
SHEET_SEED = 13
PER_PERSON = 25
OVERLAP = 20
SHEET_COLUMNS = ["id", "kk", "en", "ru", "A", "B", "choice", "note"]


def comparison_name(a: str, b: str) -> str:
    return f"{a}__vs__{b}"


# ------------------------------------------------------------------ mapping

def make_mapping(ids: list[str], sys_a: str, sys_b: str, seed: int = MAPPING_SEED) -> dict:
    """Seeded random A/B assignment for round 1; round 2 swaps it; round 3 repeats round 1."""
    rng = random.Random(seed)
    round1 = {}
    for item in sorted(ids):
        first, second = (sys_a, sys_b) if rng.random() < 0.5 else (sys_b, sys_a)
        round1[item] = {"A": first, "B": second}
    round2 = {i: {"A": m["B"], "B": m["A"]} for i, m in round1.items()}
    return {"systems": [sys_a, sys_b], "seed": seed, "round1": round1, "round2": round2, "round3": round1}


def to_system(verdict: str, positions: dict[str, str]) -> str:
    """'A'/'B' -> system name; 'tie'/'review' stay. Anything else counts as 'review'."""
    verdict = (verdict or "").strip()
    if verdict in POSITIONS:
        return positions[verdict]
    return verdict.lower() if verdict.lower() in (TIE, REVIEW) else REVIEW


# ------------------------------------------------------------------ judges

def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def judge_decisions(round1: list[dict], round2: list[dict], mapping: dict) -> tuple[dict[str, str], dict]:
    """Per-item decision (system name, tie or review) and the position-bias statistics."""
    r1 = {r["id"]: to_system(r["verdict"], mapping["round1"][r["id"]]) for r in round1}
    r2 = {r["id"]: to_system(r["verdict"], mapping["round2"][r["id"]]) for r in round2}
    decisions, flips = {}, 0
    for item in sorted(set(r1) & set(r2)):
        if r1[item] == r2[item]:
            decisions[item] = r1[item]
        else:
            decisions[item] = REVIEW
            flips += 1
    n = len(decisions)
    stats = {"n": n, "position_flips": flips, "position_flip_rate": flips / n if n else None,
             "missing_round2": len(set(r1) - set(r2)), "decisions": dict(Counter(decisions.values()))}
    return decisions, stats


def council(decisions_by_judge: dict[str, dict[str, str]]) -> dict[str, str]:
    """Majority of the judges' decisions per item; 'review' without a strict majority."""
    items = set.intersection(*(set(d) for d in decisions_by_judge.values())) if decisions_by_judge else set()
    out = {}
    for item in sorted(items):
        votes = Counter(d[item] for d in decisions_by_judge.values())
        label, count = votes.most_common(1)[0]
        out[item] = label if count > len(decisions_by_judge) / 2 else REVIEW
    return out


# ------------------------------------------------------------------ humans

def load_labels(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r.get("choice", "").strip()]


def human_reference(labels: list[dict], mapping: dict) -> tuple[dict[str, str], list[tuple[str, str]], list[dict]]:
    """(reference label per item, label pairs of double-labelled items, double-labelled disagreements)."""
    by_item: dict[str, list[dict]] = {}
    for r in labels:
        by_item.setdefault(r["id"], []).append(r)
    reference, pairs, disagreements = {}, [], []
    for item, rows in sorted(by_item.items()):
        systems = [to_system(r["choice"], mapping["round1"][item]) for r in rows]
        if len(systems) == 1:
            reference[item] = systems[0]
            continue
        pairs.append((systems[0], systems[1]))
        if systems[0] == systems[1]:
            reference[item] = systems[0]
        else:
            disagreements.append({"id": item, "labels": {r["labeler"]: s for r, s in zip(rows, systems)},
                                  "notes": {r["labeler"]: r.get("note", "") for r in rows}})
    return reference, pairs, disagreements


# ------------------------------------------------------------------ report

def compare(ref: dict[str, str], other: dict[str, str]) -> dict:
    items = sorted(set(ref) & set(other))
    a, b = [ref[i] for i in items], [other[i] for i in items]
    out = {"all_labels": K.summary(a, b)}
    decided = [(x, y) for x, y in zip(a, b) if x not in (TIE, REVIEW) and y not in (TIE, REVIEW)]
    out["systems_only"] = K.summary([x for x, _ in decided], [y for _, y in decided])
    return out


def report(judge_dir: Path, labels_path: Path, judges: list[str]) -> tuple[dict, list[dict]]:
    mapping = json.loads((judge_dir / "mapping.json").read_text(encoding="utf-8"))
    decisions, judge_stats = {}, {}
    for j in judges:
        jd = judge_dir / j
        if (jd / "round1.jsonl").exists() and (jd / "round2.jsonl").exists():
            decisions[j], judge_stats[j] = judge_decisions(read_jsonl(jd / "round1.jsonl"),
                                                           read_jsonl(jd / "round2.jsonl"), mapping)
    result: dict = {"systems": mapping["systems"], "judges": judge_stats, "inter_judge": {}}
    for x, y in combinations(sorted(decisions), 2):
        result["inter_judge"][f"{x}|{y}"] = compare(decisions[x], decisions[y])
    if len(decisions) >= 2:
        result["council"] = {"members": sorted(decisions), "decisions": dict(Counter(council(decisions).values()))}

    rows: list[dict] = []
    if labels_path.exists():
        ref, pairs, disagreements = human_reference(load_labels(labels_path), mapping)
        result["human"] = {"n_items": len(ref) + len(disagreements), "n_double": len(pairs),
                           "human_human": K.summary([p[0] for p in pairs], [p[1] for p in pairs]),
                           "double_disagreements": disagreements}
        for j, d in decisions.items():
            result["judges"][j]["vs_human"] = compare(ref, d)
        if "council" in result:
            result["council"]["vs_human"] = compare(ref, council(decisions))
        team = council(decisions) if len(decisions) >= 2 else {}
        for item in sorted(ref):
            judged = {j: decisions[j].get(item) for j in decisions}
            if any(v is not None and v != ref[item] for v in judged.values()):
                rows.append({"id": item, "human": ref[item], **judged, "council": team.get(item, "")})
    return result, rows


# ------------------------------------------------------------------ labelling sheets

def assign(ids: list[str], labelers=LABELERS, per_person: int = PER_PERSON, overlap: int = OVERLAP,
           seed: int = SHEET_SEED) -> dict[str, list[str]]:
    """Each labeler gets per_person items; the first `overlap` items are also given to the next labeler."""
    if len(ids) < per_person * len(labelers):
        raise ValueError(f"need {per_person * len(labelers)} ids, got {len(ids)}")
    pool = sorted(ids)
    random.Random(seed).shuffle(pool)
    blocks = {name: pool[k * per_person:(k + 1) * per_person] for k, name in enumerate(labelers)}
    extra = overlap // len(labelers)
    out = {name: list(block) for name, block in blocks.items()}
    for k, name in enumerate(labelers):
        out[labelers[(k + 1) % len(labelers)]] += blocks[name][:extra]
    return out


def write_sheets(assignment: dict[str, list[str]], rows_by_id: dict[str, dict], hyps: dict[str, dict[str, str]],
                 mapping: dict, out_dir: Path) -> None:
    """One TSV per labeler: source, witnesses (en, ru) and A/B in the round-1 order. No reference, no judge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, ids in assignment.items():
        with open(out_dir / f"{name}.tsv", "w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(SHEET_COLUMNS)
            for item in sorted(ids):
                pos, r = mapping["round1"][item], rows_by_id[item]
                w.writerow([item, r["kk"], r.get("en", ""), r.get("ru", ""),
                            hyps[pos["A"]][item], hyps[pos["B"]][item], "", ""])


def collect(sheet_dir: Path, out_path: Path) -> int:
    rows = []
    for sheet in sorted(sheet_dir.glob("*.tsv")):
        with open(sheet, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                choice = r["choice"].strip()
                if choice:
                    if choice not in (*POSITIONS, TIE, REVIEW):
                        raise ValueError(f"{sheet.name} {r['id']}: choice must be A, B, tie or review, got {choice!r}")
                    rows.append([r["id"], sheet.stem, choice, r.get("note", "").strip()])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "labeler", "choice", "note"])
        w.writerows(sorted(rows))
    return len(rows)


# ------------------------------------------------------------------ cli

def _read_split(path: Path) -> dict[str, dict]:
    from src.eval.evaluate import read_jsonl as read_any  # noqa: PLC0415 (handles .jsonl and .jsonl.gz)
    return {r["id"]: r for r in read_any(path)}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["sheets", "collect", "report"])
    p.add_argument("--a", default="nllb600m_direct")
    p.add_argument("--b", default="nllb600m_pivot_en")
    p.add_argument("--judges", nargs="*", default=["gemini", "groq", "ollama"])
    p.add_argument("--calib-ids", default="data/sets/calib_ids.txt")
    p.add_argument("--data-dir", default="data/clean")
    p.add_argument("--pred-dir", default="results/predictions")
    p.add_argument("--judge-root", default="results/judge")
    p.add_argument("--sheet-dir", default="data/calibration/sheets")
    p.add_argument("--labels", default="data/calibration/labels.tsv")
    p.add_argument("--out-dir", default="results/calibration")
    args = p.parse_args(argv)
    judge_dir = Path(args.judge_root) / comparison_name(args.a, args.b)

    if args.command == "sheets":
        from src.eval.evaluate import load_split, read_predictions, split_path  # noqa: PLC0415
        ids = [i.strip() for i in Path(args.calib_ids).read_text(encoding="utf-8").split() if i.strip()]
        test = load_split(args.data_dir, "test")
        order = [r["id"] for r in test]
        hyps = {s: dict(zip(order, read_predictions(Path(args.pred_dir) / f"{s}__seed0__test.txt")))
                for s in (args.a, args.b)}
        mapping_path = judge_dir / "mapping.json"
        if not mapping_path.exists():
            raise SystemExit(f"{mapping_path} is missing: the judge script writes it (make_mapping) first")
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
        write_sheets(assign(ids), {r["id"]: r for r in test}, hyps, mapping, Path(args.sheet_dir))
        print(f"sheets for {len(LABELERS)} labelers -> {args.sheet_dir} (from {split_path(args.data_dir, 'test')})")
    elif args.command == "collect":
        n = collect(Path(args.sheet_dir), Path(args.labels))
        print(f"{n} labels -> {args.labels}")
    else:
        result, rows = report(judge_dir, Path(args.labels), args.judges)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        name = comparison_name(args.a, args.b)
        (out_dir / f"{name}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
        with open(out_dir / f"{name}_disagreements.tsv", "w", encoding="utf-8", newline="\n") as f:
            cols = ["id", "human", *sorted(result["judges"]), "council"]
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        for j, st in result["judges"].items():
            k = (st.get("vs_human") or {}).get("all_labels", {}).get("kappa")
            print(f"{j}: flip rate {st['position_flip_rate']}, kappa vs human {k}")


if __name__ == "__main__":
    main()
