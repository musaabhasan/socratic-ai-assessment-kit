"""Students needed per group to detect a difference in means, with and without whole classes as the unit."""
from __future__ import annotations

import math
from statistics import NormalDist


def per_group(effect: float, power: float = 0.80, alpha: float = 0.05) -> int:
    z = NormalDist().inv_cdf
    return math.ceil(2 * ((z(1 - alpha / 2) + z(power)) / effect) ** 2)


def per_group_clustered(effect: float, class_size: int, icc: float, **kwargs) -> int:
    """icc is the share of the variation in scores that lies between classes."""
    return math.ceil(per_group(effect, **kwargs) * (1 + (class_size - 1) * icc))


if __name__ == "__main__":
    for d in (0.2, 0.36, 0.5, 0.8):
        print(d, per_group(d), per_group_clustered(d, 25, 0.10))
