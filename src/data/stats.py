"""Descriptive statistics of the raw and the cleaned data, for the README.

Usage:
    python -m src.data.stats

Reads   data/raw/kazparc_legal.jsonl.gz, data/raw/SOURCES.json     (import_kazparc.py)
        data/clean/{train,dev,test}.jsonl                            (clean.py / split.py, optional)
Writes  results/data_stats.json          every number below
        results/data_stats.md            the same numbers as Markdown tables (copied into README)
        results/figures/length_legal.svg sentence length of the legal raw data, Kazakh vs Turkish

Tokens are whitespace tokens. They only describe the data; models use their own tokenizers.
The overlap check counts dev/test sentences whose normalized Kazakh source (lowercase, punctuation
removed) also occurs in train. It should be 0 after the group split.
"""
from __future__ import annotations

import gzip
import json
import re
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAW_FILE = Path("data/raw/kazparc_legal.jsonl.gz")
SOURCES = Path("data/raw/SOURCES.json")
CLEAN_DIR = Path("data/clean")
CLEAN_CONFIG = Path("configs/clean.yaml")
OUT_JSON = Path("results/data_stats.json")
OUT_MD = Path("results/data_stats.md")
FIG_PATH = Path("results/figures/length_legal.svg")
LANGS = ("kk", "tr", "en", "ru")
SPLITS = ("train", "dev", "test")


def n_tokens(text: str) -> int:
    return len(text.split())


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()


