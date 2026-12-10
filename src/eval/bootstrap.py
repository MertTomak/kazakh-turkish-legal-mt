"""Bootstrap resampling over test sentences (Koehn, 2004).

* bootstrap_ci: 95% percentile confidence interval of one system's score.
* paired_bootstrap: compares two systems on the SAME resampled sentences.
  It reports the score difference, its 95% interval, and p, the share of
  resamples in which system A is NOT better than system B.

The defaults (1000 resamples, seed 2026) are fixed so that every reported
interval can be reproduced exactly.
"""
from __future__ import annotations

import numpy as np

from src.eval.metrics import score_from_stats, sentence_stats

N_RESAMPLES = 1000
SEED = 2026


def _resample_indices(n_sentences: int, n_resamples: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.integers(0, n_sentences, size=(n_resamples, n_sentences))


def _resampled_scores(metric, stats: np.ndarray, idx: np.ndarray) -> np.ndarray:
    return np.array([score_from_stats(metric, stats[row].sum(axis=0)) for row in idx])


def bootstrap_ci(metric, hyps, refs, n_resamples=N_RESAMPLES, seed=SEED, alpha=0.05):
    """Return (low, high) percentile interval of the corpus score."""
    stats = sentence_stats(metric, hyps, refs)
    idx = _resample_indices(len(hyps), n_resamples, seed)
    scores = _resampled_scores(metric, stats, idx)
    low, high = np.percentile(scores, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(low), float(high)


def paired_bootstrap(metric, hyps_a, hyps_b, refs, n_resamples=N_RESAMPLES, seed=SEED, alpha=0.05):
    """Paired comparison of system A against system B on the same sentences."""
    if len(hyps_a) != len(hyps_b):
        raise ValueError("both systems must translate the same sentences")
    stats_a = sentence_stats(metric, hyps_a, refs)
    stats_b = sentence_stats(metric, hyps_b, refs)
    idx = _resample_indices(len(refs), n_resamples, seed)
    delta = _resampled_scores(metric, stats_a, idx) - _resampled_scores(metric, stats_b, idx)
    observed = score_from_stats(metric, stats_a.sum(axis=0)) - score_from_stats(metric, stats_b.sum(axis=0))
    low, high = np.percentile(delta, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return {
        "delta": float(observed),
        "ci95": [float(low), float(high)],
        "p_value": float(np.mean(delta <= 0)),
        "a_wins_share": float(np.mean(delta > 0)),
        "n_resamples": n_resamples,
        "seed": seed,
    }
