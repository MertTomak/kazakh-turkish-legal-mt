"""Corpus-level MT metrics computed with sacreBLEU.

Main metric: chrF++ (character n-grams up to 6 + word n-grams up to 2).
Kazakh and Turkish are agglutinative: one wrong suffix makes a whole word
wrong for BLEU, while chrF++ still gives credit for the shared characters.

Secondary metric: BLEU (sacreBLEU defaults: 13a tokenizer, mixed case,
exponential smoothing). The signature of every metric is stored with each
result so that the numbers can be reproduced.

Both metrics are "decomposable": a corpus score is computed from summed
per-sentence statistics. We expose those statistics so that bootstrap
resampling (see bootstrap.py) can re-score thousands of resamples quickly.
"""
from __future__ import annotations

import numpy as np
from sacrebleu.metrics import BLEU, CHRF

METRIC_NAMES = ("chrfpp", "bleu")


def make_metric(name: str):
    """Return a fresh sacreBLEU metric object for one of METRIC_NAMES."""
    if name == "chrfpp":
        return CHRF(word_order=2)
    if name == "bleu":
        return BLEU()
    raise ValueError(f"unknown metric: {name!r} (expected one of {METRIC_NAMES})")


def corpus_score(metric, hyps: list[str], refs: list[str]) -> float:
    """Corpus score on the 0-100 scale with a single reference per sentence."""
    _check_lengths(hyps, refs)
    return float(metric.corpus_score(hyps, [refs]).score)


def sentence_stats(metric, hyps: list[str], refs: list[str]) -> np.ndarray:
    """Per-sentence sufficient statistics, shape (n_sentences, n_stats)."""
    _check_lengths(hyps, refs)
    stats = metric._extract_corpus_statistics(hyps, [refs])
    return np.asarray(stats, dtype=np.float64)


def score_from_stats(metric, summed: np.ndarray) -> float:
    """Corpus score from statistics summed over a (re)sample of sentences."""
    return float(metric._compute_score_from_stats(summed.tolist()).score)


def score_all(hyps: list[str], refs: list[str]) -> dict:
    """All metrics with their sacreBLEU signatures."""
    out = {}
    for name in METRIC_NAMES:
        metric = make_metric(name)
        out[name] = {
            "score": corpus_score(metric, hyps, refs),
            "signature": str(metric.get_signature()),
        }
    return out


def _check_lengths(hyps: list[str], refs: list[str]) -> None:
    if len(hyps) != len(refs):
        raise ValueError(f"{len(hyps)} hypotheses but {len(refs)} references")
    if not hyps:
        raise ValueError("empty input")
