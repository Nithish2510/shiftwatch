"""Dependency-free distribution metrics with explicit, testable behavior."""

from __future__ import annotations

import math
from bisect import bisect_left
from collections import Counter
from collections.abc import Sequence

EPSILON = 1e-6


def parse_finite_number(value: str) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def quantile_edges(values: Sequence[float], bins: int) -> tuple[float, ...]:
    """Return unique cut values derived only from the reference sample."""
    if bins < 2:
        return ()
    ordered = sorted(values)
    if len(ordered) < 2 or ordered[0] == ordered[-1]:
        return ()
    edges: list[float] = []
    for position in range(1, bins):
        index = math.ceil(position * len(ordered) / bins) - 1
        if 0 <= index < len(ordered) - 1:
            edge = ordered[index]
            if not edges or edge > edges[-1]:
                edges.append(edge)
    return tuple(edges)


def bucket_counts(values: Sequence[float], edges: Sequence[float]) -> list[int]:
    counts = [0] * (len(edges) + 1)
    for value in values:
        counts[bisect_left(edges, value)] += 1
    return counts


def population_stability_index(reference_counts: Sequence[int], current_counts: Sequence[int]) -> float:
    """Calculate PSI from aligned bucket counts using a tiny empty-bin smoothing."""
    if len(reference_counts) != len(current_counts) or not reference_counts:
        raise ValueError("PSI requires equally sized, non-empty count sequences.")
    ref_total = sum(reference_counts)
    cur_total = sum(current_counts)
    if ref_total <= 0 or cur_total <= 0:
        return 0.0
    bucket_count = len(reference_counts)
    ref_probs = [(count + EPSILON) / (ref_total + EPSILON * bucket_count) for count in reference_counts]
    cur_probs = [(count + EPSILON) / (cur_total + EPSILON * bucket_count) for count in current_counts]
    return math.fsum((cur - ref) * math.log(cur / ref) for ref, cur in zip(ref_probs, cur_probs, strict=True))


def kolmogorov_smirnov_distance(reference: Sequence[float], current: Sequence[float]) -> float:
    """Return the two-sample empirical CDF distance (not a p-value)."""
    if not reference or not current:
        return 0.0
    ref = sorted(reference)
    cur = sorted(current)
    i = j = 0
    distance = 0.0
    while i < len(ref) or j < len(cur):
        if j >= len(cur) or (i < len(ref) and ref[i] <= cur[j]):
            value = ref[i]
        else:
            value = cur[j]
        while i < len(ref) and ref[i] <= value:
            i += 1
        while j < len(cur) and cur[j] <= value:
            j += 1
        distance = max(distance, abs(i / len(ref) - j / len(cur)))
    return distance


def category_counts(
    reference: Sequence[str], current: Sequence[str], max_categories: int
) -> tuple[Counter[str], Counter[str], tuple[str, ...]]:
    """Keep frequent reference categories and group the rest as a single bucket."""
    ref_counts = Counter(reference)
    current_counts = Counter(current)
    keep = tuple(category for category, _ in ref_counts.most_common(max_categories))
    keep_set = set(keep)
    grouped_ref: Counter[str] = Counter()
    grouped_current: Counter[str] = Counter()
    for category, count in ref_counts.items():
        grouped_ref[category if category in keep_set else "(other/rare)"] += count
    for category, count in current_counts.items():
        grouped_current[category if category in keep_set else "(other/rare)"] += count
    return grouped_ref, grouped_current, keep


def total_variation_distance(reference_counts: Counter[str], current_counts: Counter[str]) -> float:
    ref_total = sum(reference_counts.values())
    cur_total = sum(current_counts.values())
    if ref_total <= 0 or cur_total <= 0:
        return 0.0
    categories = set(reference_counts) | set(current_counts)
    return 0.5 * math.fsum(
        abs(reference_counts[category] / ref_total - current_counts[category] / cur_total)
        for category in categories
    )
