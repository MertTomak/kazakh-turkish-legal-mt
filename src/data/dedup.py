"""Rule 8: near-duplicate groups and exact duplicates (plan sections 4.2 and 4.3).

Near duplicates: Jaccard similarity of character 5-gram sets of the normalised kk
text. MinHash LSH proposes candidate pairs, the exact Jaccard is then checked, and
connected pairs form a group (union-find). The group id is stored in ``group``.

Leakage: a row gets ``leaked_in_official_split = true`` when it is an official test
row and its group also contains an official train/valid row.

Exact duplicates: of rows with identical (kk, tr), one is kept (an official test copy
if there is one, otherwise the first) and the others are dropped and logged.

Test near copies: every row that is not an official test row but shares a group with
one is dropped and logged as ``8_test_near_copy``. Test is then exactly the official
test rows, and no train/dev row is a near copy of a test row.

The LSH index only proposes candidate pairs (``lsh_threshold``, lower than the
Jaccard threshold so that pairs just above it are not missed); the exact Jaccard
of every candidate decides.

Usage (standalone report of group counts for several thresholds):
    python -m src.data.dedup --input data/clean/cleaned.jsonl.gz
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict

from datasketch import MinHash, MinHashLSH

_NON_WORD = re.compile(r"[^\w\s]")
_SPACES = re.compile(r"\s+")


def normalise_for_dedup(text: str, mask_digits: bool = False) -> str:
    text = _NON_WORD.sub(" ", text.lower())
    if mask_digits:
        text = re.sub(r"\d", "0", text)
    return _SPACES.sub(" ", text).strip()


def shingles(text: str, k: int) -> set[str]:
    if len(text) <= k:
        return {text}
    return {text[i: i + k] for i in range(len(text) - k + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a or b else 1.0


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def minhashes(sets: list[set[str]], num_perm: int, seed: int) -> list[MinHash]:
    out = []
    for s in sets:
        m = MinHash(num_perm=num_perm, seed=seed)
        m.update_batch([x.encode("utf-8") for x in s])
        out.append(m)
    return out


def lsh_threshold_for(threshold: float, cfg_dedup: dict) -> float:
    """Candidate threshold: the configured LSH threshold, and at least 0.2 below ``threshold``."""
    return round(min(cfg_dedup.get("lsh_threshold", threshold - 0.2), threshold - 0.2), 4)


def build_groups(sets: list[set[str]], hashes: list[MinHash], threshold: float,
                 num_perm: int, lsh_threshold: float | None = None) -> list[int]:
    """Group ids 0..G-1, numbered in order of first appearance."""
    lsh = MinHashLSH(threshold=threshold if lsh_threshold is None else lsh_threshold,
                     num_perm=num_perm)
    for i, m in enumerate(hashes):
        lsh.insert(i, m)
    uf = UnionFind(len(sets))
    for i, m in enumerate(hashes):
        for j in lsh.query(m):
            if j > i and jaccard(sets[i], sets[j]) >= threshold:
                uf.union(i, j)
    roots: dict[int, int] = {}
    return [roots.setdefault(uf.find(i), len(roots)) for i in range(len(sets))]


def leak_flags(rows: list[dict], groups: list[int], reference_splits) -> list[bool]:
    seen = {g for r, g in zip(rows, groups) if r["official_split"] in reference_splits}
    return [r["official_split"] == "test" and g in seen for r, g in zip(rows, groups)]


def group_stats(rows: list[dict], groups: list[int], reference_splits,
                leaked: list[bool] | None = None) -> dict:
    """Group sizes and the official-test leak count (recomputed unless ``leaked`` is given)."""
    sizes = Counter(groups)
    if leaked is None:
        leaked = leak_flags(rows, groups, reference_splits)
    n_test = sum(r["official_split"] == "test" for r in rows)
    return {
        "groups": len(sizes),
        "groups_with_2plus_rows": sum(1 for s in sizes.values() if s > 1),
        "rows_in_2plus_groups": sum(s for s in sizes.values() if s > 1),
        "largest_group": max(sizes.values()) if sizes else 0,
        "official_test_rows": n_test,
        "official_test_leaked": sum(leaked),
        "official_test_leaked_pct": round(100 * sum(leaked) / n_test, 2) if n_test else None,
    }


def drop_test_near_copies(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Drop every non-test row whose group contains an official test row."""
    test_groups = {r["group"] for r in rows if r["official_split"] == "test"}
    first_test = {}
    for r in rows:
        if r["official_split"] == "test":
            first_test.setdefault(r["group"], r["id"])
    kept, log = [], []
    for r in rows:
        if r["official_split"] != "test" and r["group"] in test_groups:
            log.append({"id": r["id"], "rule": "8_test_near_copy", "action": "drop",
                        "detail": f"near copy of test row {first_test[r['group']]} "
                                  f"(official {r['official_split'] or 'none'})"})
        else:
            kept.append(r)
    return kept, log


