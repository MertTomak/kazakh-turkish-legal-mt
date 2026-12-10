"""Score one system's predictions and write one run JSON.

Usage (see README "Evaluation"):
    python -m src.eval.evaluate --system nllb600m --split dev
    python -m src.eval.evaluate --system nllb600m_ft_clean --seed 42 --split test --final

Inputs
    data/clean/<split>.jsonl             references, written by src/data/split.py (fields used:
                                         id, tr, domain, leaked_in_official_split; .jsonl.gz also read)
    results/predictions/<system>__seed<seed>__<split>.txt
                                         one translation per line, same order as the split file
    results/predictions/<...>.meta.json  optional: role, architecture, model_id, revision,
                                         hardware, n_params, train_minutes, infer_minutes
Output
    results/runs/<system>__seed<seed>__<split>.json

Splits: dev and test (leakage-free group split). Every split whose name starts with "test" is
read only with --final.
Seed 0 means "deterministic system" (IBM Model 1, off-the-shelf models).

Besides the corpus scores, the run JSON holds
* domain_subsets: scores per domain (legal_docs is the domain of interest),
* leak_subsets: when rows carry leaked_in_official_split, scores on the sentences that had a
  near-copy in KazParC's official train/valid ("leaked") and on the rest ("clean"). A split named
  test_official is compared with test_clean instead, if that file exists,
* diagnostics (test splits): negation / obligation / number checks, see diagnostics.py.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import subprocess
import sys
from pathlib import Path

import sacrebleu

from src.eval.bootstrap import N_RESAMPLES, SEED, bootstrap_ci
from src.eval.diagnostics import diagnose, load_diagnostic_set
from src.eval.metrics import METRIC_NAMES, corpus_score, make_metric, score_all

META_FIELDS = ("role", "architecture", "model_id", "revision", "hardware",
               "n_params", "train_minutes", "infer_minutes")
LEGAL_DOMAIN = "legal_docs"


def run_name(system: str, seed: int, split: str) -> str:
    return f"{system}__seed{seed}__{split}"


def is_test_split(split: str) -> bool:
    return split.startswith("test")


def split_path(data_dir: str | Path, split: str) -> Path:
    for suffix in (".jsonl.gz", ".jsonl"):
        path = Path(data_dir) / f"{split}{suffix}"
        if path.exists():
            return path
    raise SystemExit(f"no {split}.jsonl.gz or {split}.jsonl in {data_dir}")


def read_jsonl(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_split(data_dir: str | Path, split: str) -> list[dict]:
    return read_jsonl(split_path(data_dir, split))


def read_predictions(path: Path) -> list[str]:
    """One translation per line. A final trailing newline is optional."""
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read().replace("\r\n", "\n")
    if not text:
        return []
    lines = text.split("\n")
    return lines[:-1] if text.endswith("\n") else lines


def git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def subset_scores(hyps: list[str], refs: list[str], mask: list[bool], with_ci: bool = False) -> dict | None:
    sel_h = [h for h, m in zip(hyps, mask) if m]
    sel_r = [r for r, m in zip(refs, mask) if m]
    if not sel_h:
        return None
    out = {"n": len(sel_h), **{m: corpus_score(make_metric(m), sel_h, sel_r) for m in METRIC_NAMES}}
    if with_ci:
        out["ci95_chrfpp"] = list(bootstrap_ci(make_metric("chrfpp"), sel_h, sel_r))
    return out


def leak_masks(args: argparse.Namespace, records: list[dict]) -> tuple[list[bool], list[bool]] | None:
    """(leaked, not leaked) masks over KazParC's official test sentences.

    Only rows whose official_split is "test" are compared: rows that the group split moved into
    our test set from the official train/valid were seen by models trained on the official split
    (such as Tilmash), so they belong to neither side.
    """
    if records and "leaked_in_official_split" in records[0]:
        official = [r.get("official_split", "test") == "test" for r in records]
        leaked = [bool(r["leaked_in_official_split"]) for r in records]
        return ([o and x for o, x in zip(official, leaked)], [o and not x for o, x in zip(official, leaked)])
    if args.split != "test_official":
        return None
    try:
        clean_ids = {r["id"] for r in load_split(args.data_dir, "test_clean")}
    except SystemExit:
        return None
    return ([r["id"] not in clean_ids for r in records], [r["id"] in clean_ids for r in records])


def evaluate(args: argparse.Namespace) -> dict:
    if is_test_split(args.split) and not args.final:
        raise SystemExit(f"refusing to score {args.split} without --final (choose settings on dev)")

    name = run_name(args.system, args.seed, args.split)
    records = load_split(args.data_dir, args.split)
    pred_path = Path(args.pred_dir) / f"{name}.txt"
    hyps = read_predictions(pred_path)
    if len(hyps) != len(records):
        raise SystemExit(f"{pred_path}: {len(hyps)} lines, but {args.split} has {len(records)} sentences")
    refs = [r["tr"] for r in records]

    scores = score_all(hyps, refs)
    result = {
        "system": args.system,
        "seed": args.seed,
        "split": args.split,
        "final": bool(args.final),
        "n_sentences": len(hyps),
        "metrics": {m: scores[m]["score"] for m in METRIC_NAMES},
        "signatures": {m: scores[m]["signature"] for m in METRIC_NAMES},
        "ci95": {m: list(bootstrap_ci(make_metric(m), hyps, refs, args.n_bootstrap, SEED)) for m in METRIC_NAMES},
        "bootstrap": {"n_resamples": args.n_bootstrap, "seed": SEED},
    }

    if records and "domain" in records[0]:
        domains = sorted({r["domain"] for r in records})
        result["domain_subsets"] = {
            d: subset_scores(hyps, refs, [r["domain"] == d for r in records], with_ci=(d == LEGAL_DOMAIN))
            for d in domains}

    masks = leak_masks(args, records)
    if masks is not None:
        result["leak_subsets"] = {"leaked": subset_scores(hyps, refs, masks[0]),
                                  "clean": subset_scores(hyps, refs, masks[1])}

    diag_path = Path(args.diagnostic)
    if is_test_split(args.split) and diag_path.exists():
        hyp_by_id = {r["id"]: h for r, h in zip(records, hyps)}
        result["diagnostics"] = diagnose(hyp_by_id, load_diagnostic_set(diag_path))

    meta_path = pred_path.with_suffix(".meta.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    for field in META_FIELDS:
        result[field] = meta.get(field)

    result.update({
        "sacrebleu_version": sacrebleu.__version__,
        "git_commit": git_commit(),
        "date": dt.date.today().isoformat(),
    })

    out_path = Path(args.runs_dir) / f"{name}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--system", required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--split", required=True, help="dev or test")
    p.add_argument("--final", action="store_true", help="required for test splits")
    p.add_argument("--data-dir", default="data/clean")
    p.add_argument("--pred-dir", default="results/predictions")
    p.add_argument("--runs-dir", default="results/runs")
    p.add_argument("--diagnostic", default="data/diagnostic/negation_modality.tsv")
    p.add_argument("--n-bootstrap", type=int, default=N_RESAMPLES)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    result = evaluate(parse_args(argv))
    m, ci = result["metrics"], result["ci95"]
    line = (f"{result['system']} seed={result['seed']} {result['split']}: "
            f"chrF++ {m['chrfpp']:.2f} [{ci['chrfpp'][0]:.2f}, {ci['chrfpp'][1]:.2f}]  "
            f"BLEU {m['bleu']:.2f} [{ci['bleu'][0]:.2f}, {ci['bleu'][1]:.2f}]")
    legal = (result.get("domain_subsets") or {}).get(LEGAL_DOMAIN)
    if legal:
        line += f"  | legal chrF++ {legal['chrfpp']:.2f} (n={legal['n']})"
    print(line)


if __name__ == "__main__":
    sys.exit(main())
