"""Paired bootstrap test between two systems on the same split.

Usage:
    python -m src.eval.compare --a nllb600m_ft_clean --seed-a 42 --b nllb600m --split test --final

Output: results/comparisons/<a>__seed<sa>__vs__<b>__seed<sb>__<split>.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.eval.bootstrap import N_RESAMPLES, SEED, paired_bootstrap
from src.eval.evaluate import is_test_split, load_split, read_predictions, run_name
from src.eval.metrics import METRIC_NAMES, make_metric


def compare(args: argparse.Namespace) -> dict:
    if is_test_split(args.split) and not args.final:
        raise SystemExit(f"refusing to read {args.split} without --final")
    refs = [r["tr"] for r in load_split(args.data_dir, args.split)]
    name_a = run_name(args.a, args.seed_a, args.split)
    name_b = run_name(args.b, args.seed_b, args.split)
    hyps_a = read_predictions(Path(args.pred_dir) / f"{name_a}.txt")
    hyps_b = read_predictions(Path(args.pred_dir) / f"{name_b}.txt")
    for name, hyps in ((name_a, hyps_a), (name_b, hyps_b)):
        if len(hyps) != len(refs):
            raise SystemExit(f"{name}: {len(hyps)} lines, expected {len(refs)}")

    result = {
        "a": name_a,
        "b": name_b,
        "split": args.split,
        "tests": {m: paired_bootstrap(make_metric(m), hyps_a, hyps_b, refs, args.n_bootstrap, SEED)
                  for m in METRIC_NAMES},
    }
    out = Path(args.out_dir) / f"{name_a}__vs__{args.b}__seed{args.seed_b}__{args.split}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    return result


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", required=True)
    p.add_argument("--seed-a", type=int, default=0)
    p.add_argument("--b", required=True)
    p.add_argument("--seed-b", type=int, default=0)
    p.add_argument("--split", required=True, help="dev or test")
    p.add_argument("--final", action="store_true")
    p.add_argument("--data-dir", default="data/clean")
    p.add_argument("--pred-dir", default="results/predictions")
    p.add_argument("--out-dir", default="results/comparisons")
    p.add_argument("--n-bootstrap", type=int, default=N_RESAMPLES)
    result = compare(p.parse_args(argv))
    for m, t in result["tests"].items():
        print(f"{m}: delta {t['delta']:+.2f} [{t['ci95'][0]:+.2f}, {t['ci95'][1]:+.2f}]  p={t['p_value']:.3f}")


if __name__ == "__main__":
    main()
