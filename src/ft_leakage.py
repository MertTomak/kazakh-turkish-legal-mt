"""Loose train matches of the test set inside the fine-tuning sample of nllb600m_ft.

The split removes near-copies with Jaccard >= 0.8, and results/data_stats.json counts the looser
matches (>= 0.7) against the whole train split. nllb600m_ft was trained on a seeded subsample of that
split, so this counts the same matches against the rows the model actually saw. It uses the same
subsample as src.finetune_nllb and the same shingles, MinHash and LSH settings as src.data.split.

    python -m src.ft_leakage --seed 13 --max-train-rows 12000

Output: results/ft_train_loose_match__seed<seed>.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable, Sequence

from src import translate_nllb as tn
from src.finetune_nllb import subsample

THRESHOLD = 0.7
TRAIN = Path("data/clean/train.jsonl.gz")
TEST = Path("data/clean/test.jsonl.gz")
CLEAN_CONFIG = Path("configs/clean.yaml")
OUT_DIR = Path("results")

Counter = Callable[[list[dict], list[dict], dict, float], int]


def count_matches(train: Sequence[dict], test: Sequence[dict], cfg: dict, threshold: float = THRESHOLD,
                  counter: Counter | None = None) -> dict:
    """Leaked and other test rows with at least one train row at Jaccard >= threshold."""
    if counter is None:
        from src.data.split import near_copies_in_train as counter  # noqa: PLC0415
    leaked = [r for r in test if r.get("leaked_in_official_split")]
    other = [r for r in test if not r.get("leaked_in_official_split")]
    return {"leaked": {"rows": len(leaked), "with_match": counter(leaked, list(train), cfg, threshold)},
            "not_leaked": {"rows": len(other), "with_match": counter(other, list(train), cfg, threshold)}}


def report(train: Sequence[dict], test: Sequence[dict], cfg: dict, seed: int, max_train_rows: int | None,
           counter: Counter | None = None) -> dict:
    sample = subsample(train, max_train_rows, seed)
    return {"system": "nllb600m_ft", "seed": seed, "threshold": THRESHOLD,
            "train_rows": len(train), "sample_rows": len(sample),
            "full_train": count_matches(train, test, cfg, THRESHOLD, counter),
            "ft_sample": count_matches(sample, test, cfg, THRESHOLD, counter)}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--max-train-rows", type=int, default=12000)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)

    from src.data.clean import load_config  # noqa: PLC0415

    out = report(tn.read_jsonl(TRAIN), tn.read_jsonl(TEST), load_config(CLEAN_CONFIG), args.seed,
                 args.max_train_rows)
    path = args.out_dir / f"ft_train_loose_match__seed{args.seed}.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path}: ft sample leaked {out['ft_sample']['leaked']['with_match']}/"
          f"{out['ft_sample']['leaked']['rows']}, other {out['ft_sample']['not_leaked']['with_match']}/"
          f"{out['ft_sample']['not_leaked']['rows']}")


if __name__ == "__main__":
    main()
