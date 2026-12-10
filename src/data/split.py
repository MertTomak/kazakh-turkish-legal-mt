"""Leak-free group split (plan v5, section 5).

* test  = the official test rows that survive cleaning, and nothing else. Their non-test
  near copies were already dropped by ``dedup.drop_test_near_copies`` (8_test_near_copy).
* train / dev = remaining groups, split 90/10 by group with seed 13
A group never appears in two splits.

Outputs data/clean/{train,dev,test}.jsonl.gz (gzip with mtime 0, so the SHA256 is the
same on every run), data/clean/split_report.json and the item sets in data/sets/.

Usage:
    python -m src.data.split
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from src.data.clean import CLEANED_FILE, load_config, read_jsonl, write_jsonl
from src.data import sets
from src.data.dedup import jaccard, normalise_for_dedup, shingles

# Plan v5, section 11 (file contract)
FIELDS = ["id", "kk", "tr", "en", "ru", "domain", "group", "leaked_in_official_split", "official_split"]
SPLITS = ("train", "dev", "test")
SPLIT_FILES = {name: f"{name}.jsonl.gz" for name in SPLITS}


def make_split(rows: list[dict], cfg: dict) -> tuple[dict[str, list[dict]], dict]:
    s = cfg["split"]
    rng = random.Random(s["seed"])

    by_group: dict[int, list[dict]] = {}
    for r in rows:
        by_group.setdefault(r["group"], []).append(r)

    test_groups = {r["group"] for r in rows if r["official_split"] == "test"}
    mixed = [g for g in test_groups if any(r["official_split"] != "test" for r in by_group[g])]
    if mixed:
        raise ValueError(f"{len(mixed)} test groups still hold non-test rows; "
                         "run dedup.apply (drop_test_near_copies) first")
    rest = sorted(g for g in by_group if g not in test_groups)
    rng.shuffle(rest)

    n_rest = sum(len(by_group[g]) for g in rest)
    target_dev = round(s["dev_fraction"] * n_rest)
    dev_groups, train_groups, n_dev = [], [], 0
    for g in rest:
        if n_dev < target_dev:
            dev_groups.append(g)
            n_dev += len(by_group[g])
        else:
            train_groups.append(g)

    def collect(groups):
        out = [r for g in sorted(groups) for r in by_group[g]]
        return [{k: r.get(k) for k in FIELDS} for r in out]

    splits = {
        "train": collect(train_groups),
        "dev": collect(dev_groups),
        "test": collect(test_groups),
    }
    return splits, build_report(splits, cfg)


def _tokens(rows, lang):
    return sum(len(r[lang].split()) for r in rows)


def near_copies_in_train(test: list[dict], train: list[dict], cfg: dict, threshold: float) -> int:
    """Test rows whose kk has a train row with Jaccard >= threshold (exact check over LSH candidates)."""
    from datasketch import MinHashLSH  # noqa: PLC0415

    from src.data.dedup import lsh_threshold_for, minhashes  # noqa: PLC0415

    d = cfg["dedup"]
    tr_sets = [shingles(normalise_for_dedup(r["kk"], d["mask_digits"]), d["shingle_size"]) for r in train]
    te_sets = [shingles(normalise_for_dedup(r["kk"], d["mask_digits"]), d["shingle_size"]) for r in test]
    tr_hash = minhashes(tr_sets, d["num_perm"], d["seed"])
    te_hash = minhashes(te_sets, d["num_perm"], d["seed"])
    lsh = MinHashLSH(threshold=lsh_threshold_for(threshold, d), num_perm=d["num_perm"])
    for i, m in enumerate(tr_hash):
        lsh.insert(i, m)
    hits = 0
    for s, m in zip(te_sets, te_hash):
        if any(jaccard(s, tr_sets[j]) >= threshold for j in lsh.query(m)):
            hits += 1
    return hits


def build_report(splits: dict[str, list[dict]], cfg: dict) -> dict:
    groups = {k: {r["group"] for r in v} for k, v in splits.items()}
    report: dict = {"seed": cfg["split"]["seed"], "splits": {}}
    for name, rows in splits.items():
        report["splits"][name] = {
            "rows": len(rows),
            "groups": len(groups[name]),
            "kk_tokens": _tokens(rows, "kk"),
            "tr_tokens": _tokens(rows, "tr"),
            "official_split_counts": dict(Counter(r["official_split"] for r in rows)),
        }
    train, test = splits["train"], splits["test"]
    train_kk = {r["kk"] for r in train}
    train_pairs = {(r["kk"], r["tr"]) for r in train}
    report["checks"] = {
        "group_overlap_train_dev": len(groups["train"] & groups["dev"]),
        "group_overlap_train_test": len(groups["train"] & groups["test"]),
        "group_overlap_dev_test": len(groups["dev"] & groups["test"]),
        "test_kk_exact_in_train": sum(r["kk"] in train_kk for r in test),
        "test_pair_exact_in_train": sum((r["kk"], r["tr"]) in train_pairs for r in test),
        "test_rows_not_official_test": sum(r["official_split"] != "test" for r in test),
    }
    for thr in cfg["dedup"]["report_thresholds"]:
        report["checks"][f"test_near_copy_in_train_jaccard_{thr}"] = near_copies_in_train(test, train, cfg, thr)

    # the one leakage number: test rows with leaked_in_official_split (see dedup.apply)
    leaked = sum(bool(r["leaked_in_official_split"]) for r in test)
    report["official_split_leakage"] = {
        "official_test_rows": len(test),
        "leaked": leaked,
        "not_leaked": len(test) - leaked,
        "leaked_pct": round(100 * leaked / len(test), 2) if test else None,
        "reference_splits": cfg["dedup"]["leak_reference_splits"],
        "jaccard_threshold": cfg["dedup"]["jaccard_threshold"],
    }
    return report


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/clean.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    clean_dir = Path(cfg["paths"]["clean_dir"])

    rows = read_jsonl(clean_dir / CLEANED_FILE)
    splits, report = make_split(rows, cfg)
    for name in SPLITS:
        write_jsonl(splits[name], clean_dir / SPLIT_FILES[name])
    report["sha256"] = {SPLIT_FILES[n]: sha256(clean_dir / SPLIT_FILES[n]) for n in SPLITS}
    report["sets"] = sets.write_sets([r["id"] for r in splits["test"]], cfg)
    with open(clean_dir / "split_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: report[k] for k in ("splits", "checks", "official_split_leakage")}, indent=2))


if __name__ == "__main__":
    main()
