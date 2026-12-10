"""Manual audit of cleaning rules 4 and 5 (plan v5, section 13, Mert item 4).

Step 1, draw a seeded random sample of each rule's decisions and write a sheet to fill in:
    python -m src.data.audit sample
writes data/audit/rule4_length_ratio.tsv (50 of the rows rule 4 flagged) and
data/audit/rule5_numbers.tsv (50 of the rows rule 5 dropped).

Step 2, by hand: for every row set ``really_wrong`` to ``yes`` or ``no`` (``?`` if unsure)
and write a short ``note``. Read the Kazakh meaning from the EN and RU witnesses.
* rule 4: ``yes`` = the Turkish is not a faithful translation (content missing or added),
  ``no`` = a correct translation that is just unusually short or long.
* rule 5: ``yes`` = the numbers really disagree (a reference error),
  ``no`` = a false positive of the number check (same numbers written differently).

Step 3, count:
    python -m src.data.audit summarize
writes data/audit/audit_summary.json ("X of 50 were really wrong", also split by what
happened to the row in the end, for rule 4).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

from src.data.clean import read_jsonl

AUDITS = {
    "rule4_length_ratio": ("4_length_ratio", "flag"),
    "rule5_numbers": ("5_numbers", "drop"),
}
COLUMNS = ["id", "official_split", "detail", "final", "kk", "tr", "en", "ru", "really_wrong", "note"]
ANSWERS = {"yes", "no", "?"}


def read_log(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def final_fate(log: list[dict]) -> dict[str, str]:
    """What happened to each logged row: ``dropped by <rule>`` or ``kept``."""
    fate: dict[str, str] = {}
    for e in log:
        if e["action"] == "drop":
            fate[e["id"]] = f"dropped by {e['rule']}"
    return fate


def sample_rule(log: list[dict], rule: str, action: str, n: int, seed: int) -> list[dict]:
    """``n`` log entries of ``rule``/``action``, seeded, returned in log order."""
    entries = [e for e in log if e["rule"] == rule and e["action"] == action]
    if len(entries) < n:
        raise ValueError(f"only {len(entries)} {rule} {action} entries, need {n}")
    picked = set(random.Random(seed).sample(range(len(entries)), n))
    return [e for i, e in enumerate(entries) if i in picked]


def build_sheet(entries: list[dict], raw: dict[str, dict], fate: dict[str, str]) -> list[dict]:
    rows = []
    for e in entries:
        r = raw[e["id"]]
        rows.append({
            "id": e["id"],
            "official_split": r.get("official_split") or "",
            "detail": e["detail"],
            "final": fate.get(e["id"], "kept"),
            **{lang: (r.get(lang) or "").replace("\t", " ").replace("\n", " ")
               for lang in ("kk", "tr", "en", "ru")},
            "really_wrong": "",
            "note": "",
        })
    return rows


def write_tsv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def read_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def summarize_sheet(rows: list[dict]) -> dict:
    answers = [r["really_wrong"].strip().lower() for r in rows]
    bad = sorted({a for a in answers if a and a not in ANSWERS})   # empty = not labelled yet
    if bad:
        raise ValueError(f"really_wrong must be yes/no/?, found {bad}")
    out = {"n": len(rows), "labelled": sum(a != "" for a in answers), **{
        k: answers.count(k) for k in ("yes", "no", "?")}}
    by_final: dict[str, Counter] = {}
    for r, a in zip(rows, answers):
        by_final.setdefault(r["final"], Counter())[a or "unlabelled"] += 1
    out["by_final"] = {k: dict(v) for k, v in sorted(by_final.items())}
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["sample", "summarize"])
    ap.add_argument("--raw", default="data/raw/kazparc_legal.jsonl.gz")
    ap.add_argument("--log", default="data/clean/cleaning_log.csv")
    ap.add_argument("--out-dir", default="data/audit")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--force", action="store_true", help="overwrite sheets that already exist")
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir)

    if args.step == "sample":
        log = read_log(Path(args.log))
        raw = {str(r["id"]): r for r in read_jsonl(args.raw)}
        fate = final_fate(log)
        for name, (rule, action) in AUDITS.items():
            path = out_dir / f"{name}.tsv"
            if path.exists() and not args.force:
                raise SystemExit(f"{path} exists (labels would be lost); use --force to redraw")
            write_tsv(build_sheet(sample_rule(log, rule, action, args.n, args.seed), raw, fate), path)
            print(f"wrote {path}")
        return

    summary = {"seed": args.seed}
    for name in AUDITS:
        summary[name] = summarize_sheet(read_tsv(out_dir / f"{name}.tsv"))
    with open(out_dir / "audit_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
