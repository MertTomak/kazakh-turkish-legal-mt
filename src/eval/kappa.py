"""Cohen's kappa for two raters who label the same items.

kappa = (p_o - p_e) / (1 - p_e)
  p_o: observed agreement, the share of items with the same label
  p_e: agreement expected by chance, from each rater's label frequencies

1 means perfect agreement, 0 means chance level, below 0 means worse than chance.
Raw agreement can look high when one label dominates; kappa removes that effect.

A 95% bootstrap interval is computed by resampling items (1000 resamples, seed 2026),
the same procedure as the metric intervals in bootstrap.py.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

N_RESAMPLES = 1000
SEED = 2026


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    """Kappa of two label lists of equal length. None for an empty list."""
    if len(a) != len(b):
        raise ValueError(f"{len(a)} labels against {len(b)}")
    n = len(a)
    if n == 0:
        return None
    p_o = sum(x == y for x, y in zip(a, b)) / n
    count_a, count_b = Counter(a), Counter(b)
    p_e = sum(count_a[label] * count_b[label] for label in count_a) / (n * n)
    if p_e == 1:  # both raters used one and the same label for every item
        return 1.0
    return (p_o - p_e) / (1 - p_e)


def agreement(a: list[str], b: list[str]) -> float | None:
    return sum(x == y for x, y in zip(a, b)) / len(a) if a else None


def kappa_ci(a: list[str], b: list[str], n_resamples: int = N_RESAMPLES, seed: int = SEED) -> list[float] | None:
    """95% percentile bootstrap interval of kappa over items."""
    if len(a) < 2:
        return None
    rng = np.random.default_rng(seed)
    a_arr, b_arr = np.array(a, dtype=object), np.array(b, dtype=object)
    values = []
    for _ in range(n_resamples):
        idx = rng.integers(0, len(a), size=len(a))
        k = cohen_kappa(list(a_arr[idx]), list(b_arr[idx]))
        if k is not None:
            values.append(k)
    low, high = np.percentile(values, [2.5, 97.5])
    return [float(low), float(high)]


def confusion(a: list[str], b: list[str]) -> dict[str, dict[str, int]]:
    """Counts of (label of a, label of b), for the disagreement tables."""
    table: dict[str, dict[str, int]] = {}
    for x, y in zip(a, b):
        table.setdefault(x, {}).setdefault(y, 0)
        table[x][y] += 1
    return table


def summary(a: list[str], b: list[str]) -> dict:
    return {"n": len(a), "kappa": cohen_kappa(a, b), "kappa_ci95": kappa_ci(a, b),
            "agreement": agreement(a, b), "confusion": confusion(a, b)}