def apply(rows: list[dict], cfg: dict) -> tuple[list[dict], list[dict], dict]:
    """Add ``group`` and ``leaked_in_official_split``; drop exact duplicates and test near copies.

    ``leaked_in_official_split`` is decided once, on all cleaned rows before any row is
    dropped here: it describes KazParC's official split, not ours. Every leak count in
    the reports is the sum of this field.

    Returns (rows, log entries, report).
    """
    d = cfg["dedup"]
    ref = tuple(d["leak_reference_splits"])
    sets = [shingles(normalise_for_dedup(r["kk"], d["mask_digits"]), d["shingle_size"]) for r in rows]
    hashes = minhashes(sets, d["num_perm"], d["seed"])

    report = {"jaccard_threshold": d["jaccard_threshold"],
              "lsh_threshold": lsh_threshold_for(d["jaccard_threshold"], d), "by_threshold": {}}
    groups = None
    for thr in sorted(set(d["report_thresholds"]) | {d["jaccard_threshold"]}):
        g = build_groups(sets, hashes, thr, d["num_perm"], lsh_threshold_for(thr, d))
        report["by_threshold"][str(thr)] = group_stats(rows, g, ref)
        if thr == d["jaccard_threshold"]:
            groups = g

    leaked = leak_flags(rows, groups, ref)
    out = []
    for r, g, lk in zip(rows, groups, leaked):
        r = dict(r)
        r["group"] = g
        r["leaked_in_official_split"] = lk
        out.append(r)

    # exact (kk, tr) duplicates: keep the official test copy if any, else the first one
    by_pair: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(out):
        by_pair[(r["kk"], r["tr"])].append(i)
    drop: dict[int, str] = {}
    for idx in by_pair.values():
        if len(idx) < 2:
            continue
        keeper = next((i for i in idx if out[i]["official_split"] == "test"), idx[0])
        for i in idx:
            if i != keeper:
                drop[i] = out[keeper]["id"]
    log = [{"id": out[i]["id"], "rule": "8_dedup", "action": "drop",
            "detail": f"exact duplicate of {keeper_id} (official {out[i]['official_split']})"}
           for i, keeper_id in sorted(drop.items())]
    kept = [r for i, r in enumerate(out) if i not in drop]
    report["exact_duplicates_dropped"] = len(drop)

    kept, near_log = drop_test_near_copies(kept)
    log += near_log
    report["test_near_copies_dropped"] = len(near_log)
    report["final"] = group_stats(kept, [r["group"] for r in kept], ref,
                                  leaked=[r["leaked_in_official_split"] for r in kept])
    return kept, log, report


def main(argv: list[str] | None = None) -> None:
    from src.data.clean import load_config, read_jsonl  # noqa: PLC0415

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/clean.yaml")
    ap.add_argument("--input", default="data/clean/cleaned.jsonl.gz")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    rows = read_jsonl(args.input)
    _, _, report = apply(rows, cfg)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
