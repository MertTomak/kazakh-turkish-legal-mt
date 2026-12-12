"""Summarize the judge runs: wins, position bias, review share, conflicts, council, kappa.

Reads  results/judge/<a>__vs__<b>/mapping.json and .../<judge>/round{1,2,3}.jsonl
       data/calibration/labels.tsv (optional, for the kappa against humans)
Writes results/judge_summary.json
       results/records/judge_summary.csv   (one row per judge and one for the council)

Run it only after every judge and round is finished: it opens mapping.json.

    python -m src.judge.summarize
    python -m src.judge.summarize --pairs nllb600m_direct:nllb600m_pivot_en nllb600m_ft:nllb600m_direct

Definitions (same as the README):
  decision      round 1 and round 2 pick the same system (or both say tie), otherwise review
  position flip items where the winning text changed after the A/B swap / items judged twice
  review share  items whose decision is review / items judged (flips count as review)
  conflict      round 3 (reference visible) picks another system or tie than the decision
                of rounds 1-2; items already marked review are not counted
  council       majority of the judges' decisions, review without a majority
Kappa is computed by src/eval/calibration.py and src/eval/kappa.py (Batuhan).
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from src.eval import calibration as cal
from src.judge.decisions import is_conflict, to_system

DEFAULT_JUDGES = ["gemini", "groq", "ollama"]


def round_winners(judge_dir: Path, mapping: dict, round_no: int) -> tuple[dict[str, str], int]:
    """({id: system | tie | review}, number of parse failures) for one round."""
    path = judge_dir / f"round{round_no}.jsonl"
    if not path.exists():
        return {}, 0
    rows = cal.read_jsonl(path)
    winners = {r["id"]: to_system(r["verdict"], mapping[f"round{round_no}"][r["id"]]) for r in rows}
    return winners, sum(bool(r.get("parse_failed")) for r in rows)


def judge_extras(judge_dir: Path, mapping: dict) -> dict:
    """Round-wise win counts, review share, conflicts and parse failures of one judge."""
    systems = mapping["systems"]
    rounds, failures = {}, 0
    for n in (1, 2, 3):
        rounds[n], f = round_winners(judge_dir, mapping, n)
        failures += f
    both = sorted(set(rounds[1]) & set(rounds[2]))
    decisions = {i: rounds[1][i] if rounds[1][i] == rounds[2][i] and rounds[1][i] != cal.REVIEW else cal.REVIEW
                 for i in both}
    counts = Counter(decisions.values())
    n = len(decisions)
    decided = counts[systems[0]] + counts[systems[1]]
    all3 = sorted(set(rounds[1]) & set(rounds[2]) & set(rounds[3]))
    conflicts = [i for i in all3 if is_conflict(rounds[1][i], rounds[2][i], rounds[3][i])]
    meta_path = judge_dir / "judge_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    return {
        "judge_code": meta.get("judge"), "vendor": meta.get("vendor"), "model": meta.get("model"),
        "prompt_version": meta.get("prompt_version"),
        "wins": {systems[0]: counts[systems[0]], systems[1]: counts[systems[1]],
                 "tie": counts["tie"], "review": counts[cal.REVIEW]},
        "win_rate_of_decided": ({systems[0]: counts[systems[0]] / decided, systems[1]: counts[systems[1]] / decided}
                                if decided else None),
        "review_share": counts[cal.REVIEW] / n if n else None,
        "per_round": {str(k): dict(Counter(v.values())) for k, v in rounds.items() if v},
        "n_round3": len(rounds[3]), "n_conflicts": len(conflicts), "conflict_ids": conflicts,
        "parse_failures": failures,
    }


def summarize_pair(comp_dir: Path, labels_path: Path, judges: list[str]) -> tuple[dict, list[dict]]:
    result, disagreements = cal.report(comp_dir, labels_path, judges)
    mapping = json.loads((comp_dir / "mapping.json").read_text(encoding="utf-8"))
    for name, stats in result["judges"].items():
        stats.update(judge_extras(comp_dir / name, mapping))
    if "council" in result:
        members = {j: cal.judge_decisions(cal.read_jsonl(comp_dir / j / "round1.jsonl"),
                                          cal.read_jsonl(comp_dir / j / "round2.jsonl"), mapping)[0]
                   for j in result["council"]["members"]}
        verdicts = cal.council(members)
        counts = Counter(verdicts.values())
        a, b = mapping["systems"]
        n = len(verdicts)
        result["council"]["wins"] = {a: counts[a], b: counts[b], "tie": counts["tie"], "review": counts[cal.REVIEW]}
        result["council"]["review_share"] = counts[cal.REVIEW] / n if n else None
        result["council"]["n_items"] = n
    return result, disagreements


def csv_rows(comparison: str, result: dict) -> list[dict]:
    a, b = result["systems"]

    def kappas(block: dict | None) -> tuple:
        vs = (block or {}).get("vs_human") or {}
        return (vs.get("all_labels", {}).get("kappa"), vs.get("systems_only", {}).get("kappa"))

    rows = []
    for name, st in result["judges"].items():
        k_all, k_sys = kappas(st)
        rows.append({"judge": name, "model": st.get("model"), "comparison": comparison, "n_items": st["n"],
                     f"wins_{a}": st["wins"][a], f"wins_{b}": st["wins"][b], "wins_tie": st["wins"]["tie"],
                     "wins_review": st["wins"]["review"], "review_share": st["review_share"],
                     "position_flip_rate": st["position_flip_rate"], "n_conflicts": st["n_conflicts"],
                     "kappa_vs_human": k_all, "kappa_vs_human_systems_only": k_sys})
    if "council" in result:
        c = result["council"]
        k_all, k_sys = kappas(c)
        rows.append({"judge": "council", "model": "+".join(c["members"]), "comparison": comparison,
                     "n_items": c["n_items"], f"wins_{a}": c["wins"][a], f"wins_{b}": c["wins"][b],
                     "wins_tie": c["wins"]["tie"], "wins_review": c["wins"]["review"],
                     "review_share": c["review_share"], "position_flip_rate": None, "n_conflicts": None,
                     "kappa_vs_human": k_all, "kappa_vs_human_systems_only": k_sys})
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    columns: list[str] = []
    for r in rows:
        columns += [c for c in r if c not in columns]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n", restval="")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pairs", nargs="*", default=["nllb600m_direct:nllb600m_pivot_en"],
                   help="comparisons as <a>:<b>")
    p.add_argument("--judges", nargs="*", default=DEFAULT_JUDGES)
    p.add_argument("--judge-root", default="results/judge")
    p.add_argument("--labels", default="data/calibration/labels.tsv")
    p.add_argument("--out", default="results/judge_summary.json")
    p.add_argument("--csv", default="results/records/judge_summary.csv")
    args = p.parse_args(argv)

    summary, rows = {}, []
    for pair in args.pairs:
        a, b = pair.split(":")
        name = cal.comparison_name(a, b)
        comp_dir = Path(args.judge_root) / name
        if not (comp_dir / "mapping.json").exists():
            print(f"skip {name}: no mapping.json")
            continue
        result, _ = summarize_pair(comp_dir, Path(args.labels), args.judges)
        summary[name] = result
        rows += csv_rows(name, result)
        for j, st in result["judges"].items():
            print(f"{name} {j}: flip rate {st['position_flip_rate']}, review {st['review_share']}, "
                  f"conflicts {st['n_conflicts']}, wins {st['wins']}")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_csv(Path(args.csv), rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
