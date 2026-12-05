"""Baseline distance for complete, already-standardized compatible vectors."""
import math
from collections.abc import Sequence


def weighted_distance(a: Sequence[float], b: Sequence[float], weights: Sequence[float] | None = None) -> float:
    """Weighted root mean squared difference. Smaller means closer, not better."""
    if not len(a) or len(a) != len(b):
        raise ValueError("Vectors must have equal nonzero lengths")
    w = [1.0] * len(a) if weights is None else list(weights)
    if len(w) != len(a) or not all(math.isfinite(x) and x >= 0 for x in w) or sum(w) <= 0:
        raise ValueError("Weights must be finite, nonnegative, and have positive sum")
    if not all(math.isfinite(x) for v in (a, b) for x in v):
        raise ValueError("Missing or nonfinite features are not supported in this baseline")
    return math.sqrt(sum(wi * (x - y) ** 2 for x, y, wi in zip(a, b, w)) / sum(w))
