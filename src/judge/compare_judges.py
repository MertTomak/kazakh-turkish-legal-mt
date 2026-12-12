"""Agreement between two judge runs on the same comparison (used to choose J1 on dev).

    python -m src.judge.compare_judges --a results/judge_dev/gemini-3.5-flash-lite \
        --b results/judge_dev/gemini-3.8-flash --rounds 1 2

Each root holds <a>__vs__<b>/mapping.json and <a>__vs__<b>/<judge>/round*.jsonl (written by run_judge.py).
With --rounds 1 2 the compared label is the judge decision (same winner twice, else review);
with --rounds 1 it is the round-1 winner. Both runs must use the same A/B mapping for the ids
they share; the winners are compared as system names, so the mapping may differ.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.judge.decisions import consistent_decision, to_system


def winners(root: Path, comparison: str, judge: str, round_no: int) -> dict[str, str]:
    base = root / comparison
    mapping = json.loads((base / "mapping.json").read_text(encoding="utf-8"))
    out = {}
    for line in (base / judge / f"round{round_no}.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["id"]] = to_system(row["verdict"], mapping[f"round{round_no}"][row["id"]])
    return out


def labels(root: Path, comparison: str, judge: str, rounds: list[int]) -> dict[str, str]:
    per_round = [winners(root, comparison, judge, n) for n in rounds]
    ids = set.intersection(*(set(r) for r in per_round))
    if len(rounds) == 1:
        return {i: per_round[0][i] for i in ids}
    return {i: consistent_decision(per_round[0][i], per_round[1][i]) for i in ids}


def compare(a: dict[str, str], b: dict[str, str]) -> dict:
    ids = sorted(set(a) & set(b))
    both = [i for i in ids if a[i] != "review" and b[i] != "review"]
    return {"n": len(ids), "same": sum(a[i] == b[i] for i in ids),
            "both_decided": len(both), "same_when_both_decided": sum(a[i] == b[i] for i in both)}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", required=True, help="root of the first run")
    p.add_argument("--b", required=True, help="root of the second run")
    p.add_argument("--rounds", nargs="+", type=int, default=[1, 2], choices=[1, 2])
    p.add_argument("--comparison", default="nllb600m_direct__vs__nllb600m_pivot_en")
    p.add_argument("--judge", default="gemini", help="judge folder of run --a")
    p.add_argument("--judge-b", help="judge folder of run --b (default: same as --judge)")
    args = p.parse_args(argv)
    la = labels(Path(args.a), args.comparison, args.judge, args.rounds)
    lb = labels(Path(args.b), args.comparison, args.judge_b or args.judge, args.rounds)
    print(json.dumps(compare(la, lb)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
