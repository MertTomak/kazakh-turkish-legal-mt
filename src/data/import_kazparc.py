"""Import the legal domain of KazParC (human-translated part) into data/raw.

KazParC is gated on Hugging Face. Accept its terms at https://huggingface.co/datasets/issai/kazparc,
download these six files from its kazparc/ folder into one local folder:

    01_kazparc_all_entries.csv
    04_kazparc_train_kk_tr.csv  10_kazparc_valid_kk_tr.csv  16_kazparc_test_kk_tr.csv
    14_kazparc_test_kk_en.csv   15_kazparc_test_kk_ru.csv

then run

    python -m src.data.import_kazparc --kazparc <folder>
    python -m src.data.import_kazparc --kazparc <folder> --check   # rebuild and compare checksums

Outputs (data/raw/):
    kazparc_legal.jsonl.gz   every row of the legal_docs domain, one JSON object per line:
                             id, kk, ru, en, tr, domain (unchanged) + official_split, the row's
                             split in KazParC's own kk-tr split (train / valid / test / null)
    SOURCES.json             corpus, license, SHA256 of every downloaded file, rows per domain,
                             official split sizes
    checksums.txt            SHA256 of the two files above

The text is not changed in any way. The file is gzip-compressed with a fixed timestamp, so the same
input always gives the same bytes (uncompressed it is about 103 MB, above GitHub's 100 MB limit).
The synthetic part of KazParC (sync/, Google Translate output) is not used.
"""
import argparse
import csv
import gzip
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT = "kazparc_legal.jsonl.gz"
LEGAL = "legal_docs"
csv.field_size_limit(2**31 - 1)

ALL_ENTRIES = "01_kazparc_all_entries.csv"
SPLIT_FILES = {
    "train": "04_kazparc_train_kk_tr.csv",
    "valid": "10_kazparc_valid_kk_tr.csv",
    "test": "16_kazparc_test_kk_tr.csv",
}
PIVOT_TEST_FILES = ("14_kazparc_test_kk_en.csv", "15_kazparc_test_kk_ru.csv")
FIELDS = ("id", "kk", "ru", "en", "tr", "domain")
SOURCE = {
    "corpus": "KazParC: Kazakh Parallel Corpus (human-translated part; the synthetic SynC part is not used)",
    "url": "https://huggingface.co/datasets/issai/kazparc",
    "paper": "Yeshpanov, Polonskaya, Varol (2024). KazParC: Kazakh Parallel Corpus for Machine Translation. "
             "LREC-COLING 2024, arXiv:2403.19399",
    "license": "CC BY 4.0 (stated in the paper; the Hugging Face card has no license tag, checked 2026-12-07)",
    "kept": f"rows whose domain is {LEGAL}",
}


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_gz_jsonl(path: Path, rows: list[dict]) -> None:
    """gzip JSONL with a fixed timestamp, so the same rows always give the same bytes."""
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz:
        gz.write(data)


def official_split(kazparc: Path, all_ids: set[str]) -> dict[str, str]:
    """id -> official kk-tr split; every id of the split files must exist in the all-entries file."""
    seen: dict[str, str] = {}
    for split, name in SPLIT_FILES.items():
        for r in read_csv(kazparc / name):
            if r["id"] not in all_ids:
                raise ValueError(f"{name}: id {r['id']} is not in {ALL_ENTRIES}")
            if r["id"] in seen:
                raise ValueError(f"id {r['id']} is in both {seen[r['id']]} and {split}")
            seen[r["id"]] = split
    return seen


def build(kazparc: Path, out_dir: Path) -> dict:
    entries = read_csv(kazparc / ALL_ENTRIES)
    missing = set(FIELDS) - set(entries[0])
    if missing:
        raise ValueError(f"{ALL_ENTRIES} lacks columns {sorted(missing)}")
    ids = Counter(r["id"] for r in entries)
    if max(ids.values()) > 1:
        raise ValueError(f"duplicate ids in {ALL_ENTRIES}: {[i for i, c in ids.items() if c > 1][:5]}")
    split_of = official_split(kazparc, set(ids))
    legal = [{**{k: r[k] for k in FIELDS}, "official_split": split_of.get(r["id"])}
             for r in sorted(entries, key=lambda r: r["id"]) if r["domain"] == LEGAL]
    write_gz_jsonl(out_dir / OUTPUT, legal)

    pivot_ids = {name: sorted(r["id"] for r in read_csv(kazparc / name)) for name in PIVOT_TEST_FILES}
    if pivot_ids[PIVOT_TEST_FILES[0]] != pivot_ids[PIVOT_TEST_FILES[1]]:
        raise ValueError("the kk-en and kk-ru test files hold different ids")
    test_ids = sorted(i for i, s in split_of.items() if s == "test")
    sources = {**SOURCE,
               "input_files": {n: {"bytes": (kazparc / n).stat().st_size, "sha256": sha256(kazparc / n)}
                               for n in (ALL_ENTRIES, *SPLIT_FILES.values(), *PIVOT_TEST_FILES)},
               "rows_per_domain": dict(sorted(Counter(r["domain"] for r in entries).items())),
               "official_split_sizes": dict(Counter(split_of.values())),
               "legal_rows": len(legal),
               "legal_official_split_sizes": dict(Counter(str(r["official_split"]) for r in legal)),
               "kk_en_and_kk_ru_test_ids_equal": True,
               "kk_tr_test_ids_equal_to_pivot_test_ids": test_ids == pivot_ids[PIVOT_TEST_FILES[0]]}
    (out_dir / "SOURCES.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = [f"{sha256(out_dir / n)}  {n}" for n in (OUTPUT, "SOURCES.json")]
    (out_dir / "checksums.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return sources


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kazparc", type=Path, required=True, help="folder with the downloaded KazParC CSV files")
    parser.add_argument("--check", action="store_true", help="rebuild into a temporary folder and compare checksums")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            build(args.kazparc, Path(tmp))
            fresh = (Path(tmp) / "checksums.txt").read_text(encoding="utf-8")
        if fresh != (RAW_DIR / "checksums.txt").read_text(encoding="utf-8"):
            sys.exit("--check failed: checksums differ")
        print("--check passed")
        return
    sources = build(args.kazparc, RAW_DIR)
    print(json.dumps({k: sources[k] for k in ("rows_per_domain", "legal_rows", "legal_official_split_sizes",
                                               "kk_tr_test_ids_equal_to_pivot_test_ids")}, indent=1))


if __name__ == "__main__":
    main()