def read_jsonl(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def describe(rows: list[dict]) -> dict:
    """Row count and token statistics per language."""
    out = {"rows": len(rows)}
    for lang in LANGS:
        lengths = [n_tokens(r[lang]) for r in rows if r.get(lang)]
        if lengths:
            out[f"{lang}_tokens"] = sum(lengths)
            out[f"{lang}_mean"] = round(statistics.fmean(lengths), 2)
            out[f"{lang}_median"] = statistics.median(lengths)
    return out


def raw_stats(raw_file: Path, sources: Path) -> tuple[dict, list[dict]]:
    rows = read_jsonl(raw_file)
    by_split: dict[str, list[dict]] = {}
    for r in rows:
        by_split.setdefault(str(r["official_split"]), []).append(r)
    src = json.loads(sources.read_text(encoding="utf-8")) if sources.exists() else {}
    stats = {
        "legal": describe(rows),
        "legal_per_official_split": {s: describe(v) for s, v in sorted(by_split.items())},
        "corpus_rows_per_domain": src.get("rows_per_domain"),
    }
    return stats, rows


def clean_stats(clean_dir: Path) -> dict | None:
    splits = {}
    for s in SPLITS:
        for suffix in (".jsonl", ".jsonl.gz"):
            if (clean_dir / f"{s}{suffix}").exists():
                splits[s] = read_jsonl(clean_dir / f"{s}{suffix}")
                break
    if not splits:
        return None
    out = {"per_split": {}, "overlap_with_train": {}}
    for split, rows in splits.items():
        groups = {r["group"] for r in rows if r.get("group") is not None}
        leaked = sum(bool(r.get("leaked_in_official_split")) for r in rows)
        out["per_split"][split] = {**describe(rows), "groups": len(groups) or None,
                                   "leaked_in_official_split": leaked}
    if "train" in splits:
        train_keys = {norm(r["kk"]) for r in splits["train"]}
        for split in ("dev", "test"):
            if split in splits:
                rows = splits[split]
                out["overlap_with_train"][split] = {
                    "rows": len(rows), "exact_kk_in_train": sum(norm(r["kk"]) in train_keys for r in rows)}
    return out


def leaked_loose_matches(clean_dir: Path, config: Path, threshold: float = 0.7) -> dict | None:
    """How many leaked / other test rows still have a train row with Jaccard >= threshold.

    Uses the same shingles, MinHash and LSH settings as the split (src/data/split.py). The group split
    removes matches >= 0.8, so this counts the looser template variants that stay in train.
    """
    if not config.exists() or not (clean_dir / "train.jsonl.gz").exists():
        return None
    from src.data.clean import load_config  # noqa: PLC0415
    from src.data.split import near_copies_in_train  # noqa: PLC0415

    cfg = load_config(config)
    train = read_jsonl(clean_dir / "train.jsonl.gz")
    test = read_jsonl(next(p for p in (clean_dir / "test.jsonl.gz", clean_dir / "test.jsonl") if p.exists()))
    leaked = [r for r in test if r.get("leaked_in_official_split")]
    other = [r for r in test if not r.get("leaked_in_official_split")]
    return {"threshold": threshold,
            "leaked": {"rows": len(leaked), "with_match": near_copies_in_train(leaked, train, cfg, threshold)},
            "not_leaked": {"rows": len(other), "with_match": near_copies_in_train(other, train, cfg, threshold)}}


def markdown(stats: dict) -> str:
    raw = stats["raw"]
    lines = ["### Raw data: KazParC legal domain", "",
             "| Official KazParC split | Rows | kk tokens | tr tokens | kk mean len | tr mean len |",
             "|---|---:|---:|---:|---:|---:|"]
    for split, s in [*raw["legal_per_official_split"].items(), ("**all**", raw["legal"])]:
        name = "not in kk-tr split" if split == "None" else split
        lines.append(f"| {name} | {s['rows']:,} | {s['kk_tokens']:,} | {s['tr_tokens']:,} | "
                     f"{s['kk_mean']} | {s['tr_mean']} |")
    if raw.get("corpus_rows_per_domain"):
        total = sum(raw["corpus_rows_per_domain"].values())
        parts = ", ".join(f"{d} {n:,}" for d, n in raw["corpus_rows_per_domain"].items())
        lines += ["", f"Whole corpus: {total:,} rows ({parts}); only legal_docs is used."]
    clean = stats.get("clean")
    if clean:
        lines += ["", "### Cleaned, group-split data", "",
                  "| Split | Rows | Groups | kk mean len | tr mean len | Leaked in official split | kk source also in train |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for split, s in clean["per_split"].items():
            overlap = clean["overlap_with_train"].get(split, {}).get("exact_kk_in_train", "")
            groups = f"{s['groups']:,}" if s.get("groups") else ""
            lines.append(f"| {split} | {s['rows']:,} | {groups} | {s['kk_mean']} | {s['tr_mean']} | "
                         f"{s['leaked_in_official_split']:,} | {overlap} |")
    lines += ["", "Tokens = whitespace tokens. Generated by `python -m src.data.stats`; do not edit by hand."]
    return "\n".join(lines) + "\n"


def plot_lengths(rows: list[dict], path: Path) -> None:
    bins = list(range(0, 101, 4))
    fig, ax = plt.subplots(figsize=(7, 3.2))
    for lang, color, label in (("kk", "#257de0", "Kazakh source"), ("tr", "#f47230", "Turkish reference")):
        values = [min(n_tokens(r[lang]), 100) for r in rows]
        ax.hist(values, bins=bins, weights=[1 / len(values)] * len(values), histtype="step", linewidth=2,
                color=color, label=label)
    ax.set_title(f"Sentence length in the legal raw data (n={len(rows):,}; 100+ grouped at 100)", loc="left",
                 fontsize=11, color="#191919", pad=24)
    ax.legend(frameon=False, fontsize=9, ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0))
    ax.set_xlabel("whitespace tokens per sentence", color="#666666", fontsize=9)
    ax.set_ylabel("share of sentences (4-token bins)", color="#666666", fontsize=9)
    ax.tick_params(colors="#666666", labelsize=9, length=0)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#e5e5e5")
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "kk-tr-legal-mt"
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def main() -> None:
    raw, rows = raw_stats(RAW_FILE, SOURCES)
    stats = {"raw": raw, "clean": clean_stats(CLEAN_DIR)}
    if stats["clean"] is not None:
        stats["clean"]["test_loose_train_match"] = leaked_loose_matches(CLEAN_DIR, CLEAN_CONFIG)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(stats, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_MD.write_text(markdown(stats), encoding="utf-8", newline="\n")
    plot_lengths(rows, FIG_PATH)
    print(markdown(stats))


if __name__ == "__main__":
    main()
