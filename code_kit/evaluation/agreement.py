"""Agreement between two raters, such as an instructor and a model, on an ordered scale."""
from __future__ import annotations

from collections import Counter
from statistics import pvariance
from typing import Sequence


def exact(a: Sequence[int], b: Sequence[int]) -> float:
    return sum(x == y for x, y in zip(a, b, strict=True)) / len(a)


def weighted_kappa(a: Sequence[int], b: Sequence[int]) -> float:
    """Quadratic weighted kappa: 1 is perfect, 0 is what the raters' habits alone would produce by chance."""
    n = len(a)
    counts_a, counts_b = Counter(a), Counter(b)
    observed = sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) / n
    expected = sum(counts_a[i] * counts_b[j] * (i - j) ** 2 for i in counts_a for j in counts_b) / n**2
    return 1 - observed / expected if expected else float("nan")


def mean_difference(a: Sequence[int], b: Sequence[int]) -> float:
    """How much higher b scores than a on average. Kappa alone hides a rater who is always generous."""
    return sum(y - x for x, y in zip(a, b, strict=True)) / len(a)


def standardized_difference(a: Sequence[int], b: Sequence[int]) -> float:
    """The same difference in standard deviations, so that it can be compared across scales."""
    spread = ((pvariance(a) + pvariance(b)) / 2) ** 0.5
    return mean_difference(a, b) / spread if spread else float("nan")
