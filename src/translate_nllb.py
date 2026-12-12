"""NLLB-600M translation: direct and pivot routes from Kazakh to Turkish (plan v5, sections 6, 10, 11).

One checkpoint, facebook/nllb-200-distilled-600M; the only thing that changes is the route:

    route      system              path                                   role
    direct     nllb600m_direct     kaz_Cyrl -> tur_Latn                   baseline (required)
    pivot_en   nllb600m_pivot_en   kaz_Cyrl -> eng_Latn -> tur_Latn       baseline (required)
    pivot_ru   nllb600m_pivot_ru   kaz_Cyrl -> rus_Cyrl -> tur_Latn       extra experiment

The source language code goes to the tokenizer (src_lang); the target code is forced as the
first generated token (forced_bos_token_id). Fixed settings for every route: num_beams=4,
max_length=256, the same batch size. A pivot run calls the same model twice and keeps the
intermediate text.

Input:  data/clean/<split>.jsonl.gz (or .jsonl), field "kk", row order kept.
Output (plan 11):
    results/predictions/<system>__seed<seed>__<split>.txt        one translation per input row
    results/predictions/<system>__seed<seed>__<split>.en.txt     pivot only: the intermediate text
    results/predictions/<system>__seed<seed>__<split>.meta.json  run record (plan 10)
Off-the-shelf decoding is deterministic, so the seed is 0. A fine-tuned checkpoint is translated
with exactly the same settings by passing --checkpoint, --system and its training seed.

Test predictions are made once the test set is frozen (plan 5). Scores on test are computed only
by the final evaluation run (src.eval.evaluate --final).

Usage:
    python -m src.translate_nllb --route direct --split dev
    python -m src.translate_nllb --route pivot_en --split test
    python -m src.translate_nllb --route direct --split dev --checkpoint checkpoints/nllb600m_ft_seed13 \\
        --system nllb600m_ft --seed 13
    python -m src.translate_nllb --route direct --split dev --limit 50 --out trial.txt
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Sequence

MODEL_ID = "facebook/nllb-200-distilled-600M"
REVISION = "f8d333a098d19b4fd9a8b18f94170487ad3f821d"  # pinned Hugging Face commit
ARCHITECTURE = "Transformer encoder-decoder (NLLB-200 distilled)"
CODES = {"kk": "kaz_Cyrl", "tr": "tur_Latn", "en": "eng_Latn", "ru": "rus_Cyrl"}
ROUTES = {"direct": None, "pivot_en": "en", "pivot_ru": "ru"}   # route -> pivot language
ROLES = {"direct": "baseline", "pivot_en": "baseline", "pivot_ru": "experiment"}
NUM_BEAMS = 4
MAX_LENGTH = 256
BATCH_SIZE = 16
DETERMINISTIC_SEED = 0
DATA_DIR = Path("data/clean")
PRED_DIR = Path("results/predictions")

# ------------------------------------------------------------------------ files


def system_name(route: str) -> str:
    return f"nllb600m_{route}"


def read_jsonl(path: str | Path) -> list[dict]:
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def split_path(split: str, data_dir: Path = DATA_DIR) -> Path:
    """data/clean/<split>.jsonl.gz, or .jsonl."""
    for suffix in (".jsonl.gz", ".jsonl"):
        path = data_dir / f"{split}{suffix}"
        if path.exists():
            return path
    raise SystemExit(f"no {split}.jsonl.gz or {split}.jsonl in {data_dir}")


def prediction_path(system: str, seed: int, split: str, pred_dir: Path = PRED_DIR) -> Path:
    return pred_dir / f"{system}__seed{seed}__{split}.txt"


def meta_path(pred: Path) -> Path:
    return pred.with_suffix(".meta.json")


def intermediate_path(pred: Path, lang: str) -> Path:
    """nllb600m_pivot_en__seed0__dev.txt -> nllb600m_pivot_en__seed0__dev.en.txt"""
    return pred.with_suffix(f".{lang}.txt")


def one_line(text: str) -> str:
    """A translation must stay on one line, or the line count of plan 11 breaks."""
    return " ".join(text.split())


def write_lines(lines: Sequence[str], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in lines:
            f.write(one_line(line) + "\n")


def items_sha256(rows: Sequence[dict]) -> str:
    """SHA256 of the item ids in order, one per line: shows two runs used the same items."""
    return hashlib.sha256("".join(f"{r['id']}\n" for r in rows).encode("utf-8")).hexdigest()

# ------------------------------------------------------------------ translation


def batched_by_length(texts: Sequence[str], batch_size: int) -> list[list[int]]:
    """Indices grouped into batches of similar length (less padding), longest first."""
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]), reverse=True)
    return [order[i: i + batch_size] for i in range(0, len(order), batch_size)]


def translate_all(texts: Sequence[str], translate_batch: Callable[[list[str]], list[str]],
                  batch_size: int, progress: bool = True) -> list[str]:
    """Translate in length-sorted batches and put the outputs back in input order."""
    out: list[str | None] = [None] * len(texts)
    batches = batched_by_length(texts, batch_size)
    for b, idx in enumerate(batches, start=1):
        hyps = translate_batch([texts[i] for i in idx])
        if len(hyps) != len(idx):
            raise RuntimeError(f"batch {b}: got {len(hyps)} outputs for {len(idx)} inputs")
        for i, h in zip(idx, hyps):
            out[i] = h
        if progress and (b % 10 == 0 or b == len(batches)):
            print(f"  batch {b}/{len(batches)}", file=sys.stderr, flush=True)
    return [o if o is not None else "" for o in out]


def run_route(texts: Sequence[str], route: str, translate: Callable[[Sequence[str], str, str], list[str]]
              ) -> tuple[list[str], list[str] | None]:
    """Direct: kk -> tr. Pivot: kk -> pivot -> tr. Returns (Turkish, intermediate or None)."""
    pivot = ROUTES[route]
    if pivot is None:
        return translate(texts, "kk", "tr"), None
    middle = [one_line(t) for t in translate(texts, "kk", pivot)]
    return translate(middle, pivot, "tr"), middle


class Translator:
    """NLLB checkpoint (the pinned base model or a fine-tuned folder) with fixed decoding settings."""

    def __init__(self, checkpoint: str = MODEL_ID, revision: str | None = REVISION,
                 device: str | None = None, fp16: bool = True):
        import torch  # noqa: PLC0415  (heavy imports only when a model is really loaded)
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer  # noqa: PLC0415

        self.checkpoint, self.revision = checkpoint, revision
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if (fp16 and self.device == "cuda") else torch.float32
        self.dtype = str(dtype).replace("torch.", "")
        self.tokenizer = AutoTokenizer.from_pretrained(checkpoint, revision=revision)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(checkpoint, revision=revision, dtype=dtype)
        self.model.to(self.device).eval()
        self.n_params = sum(p.numel() for p in self.model.parameters())

    def forced_bos(self, lang: str) -> int:
        """Token id of the target language code; generation starts with it."""
        tok_id = self.tokenizer.convert_tokens_to_ids(CODES[lang])
        if tok_id is None or tok_id == self.tokenizer.unk_token_id:
            raise ValueError(f"{self.checkpoint} has no language token {CODES[lang]!r}")
        return tok_id

    def translate_batch(self, texts: list[str], src: str, tgt: str) -> list[str]:
        import torch  # noqa: PLC0415

        self.tokenizer.src_lang = CODES[src]
        enc = self.tokenizer(texts, return_tensors="pt", padding=True, truncation=True,
                             max_length=MAX_LENGTH).to(self.device)
        with torch.inference_mode():
            gen = self.model.generate(**enc, forced_bos_token_id=self.forced_bos(tgt),
                                      num_beams=NUM_BEAMS, max_length=MAX_LENGTH)
        return self.tokenizer.batch_decode(gen, skip_special_tokens=True)

    def translate(self, texts: Sequence[str], src: str, tgt: str, batch_size: int = BATCH_SIZE) -> list[str]:
        print(f"  {CODES[src]} -> {CODES[tgt]}: {len(texts)} sentences", file=sys.stderr, flush=True)
        return translate_all(texts, lambda batch: self.translate_batch(batch, src, tgt), batch_size)

# ------------------------------------------------------------------------ record


def hardware() -> str:
    try:
        import torch  # noqa: PLC0415
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            return f"{p.name} {p.total_memory / 2**30:.0f}GB"
    except ImportError:
        pass
    return f"CPU {platform.processor() or platform.machine()}"


def git_commit() -> str | None:
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return None


def package_version(name: str) -> str | None:
    import importlib.metadata as im  # noqa: PLC0415
    try:
        return im.version(name)
    except im.PackageNotFoundError:
        return None


def build_meta(*, system: str, route: str, split: str, seed: int, rows: Sequence[dict],
               forced_bos: dict[str, int], batch_size: int, infer_seconds: float,
               model_id: str = MODEL_ID, revision: str | None = REVISION, role: str | None = None,
               n_params: int | None = None, train_minutes: float = 0.0, extra: dict | None = None) -> dict:
    """Run record: the plan 10 "translation runs" columns plus the fields evaluate.py copies."""
    pivot = ROUTES[route]
    meta = {
        "run": prediction_path(system, seed, split).stem,
        "system": system,
        "route": route,
        "role": role or ROLES[route],
        "architecture": ARCHITECTURE,
        "model_id": model_id,
        "revision": revision,
        "src_code": CODES["kk"],
        "tgt_code": CODES["tr"],
        "pivot_code": CODES[pivot] if pivot else None,
        "forced_bos": " -> ".join(f"{code}:{tok_id}" for code, tok_id in forced_bos.items()),
        "num_beams": NUM_BEAMS,
        "max_length": MAX_LENGTH,
        "batch_size": batch_size,
        "seed": seed,
        "split": split,
        "n_items": len(rows),
        "items_sha256": items_sha256(rows),
        "n_params": n_params,
        "hardware": hardware(),
        "train_minutes": train_minutes,
        "infer_minutes": round(infer_seconds / 60, 2),
        "transformers_version": package_version("transformers"),
        "torch_version": package_version("torch"),
        "git_commit": git_commit(),
        "date": dt.date.today().isoformat(),
    }
    meta.update(extra or {})
    return meta


def write_run(rows: Sequence[dict], hyps: Sequence[str], middle: Sequence[str] | None, out: Path,
              meta: dict) -> None:
    """Prediction file, pivot intermediate and run record next to each other."""
    if len(hyps) != len(rows) or (middle is not None and len(middle) != len(rows)):
        raise RuntimeError("number of translations differs from the number of input rows")
    write_lines(hyps, out)
    if middle is not None:
        write_lines(middle, intermediate_path(out, ROUTES[meta["route"]]))
    with open(meta_path(out), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")

# -------------------------------------------------------------------------- cli


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--route", required=True, choices=sorted(ROUTES))
    ap.add_argument("--split", required=True, help="dev or test (test once it is frozen)")
    ap.add_argument("--checkpoint", default=None,
                    help="fine-tuned model folder (default: the pinned base NLLB-600M)")
    ap.add_argument("--system", default=None, help="system name (default nllb600m_<route>)")
    ap.add_argument("--seed", type=int, default=None,
                    help="seed in the file name (default 0; the training seed for a fine-tuned checkpoint)")
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    ap.add_argument("--data", type=Path, default=None,
                    help=f"input jsonl(.gz) (default {DATA_DIR}/<split>.jsonl[.gz])")
    ap.add_argument("--limit", type=int, default=None, help="translate only the first N rows (needs --out)")
    ap.add_argument("--out", type=Path, default=None, help="prediction path (default: the plan 11 name)")
    ap.add_argument("--cpu", action="store_true", help="do not use the GPU")
    args = ap.parse_args(argv)
    if args.limit is not None and args.out is None:
        ap.error("--limit writes a partial file, so give --out (a plan 11 file must have every row)")
    if args.checkpoint and (args.system is None or args.seed is None):
        ap.error("a fine-tuned --checkpoint needs --system and --seed (its training seed)")
    return args


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    system = args.system or system_name(args.route)
    seed = DETERMINISTIC_SEED if args.seed is None else args.seed
    data = args.data or split_path(args.split)
    rows = read_jsonl(data)
    if args.limit is not None:
        rows = rows[: args.limit]
    out = args.out or prediction_path(system, seed, args.split)

    import torch  # noqa: PLC0415

    if not args.cpu and not torch.cuda.is_available():
        sys.exit("no CUDA GPU visible to PyTorch; fix the driver/power setting, "
                 "or pass --cpu to run (very slowly) on the CPU")

    checkpoint = args.checkpoint or MODEL_ID
    revision = None if args.checkpoint else REVISION
    print(f"{system}: loading {checkpoint}", file=sys.stderr)
    translator = Translator(checkpoint, revision, device="cpu" if args.cpu else None)
    print(f"{system}: route {args.route}, {len(rows)} rows of {args.split} on {translator.device}", file=sys.stderr)

    start = time.perf_counter()
    hyps, middle = run_route([r["kk"] for r in rows], args.route,
                             lambda texts, s, t: translator.translate(texts, s, t, args.batch_size))
    seconds = time.perf_counter() - start

    pivot = ROUTES[args.route]
    langs = [pivot, "tr"] if pivot else ["tr"]
    meta = build_meta(
        system=system, route=args.route, split=args.split, seed=seed, rows=rows,
        forced_bos={CODES[lang]: translator.forced_bos(lang) for lang in langs},
        batch_size=args.batch_size, infer_seconds=seconds, model_id=checkpoint, revision=revision,
        role="contribution" if args.checkpoint else None, n_params=translator.n_params,
        extra={"dtype": translator.dtype, "input": data.as_posix(), "limit": args.limit,
               **({"base_model": MODEL_ID, "base_revision": REVISION} if args.checkpoint else {})})
    write_run(rows, hyps, middle, out, meta)
    print(f"wrote {out} ({len(hyps)} lines, {seconds / 60:.1f} min)", file=sys.stderr)


if __name__ == "__main__":
    main()
