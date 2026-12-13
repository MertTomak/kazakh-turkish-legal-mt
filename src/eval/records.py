"""Build the record tables of plan section 10 from the committed JSON files.

Usage:
    python -m src.eval.records

Reads   results/predictions/*.meta.json             (src.translate_nllb, src.finetune_nllb)
        results/judge/<a>__vs__<b>/<judge>/judge_meta.json and round{1,2}.jsonl, mapping.json
        results/runs/*.json                          (src.eval.evaluate)
        data/calibration/labels.tsv                  (src.eval.calibration collect)
Writes  results/records/translation_runs.csv   one row per prediction file
        results/records/judge_runs.csv         one row per judge and round
        results/records/scores.csv             one row per scored run
        results/records/calibration.csv        one row per human label, with the judges' decisions

results/records/judge_summary.csv is written by src.judge.summarize. No table is written by hand.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from src.eval import calibration as cal

PRED_DIR = Path("results/predictions")
JUDGE_DIR = Path("results/judge")
RUNS_DIR = Path("results/runs")
LABELS = Path("data/calibration/labels.tsv")
OUT_DIR = Path("results/records")
JUDGES = ("gemini", "groq", "ollama")

TRANSLATION_COLUMNS = ["run", "system", "route", "model_id", "revision", "src_code", "tgt_code", "pivot_code",
                       "forced_bos", "num_beams", "max_length", "batch_size", "seed", "split", "n_items",
                       "items_sha256", "hardware", "transformers_version", "date"]
JUDGE_COLUMNS = ["judge", "provider", "vendor", "model", "comparison", "round", "prompt_version", "prompt_sha256",
                 "items_per_request", "temperature", "n_items", "n_requests", "n_parse_retries", "date"]
SCORE_COLUMNS = ["system", "seed", "split", "final", "n_sentences", "bleu", "bleu_ci_lo", "bleu_ci_hi",
                 "chrfpp", "chrfpp_ci_lo", "chrfpp_ci_hi", "bleu_signature", "chrfpp_signature",
                 "negation_kept", "obligation_kept", "number_match", "n_leaked", "chrfpp_leaked",
                 "n_clean", "chrfpp_clean"]
CALIBRATION_COLUMNS = ["id", "comparison", "labeler", "choice", "human", *JUDGES, "council", "agrees_with_council",
                       "note"]


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, float):
        return round(value, 4)
    return value


def translation_rows(pred_dir: Path) -> list[dict]:
    return [{c: _cell(meta.get(c)) for c in TRANSLATION_COLUMNS}
            for meta in map(_read_json, sorted(pred_dir.glob("*.meta.json")))]


def judge_rows(judge_dir: Path) -> list[dict]:
    rows = []
    for path in sorted(judge_dir.glob("*/*/judge_meta.json")):
        meta = _read_json(path)
        for round_no, info in sorted(meta.get("rounds", {}).items(), key=lambda kv: int(kv[0])):
            merged = {**meta, **info, "round": int(round_no)}
            rows.append({c: _cell(merged.get(c)) for c in JUDGE_COLUMNS})
    return rows


def score_rows(runs_dir: Path) -> list[dict]:
    rows = []
    for path in sorted(runs_dir.glob("*.json")):
        run = _read_json(path)
        metrics, ci, sig = run.get("metrics", {}), run.get("ci95", {}), run.get("signatures", {})
        diag, leak = run.get("diagnostics") or {}, run.get("leak_subsets") or {}
        row = {"system": run["system"], "seed": run["seed"], "split": run["split"], "final": run["final"],
               "n_sentences": run["n_sentences"],
               "bleu_signature": sig.get("bleu"), "chrfpp_signature": sig.get("chrfpp"),
               "negation_kept": diag.get("negation_kept"), "obligation_kept": diag.get("obligation_kept"),
               "number_match": diag.get("number_match"),
               "n_leaked": (leak.get("leaked") or {}).get("n"), "chrfpp_leaked": (leak.get("leaked") or {}).get("chrfpp"),
               "n_clean": (leak.get("clean") or {}).get("n"), "chrfpp_clean": (leak.get("clean") or {}).get("chrfpp")}
        for m in ("bleu", "chrfpp"):
            row[m] = metrics.get(m)
            row[f"{m}_ci_lo"], row[f"{m}_ci_hi"] = (ci.get(m) or [None, None])[:2]
        rows.append({c: _cell(row.get(c)) for c in SCORE_COLUMNS})
    return rows


def calibration_rows(judge_dir: Path, labels_path: Path) -> list[dict]:
    """Every human label next to each judge's decision (rounds 1+2) and the council's, as system names."""
    if not labels_path.exists():
        return []
    labels = cal.load_labels(labels_path)
    rows = []
    for comp_dir in sorted(p for p in judge_dir.iterdir() if (p / "mapping.json").exists()):
        mapping = _read_json(comp_dir / "mapping.json")
        decisions = {j: cal.judge_decisions(cal.read_jsonl(comp_dir / j / "round1.jsonl"),
                                            cal.read_jsonl(comp_dir / j / "round2.jsonl"), mapping)[0]
                     for j in JUDGES if (comp_dir / j / "round2.jsonl").exists()}
        team = cal.council(decisions) if len(decisions) >= 2 else {}
        for r in labels:
            if r["id"] not in mapping["round1"]:
                continue
            human = cal.to_system(r["choice"], mapping["round1"][r["id"]])
            row = {"id": r["id"], "comparison": comp_dir.name, "labeler": r["labeler"], "choice": r["choice"],
                   "human": human, **{j: decisions.get(j, {}).get(r["id"], "") for j in JUDGES},
                   "council": team.get(r["id"], ""), "note": r.get("note", "")}
            row["agrees_with_council"] = "" if not row["council"] else int(row["council"] == human)
            rows.append({c: _cell(row.get(c)) for c in CALIBRATION_COLUMNS})
    return rows


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    tables = {"translation_runs.csv": (TRANSLATION_COLUMNS, translation_rows(PRED_DIR)),
              "judge_runs.csv": (JUDGE_COLUMNS, judge_rows(JUDGE_DIR)),
              "scores.csv": (SCORE_COLUMNS, score_rows(RUNS_DIR)),
              "calibration.csv": (CALIBRATION_COLUMNS, calibration_rows(JUDGE_DIR, LABELS))}
    for name, (columns, rows) in tables.items():
        write_csv(OUT_DIR / name, columns, rows)
        print(f"{OUT_DIR / name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
