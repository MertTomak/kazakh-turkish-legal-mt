"""Fine-tune NLLB-600M on our clean legal train split (plan v5, section 6: nllb600m_ft, bonus).

Teacher-forced training with the Hugging Face Seq2SeqTrainer. After every epoch the model translates
a fixed dev sample with the decoding settings of the baselines (beam 4, max_length 256) and the epoch
with the best dev chrF++ is kept. Then the kept model translates the full dev split (and test, once it
is frozen) through src.translate_nllb, so the fine-tuned system is decoded exactly like the baselines.

Settings live in configs/finetune.yaml and are chosen on dev only. Seeds: 13, 42, 2026.

Outputs
    checkpoints/<run>/best/                                  the kept model (gitignored, never committed)
    checkpoints/<run>/train_summary.json                     dev chrF++ per epoch, losses, settings
    results/predictions/nllb600m_ft__seed<seed>__<split>.txt (+ .meta.json with the training record)

Usage:
    python -m src.finetune_nllb --seed 13                       # train, then translate dev
    python -m src.finetune_nllb --seed 13 --translate-only --splits test    # after the test freeze
    python -m src.finetune_nllb --seed 13 --lr 3e-5 --run-name sweep_lr3e-5 --no-translate   # dev sweep
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import shutil
import sys
import time
from pathlib import Path
from typing import Sequence

import yaml

from src import translate_nllb as tn

SYSTEM = "nllb600m_ft"
EVAL_BATCH_SIZE = 8    # beam 4 x 8 sentences during the per-epoch dev check
SEEDS = (13, 42, 2026)
DEV_SAMPLE_SEED = 13   # the per-epoch dev sample is the same for every training seed

# ---------------------------------------------------------------------- settings


def load_config(path: str | Path = "configs/finetune.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def apply_overrides(cfg: dict, args: argparse.Namespace) -> dict:
    """Command-line values (for dev sweeps and smoke runs) win over the config file."""
    cfg = copy.deepcopy(cfg)
    mapping = {"lr": ("train", "learning_rate"), "epochs": ("train", "epochs"),
               "batch_size": ("train", "batch_size"), "grad_accum": ("train", "grad_accumulation"),
               "max_train_rows": ("data", "max_train_rows"), "dev_eval_rows": ("data", "dev_eval_rows"),
               "train": ("data", "train"), "dev": ("data", "dev")}
    for arg, (section, key) in mapping.items():
        value = getattr(args, arg, None)
        if value is not None:
            cfg[section][key] = str(value) if isinstance(value, Path) else value
    return cfg


def choose_precision(setting: str, cuda: bool, bf16_supported: bool) -> str:
    """auto: bf16 where the GPU has it (more stable for NLLB), else fp16; fp32 on CPU."""
    if setting != "auto":
        return setting
    if not cuda:
        return "fp32"
    return "bf16" if bf16_supported else "fp16"


def warmup_steps(n_rows: int, batch_size: int, grad_accumulation: int, epochs: float, fraction: float) -> int:
    steps_per_epoch = -(-n_rows // (batch_size * grad_accumulation))   # ceil
    return int(round(fraction * steps_per_epoch * epochs))


def run_name(seed: int, name: str | None = None) -> str:
    return name or f"{SYSTEM}_seed{seed}"

# -------------------------------------------------------------------------- data


def subsample(rows: Sequence[dict], n: int | None, seed: int) -> list[dict]:
    """n rows chosen with a fixed seed, kept in their original order (all rows if n is None)."""
    if n is None or n >= len(rows):
        return list(rows)
    keep = set(random.Random(seed).sample(range(len(rows)), n))
    return [r for i, r in enumerate(rows) if i in keep]


def usable_pairs(rows: Sequence[dict]) -> list[tuple[str, str]]:
    """(kk, tr) pairs with text on both sides."""
    return [(r["kk"], r["tr"]) for r in rows if r.get("kk") and r.get("tr")]


def tokenize_pairs(tokenizer, pairs: Sequence[tuple[str, str]], max_length: int, chunk: int = 1000) -> list[dict]:
    """Source ids, attention mask and target ids (labels) for every pair, truncated to max_length."""
    features = []
    for i in range(0, len(pairs), chunk):
        src = [p[0] for p in pairs[i: i + chunk]]
        tgt = [p[1] for p in pairs[i: i + chunk]]
        enc = tokenizer(src, text_target=tgt, max_length=max_length, truncation=True)
        for j in range(len(src)):
            features.append({"input_ids": enc["input_ids"][j], "attention_mask": enc["attention_mask"][j],
                             "labels": enc["labels"][j]})
    return features


class PairDataset:
    """A list of tokenized pairs; the Trainer only needs __len__ and __getitem__."""

    def __init__(self, features: list[dict]):
        self.features = features

    def __len__(self) -> int:
        return len(self.features)

    def __getitem__(self, i: int) -> dict:
        return self.features[i]

# ----------------------------------------------------------------------- metrics


def decode_ids(tokenizer, ids) -> list[str]:
    """Generated or label ids -> text; -100 (ignored label positions) becomes padding first."""
    import numpy as np  # noqa: PLC0415

    ids = np.where(np.asarray(ids) == -100, tokenizer.pad_token_id, np.asarray(ids))
    return tokenizer.batch_decode(ids, skip_special_tokens=True)


def make_compute_metrics(tokenizer, references: Sequence[str]):
    """Dev chrF++ (main metric, picks the epoch) and BLEU against the untokenized references."""
    from sacrebleu.metrics import BLEU, CHRF  # noqa: PLC0415

    def compute(eval_pred) -> dict:
        preds = eval_pred.predictions[0] if isinstance(eval_pred.predictions, tuple) else eval_pred.predictions
        hyps = [tn.one_line(h) for h in decode_ids(tokenizer, preds)]
        if len(hyps) != len(references):
            raise RuntimeError(f"{len(hyps)} dev outputs for {len(references)} references")
        return {"chrfpp": CHRF(word_order=2).corpus_score(hyps, [list(references)]).score,
                "bleu": BLEU().corpus_score(hyps, [list(references)]).score}

    return compute


def epoch_scores(log_history: Sequence[dict]) -> list[dict]:
    """The per-epoch dev scores from the Trainer log."""
    return [{"epoch": round(e["epoch"], 2), "step": e.get("step"), "dev_chrfpp": round(e["eval_chrfpp"], 2),
             "dev_bleu": round(e["eval_bleu"], 2), "dev_loss": round(e["eval_loss"], 4)}
            for e in log_history if "eval_chrfpp" in e]


def train_losses(log_history: Sequence[dict]) -> list[list[float]]:
    return [[e["step"], round(e["loss"], 4)] for e in log_history if "loss" in e and "step" in e]

# ---------------------------------------------------------------------- training


def memory_callback():
    """Peak GPU memory of the training steps and of the dev checks, kept apart (they need different GPUs)."""
    import torch  # noqa: PLC0415
    from transformers import TrainerCallback  # noqa: PLC0415

    class PeakMemory(TrainerCallback):
        def __init__(self):
            self.train_gb, self.eval_gb = 0.0, 0.0

        def _peak(self) -> float:
            peak = torch.cuda.max_memory_allocated() / 2**30
            torch.cuda.reset_peak_memory_stats()
            return peak

        def on_step_end(self, args, state, control, **kwargs):
            self.train_gb = max(self.train_gb, self._peak())

        def on_evaluate(self, args, state, control, **kwargs):
            self.eval_gb = max(self.eval_gb, self._peak())

    return PeakMemory()



def train(cfg: dict, seed: int, run_dir: Path, max_steps: int | None = None) -> dict:
    """Fine-tune, keep the best epoch in run_dir/best and return the training summary."""
    import torch  # noqa: PLC0415
    from transformers import (AutoModelForSeq2SeqLM, AutoTokenizer, DataCollatorForSeq2Seq,  # noqa: PLC0415
                              Seq2SeqTrainer, Seq2SeqTrainingArguments, set_seed)

    set_seed(seed)
    d, t = cfg["data"], cfg["train"]
    train_rows = subsample(tn.read_jsonl(d["train"]), d["max_train_rows"], seed)
    dev_rows = subsample(tn.read_jsonl(d["dev"]), d["dev_eval_rows"], DEV_SAMPLE_SEED)
    train_pairs, dev_pairs = usable_pairs(train_rows), usable_pairs(dev_rows)
    print(f"train pairs {len(train_pairs)}, dev sample {len(dev_pairs)}", file=sys.stderr)

    tokenizer = AutoTokenizer.from_pretrained(cfg["model_id"], revision=cfg["revision"],
                                              src_lang=cfg["src_code"], tgt_lang=cfg["tgt_code"])
    model = AutoModelForSeq2SeqLM.from_pretrained(cfg["model_id"], revision=cfg["revision"])
    if t["freeze_embeddings"]:
        model.get_input_embeddings().weight.requires_grad_(False)   # tied with the output layer
    n_params = sum(p.numel() for p in model.parameters())
    n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    gen = model.generation_config
    gen.forced_bos_token_id = tokenizer.convert_tokens_to_ids(cfg["tgt_code"])
    gen.num_beams, gen.max_length = tn.NUM_BEAMS, tn.MAX_LENGTH
    if t["gradient_checkpointing"]:
        model.config.use_cache = False

    cuda = torch.cuda.is_available()
    precision = choose_precision(t["precision"], cuda, cuda and torch.cuda.is_bf16_supported())
    args = Seq2SeqTrainingArguments(
        output_dir=str(run_dir / "trainer"),
        num_train_epochs=t["epochs"],
        max_steps=max_steps if max_steps else -1,
        learning_rate=t["learning_rate"],
        optim=t["optimizer"],
        lr_scheduler_type="linear",
        warmup_steps=warmup_steps(len(train_pairs), t["batch_size"], t["grad_accumulation"], t["epochs"],
                                  t["warmup_fraction"]),
        weight_decay=t["weight_decay"],
        max_grad_norm=t["max_grad_norm"],
        per_device_train_batch_size=t["batch_size"],
        per_device_eval_batch_size=EVAL_BATCH_SIZE,
        gradient_accumulation_steps=t["grad_accumulation"],
        gradient_checkpointing=t["gradient_checkpointing"],
        gradient_checkpointing_kwargs={"use_reentrant": False},
        bf16=precision == "bf16",
        fp16=precision == "fp16",
        bf16_full_eval=precision == "bf16",   # the dev check runs in half precision, like translate_nllb
        fp16_full_eval=precision == "fp16",
        eval_strategy="steps" if max_steps else "epoch",
        save_strategy="steps" if max_steps else "epoch",
        eval_steps=max_steps or None,
        save_steps=max_steps or None,
        save_only_model=True,
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="chrfpp",
        greater_is_better=True,
        predict_with_generate=True,
        generation_num_beams=tn.NUM_BEAMS,
        generation_max_length=tn.MAX_LENGTH,
        logging_steps=t["logging_steps"],
        report_to="none",
        seed=seed,
        data_seed=seed,
    )
    trainer = Seq2SeqTrainer(
        model=model, args=args,
        data_collator=DataCollatorForSeq2Seq(tokenizer, model=model, label_pad_token_id=-100),
        train_dataset=PairDataset(tokenize_pairs(tokenizer, train_pairs, d["max_length"])),
        eval_dataset=PairDataset(tokenize_pairs(tokenizer, dev_pairs, d["max_length"])),
        processing_class=tokenizer,
        compute_metrics=make_compute_metrics(tokenizer, [p[1] for p in dev_pairs]),
        callbacks=[memory_callback()] if cuda else None,
    )
    start = time.perf_counter()
    trainer.train()
    train_minutes = (time.perf_counter() - start) / 60

    best_dir = run_dir / "best"
    trainer.model.config.use_cache = True
    trainer.save_model(str(best_dir))
    tokenizer.save_pretrained(str(best_dir))
    history = trainer.state.log_history
    memory = next((c for c in trainer.callback_handler.callbacks if hasattr(c, "train_gb")), None)
    summary = {
        "run": run_dir.name,
        "seed": seed,
        "base_model": cfg["model_id"],
        "base_revision": cfg["revision"],
        "config": cfg,
        "max_steps": max_steps,
        "n_train_pairs": len(train_pairs),
        "n_dev_eval_pairs": len(dev_pairs),
        "n_params": n_params,
        "n_trainable_params": n_trainable,
        "precision": precision,
        "hardware": tn.hardware(),
        "peak_gpu_memory_gb": {"train": round(memory.train_gb, 2), "dev_check": round(memory.eval_gb, 2)}
        if memory else None,
        "train_minutes": round(train_minutes, 1),
        "epochs": epoch_scores(history),
        "best_dev_chrfpp": round(trainer.state.best_metric, 2) if trainer.state.best_metric is not None else None,
        "best_checkpoint": Path(trainer.state.best_model_checkpoint).name if trainer.state.best_model_checkpoint else None,
        "train_loss": train_losses(history),
        "transformers_version": tn.package_version("transformers"),
        "torch_version": tn.package_version("torch"),
        "git_commit": tn.git_commit(),
    }
    (run_dir / "train_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    del trainer, model
    if cuda:
        torch.cuda.empty_cache()
    shutil.rmtree(run_dir / "trainer", ignore_errors=True)   # epoch checkpoints: the kept one is in best/
    return summary

# ------------------------------------------------------------------- translation


def split_inputs(cfg: dict, splits: Sequence[str]) -> dict[str, Path]:
    """dev comes from the config (the file the epoch was chosen on); other splits from data/clean."""
    return {s: Path(cfg["data"]["dev"]) if s == "dev" else tn.split_path(s) for s in splits}


def translate_splits(best_dir: Path, summary: dict, seed: int, inputs: dict[str, Path], system: str = SYSTEM,
                     batch_size: int = tn.BATCH_SIZE) -> list[Path]:
    """Decode with the baseline settings and write plan 11 prediction files with the training record."""
    translator = tn.Translator(str(best_dir), revision=None)
    written = []
    for split, data in inputs.items():
        rows = tn.read_jsonl(data)
        start = time.perf_counter()
        hyps, _ = tn.run_route([r["kk"] for r in rows], "direct",
                               lambda texts, s, t: translator.translate(texts, s, t, batch_size))
        meta = tn.build_meta(
            system=system, route="direct", split=split, seed=seed, rows=rows,
            forced_bos={tn.CODES["tr"]: translator.forced_bos("tr")}, batch_size=batch_size,
            infer_seconds=time.perf_counter() - start, model_id=f"{summary['base_model']} (fine-tuned)",
            revision=summary["base_revision"], role="contribution", n_params=translator.n_params,
            train_minutes=summary["train_minutes"],
            extra={"dtype": translator.dtype, "input": data.as_posix(), "training": {
                k: summary[k] for k in ("run", "n_train_pairs", "n_trainable_params", "precision",
                                        "peak_gpu_memory_gb", "epochs", "best_dev_chrfpp", "best_checkpoint",
                                        "hardware", "config")}})
        out = tn.prediction_path(system, seed, split)
        tn.write_run(rows, hyps, None, out, meta)
        print(f"wrote {out}", file=sys.stderr)
        written.append(out)
    return written

# -------------------------------------------------------------------------- cli


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True, help="training seed: 13, 42 or 2026")
    ap.add_argument("--config", default="configs/finetune.yaml")
    ap.add_argument("--splits", nargs="+", default=["dev"], help="splits to translate after training")
    ap.add_argument("--translate-only", action="store_true", help="skip training, use checkpoints/<run>/best")
    ap.add_argument("--no-translate", action="store_true", help="train only (dev sweeps)")
    ap.add_argument("--run-name", default=None, help="checkpoint folder name (default nllb600m_ft_seed<seed>)")
    ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--epochs", type=float, default=None)
    ap.add_argument("--batch-size", type=int, default=None)
    ap.add_argument("--grad-accum", type=int, default=None)
    ap.add_argument("--max-train-rows", type=int, default=None)
    ap.add_argument("--dev-eval-rows", type=int, default=None)
    ap.add_argument("--train", type=Path, default=None, help="train jsonl(.gz) instead of the config path")
    ap.add_argument("--dev", type=Path, default=None, help="dev jsonl(.gz) instead of the config path")
    ap.add_argument("--max-steps", type=int, default=None, help="smoke test: stop after N optimizer steps")
    args = ap.parse_args(argv)
    if args.seed not in SEEDS:
        print(f"warning: seed {args.seed} is not one of the plan seeds {SEEDS}", file=sys.stderr)
    if args.translate_only and args.no_translate:
        ap.error("--translate-only and --no-translate exclude each other")
    if args.run_name and not args.no_translate:
        ap.error("a custom --run-name is for dev sweeps: add --no-translate (only the chosen setting "
                 f"writes {SYSTEM} predictions)")
    return args


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    cfg = apply_overrides(load_config(args.config), args)
    run_dir = Path(cfg["output_dir"]) / run_name(args.seed, args.run_name)

    if args.translate_only:
        summary = json.loads((run_dir / "train_summary.json").read_text(encoding="utf-8"))
    else:
        run_dir.mkdir(parents=True, exist_ok=True)
        summary = train(cfg, args.seed, run_dir, args.max_steps)
        print(json.dumps({k: summary[k] for k in ("run", "epochs", "best_dev_chrfpp", "train_minutes",
                                                  "peak_gpu_memory_gb")}, indent=2), file=sys.stderr)
    if not args.no_translate:
        translate_splits(run_dir / "best", summary, args.seed, split_inputs(cfg, args.splits))


if __name__ == "__main__":
    main()
