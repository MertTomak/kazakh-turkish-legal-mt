"""Where does the English pivot go wrong? (plan v5: Görkem item 5, template in appendix G)

The pivot route is kk -> en -> tr. KazParC also has a human English translation of every
sentence, so the English step can be checked on its own: our English (saved by
translate_nllb as <run>.en.txt) is compared with the human English.

    python -m src.pivot_analysis steps --split dev
        per-step scores -> results/pivot_steps__dev.json
    python -m src.pivot_analysis sheet --split dev
        30-item labelling sheet -> results/error_analysis_pivot__dev.tsv

`steps` reports the English step (ours vs human English), the final Turkish of both routes,
and how the final pivot score moves with the English step (Spearman correlation and quartile
buckets). `sheet` draws items (seed 13) among the pivot outputs scored below the split's
median, so most of them contain an error, and leaves the appendix G columns empty for a
person to fill: source_evidence, error_type, severity, pivot_step, note. The scores in the
sheet only help the labeller; the labels are human judgements.

Both commands read reference translations, so on test they need --final, like evaluate.py.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

import numpy as np

from src.eval.metrics import corpus_score, make_metric
from src.translate_nllb import (
    DATA_DIR, PRED_DIR, intermediate_path, prediction_path, read_jsonl, split_path, system_name,
)

RESULTS_DIR = Path("results")
SAMPLE_SEED = 13
N_ITEMS = 30
SEED = 0  # pretrained baselines are deterministic

ERROR_TYPES = ("polarity", "omission", "addition", "term", "number", "role", "fluency")
SEVERITIES = ("major", "minor")
PIVOT_STEPS = ("en", "tr", "both", "none")
LABEL_COLUMNS = ("source_evidence", "error_type", "severity", "pivot_step", "note")
SHEET_COLUMNS = ("id", "system", "kk", "en_human", "en_pivot", "tr_ref", "tr_pivot", "tr_direct",
                 "chrf_en_step", "chrf_pivot", "chrf_direct") + LABEL_COLUMNS


def read_lines(path: Path) -> list[str]:
    if not path.exists():
        raise SystemExit(f"{path} not found: run src.translate_nllb for this split first")
    return path.read_text(encoding="utf-8").splitlines()


def load_split(split: str, data_dir: Path = DATA_DIR, pred_dir: Path = PRED_DIR) -> dict:
    """Rows of the split and the three outputs, checked to have one line per row."""
    rows = read_jsonl(split_path(split, data_dir))
    pivot = prediction_path(system_name("pivot_en"), SEED, split, pred_dir)
    out = {
        "rows": rows,
        "en_pivot": read_lines(intermediate_path(pivot, "en")),
        "tr_pivot": read_lines(pivot),
        "tr_direct": read_lines(prediction_path(system_name("direct"), SEED, split, pred_dir)),
    }
    for key in ("en_pivot", "tr_pivot", "tr_direct"):
        if len(out[key]) != len(rows):
            raise SystemExit(f"{key}: {len(out[key])} lines for {len(rows)} rows of {split}")
    if any(not r.get("en") for r in rows):
        raise SystemExit(f"{split}: some rows have no human English")
    return out


def sentence_chrf(hyps: list[str], refs: list[str]) -> np.ndarray:
    metric = make_metric("chrfpp")
    return np.array([metric.sentence_score(h, [r]).score for h, r in zip(hyps, refs)])


def average_ranks(x: np.ndarray) -> np.ndarray:
    """Ranks 1..n, ties get the mean of their ranks."""
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    sorted_x = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and sorted_x[j + 1] == sorted_x[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra, rb = average_ranks(np.asarray(a, float)), average_ranks(np.asarray(b, float))
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def quartile_buckets(step: np.ndarray, pivot: np.ndarray, direct: np.ndarray) -> list[dict]:
    """Rows split into four equal groups by the English-step score, lowest first."""
    order = np.argsort(step, kind="mergesort")
    out = []
    for q, idx in enumerate(np.array_split(order, 4), start=1):
        if len(idx) == 0:
            continue
        out.append({
            "quartile": q,
            "n": int(len(idx)),
            "en_step_chrf_range": [round(float(step[idx].min()), 2), round(float(step[idx].max()), 2)],
            "mean_chrf_pivot": round(float(pivot[idx].mean()), 2),
            "mean_chrf_direct": round(float(direct[idx].mean()), 2),
            "share_pivot_better": round(float((pivot[idx] > direct[idx]).mean()), 3),
        })
    return out


def step_report(data: dict, split: str) -> dict:
    rows = data["rows"]
    en_ref = [r["en"] for r in rows]
    tr_ref = [r["tr"] for r in rows]
    chrf, bleu = make_metric("chrfpp"), make_metric("bleu")
    step = sentence_chrf(data["en_pivot"], en_ref)
    pivot = sentence_chrf(data["tr_pivot"], tr_ref)
    direct = sentence_chrf(data["tr_direct"], tr_ref)

    def corpus(hyps, refs):
        return {"chrF++": round(corpus_score(chrf, hyps, refs), 2), "BLEU": round(corpus_score(bleu, hyps, refs), 2)}

    return {
        "split": split,
        "n_items": len(rows),
        "en_step": corpus(data["en_pivot"], en_ref),
        "pivot_final": corpus(data["tr_pivot"], tr_ref),
        "direct_final": corpus(data["tr_direct"], tr_ref),
        "spearman_en_step_vs_pivot_final": round(spearman(step, pivot), 3),
        "share_pivot_better_sentence": round(float((pivot > direct).mean()), 3),
        "by_en_step_quartile": quartile_buckets(step, pivot, direct),
        "note": "chrF++ per sentence (sacreBLEU, word_order=2). en_step = our English vs KazParC's human English.",
    }


def pick_items(pivot_scores: np.ndarray, n: int = N_ITEMS, seed: int = SAMPLE_SEED) -> list[int]:
    """n row indices drawn (seeded) among the rows whose pivot score is below the median."""
    median = float(np.median(pivot_scores))
    pool = [i for i, s in enumerate(pivot_scores) if s < median]
    if len(pool) < n:
        raise SystemExit(f"only {len(pool)} rows below the median, {n} asked")
    return sorted(random.Random(seed).sample(pool, n))


def sheet_rows(data: dict, idx: list[int]) -> list[dict]:
    rows = data["rows"]
    step = sentence_chrf([data["en_pivot"][i] for i in idx], [rows[i]["en"] for i in idx])
    pivot = sentence_chrf([data["tr_pivot"][i] for i in idx], [rows[i]["tr"] for i in idx])
    direct = sentence_chrf([data["tr_direct"][i] for i in idx], [rows[i]["tr"] for i in idx])
    out = []
    for k, i in enumerate(idx):
        r = rows[i]
        out.append({
            "id": r["id"], "system": system_name("pivot_en"), "kk": r["kk"], "en_human": r["en"],
            "en_pivot": data["en_pivot"][i], "tr_ref": r["tr"], "tr_pivot": data["tr_pivot"][i],
            "tr_direct": data["tr_direct"][i], "chrf_en_step": f"{step[k]:.1f}",
            "chrf_pivot": f"{pivot[k]:.1f}", "chrf_direct": f"{direct[k]:.1f}",
            **{c: "" for c in LABEL_COLUMNS},
        })
    return out


def write_sheet(path: Path, items: list[dict], force: bool = False) -> None:
    if path.exists() and not force:
        raise SystemExit(f"{path} exists and may hold labels; pass --force to overwrite it")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SHEET_COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for item in items:
            w.writerow({k: " ".join(str(v).split()) for k, v in item.items()})


def check_labels(path: Path) -> list[str]:
    """Problems in a filled sheet: unknown error types, severities or pivot steps, empty labels."""
    problems = []
    with path.open(encoding="utf-8", newline="") as f:
        for n, row in enumerate(csv.DictReader(f, delimiter="\t"), start=2):
            types = [t.strip() for t in row["error_type"].split(",") if t.strip()]
            if not types:
                problems.append(f"line {n} ({row['id']}): error_type is empty")
            for t in types:
                if t not in ERROR_TYPES + ("none",):
                    problems.append(f"line {n} ({row['id']}): unknown error_type {t!r}")
            if types != ["none"] and row["severity"] not in SEVERITIES:
                problems.append(f"line {n} ({row['id']}): severity must be one of {SEVERITIES}")
            if row["pivot_step"] not in PIVOT_STEPS:
                problems.append(f"line {n} ({row['id']}): pivot_step must be one of {PIVOT_STEPS}")
    return problems


def label_summary(path: Path) -> dict:
    counts: dict[str, dict[str, int]] = {"error_type": {}, "severity": {}, "pivot_step": {}}
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for row in rows:
        for t in [t.strip() for t in row["error_type"].split(",") if t.strip()]:
            counts["error_type"][t] = counts["error_type"].get(t, 0) + 1
        for key in ("severity", "pivot_step"):
            if row[key]:
                counts[key][row[key]] = counts[key].get(row[key], 0) + 1
    return {"n_items": len(rows), **counts}


def parse_args(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["steps", "sheet", "check"])
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--final", action="store_true", help="required for the test split")
    ap.add_argument("--n", type=int, default=N_ITEMS, help="items in the sheet")
    ap.add_argument("--force", action="store_true", help="overwrite an existing sheet")
    ap.add_argument("--data", type=Path, default=DATA_DIR)
    ap.add_argument("--pred", type=Path, default=PRED_DIR)
    ap.add_argument("--out", type=Path, default=RESULTS_DIR)
    args = ap.parse_args(argv)
    if args.split == "test" and not args.final and args.command != "check":
        ap.error("test references are read only in the final run: add --final")
    return args


def main(argv=None) -> None:
    args = parse_args(argv)
    sheet_path = args.out / f"error_analysis_pivot__{args.split}.tsv"
    if args.command == "check":
        problems = check_labels(sheet_path)
        print("\n".join(problems) if problems else f"{sheet_path}: labels OK")
        print(json.dumps(label_summary(sheet_path), indent=2))
        sys.exit(1 if problems else 0)

    data = load_split(args.split, args.data, args.pred)
    if args.command == "steps":
        report = step_report(data, args.split)
        path = args.out / f"pivot_steps__{args.split}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"wrote {path}", file=sys.stderr)
    else:
        rows = data["rows"]
        pivot = sentence_chrf(data["tr_pivot"], [r["tr"] for r in rows])
        write_sheet(sheet_path, sheet_rows(data, pick_items(pivot, args.n)), args.force)
        print(f"wrote {sheet_path} ({args.n} items, seed {SAMPLE_SEED})", file=sys.stderr)


if __name__ == "__main__":
    main()
