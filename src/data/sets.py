"""Fixed item sets inside the test split (plan v5, section 5).

* calib: 100 test ids for the human labels and judge-human kappa
* judge: 300 test ids for the three LLM judges; judge contains calib

One shuffle of the test ids with seed 13: the first ``calib_size`` are calib, the
first ``judge_size`` are judge. Each file lists its ids in test-file order, one per
line. The sets are written together with test and frozen with it.

Usage (normally called by ``python -m src.data.split``):
    python -m src.data.sets
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

SET_FILES = {"calib": "calib_ids.txt", "judge": "judge_ids.txt"}


def make_sets(test_ids: list[str], seed: int, calib_size: int, judge_size: int) -> dict[str, list[str]]:
    if not calib_size <= judge_size <= len(test_ids):
        raise ValueError(f"need calib_size <= judge_size <= {len(test_ids)} test rows, "
                         f"got {calib_size}, {judge_size}")
    if len(set(test_ids)) != len(test_ids):
        raise ValueError("test ids are not unique")
    order = list(test_ids)
    random.Random(seed).shuffle(order)
    position = {i: n for n, i in enumerate(test_ids)}
    pick = {"calib": order[:calib_size], "judge": order[:judge_size]}
    return {name: sorted(ids, key=position.__getitem__) for name, ids in pick.items()}


def write_sets(test_ids: list[str], cfg: dict) -> dict:
    """Write the id files; return their sizes and SHA256 for the split report."""
    c = cfg["sets"]
    out_dir = Path(c["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {"seed": c["seed"]}
    for name, ids in make_sets(test_ids, c["seed"], c["calib_size"], c["judge_size"]).items():
        data = "".join(i + "\n" for i in ids).encode("utf-8")
        (out_dir / SET_FILES[name]).write_bytes(data)
        report[SET_FILES[name]] = {"ids": len(ids), "sha256": hashlib.sha256(data).hexdigest()}
    return report


def main(argv: list[str] | None = None) -> None:
    from src.data.clean import load_config, read_jsonl  # noqa: PLC0415

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/clean.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    test = read_jsonl(Path(cfg["paths"]["clean_dir"]) / "test.jsonl.gz")
    print(json.dumps(write_sets([r["id"] for r in test], cfg), indent=2))


if __name__ == "__main__":
    main()
