"""Feature-by-feature reference/current comparisons."""

from __future__ import annotations

from collections import Counter

from .data import Dataset, is_missing, validate_schema
from .errors import ConfigurationError, DataValidationError
from .metrics import (
    bucket_counts,
    category_counts,
    kolmogorov_smirnov_distance,
    parse_finite_number,
    population_stability_index,
    quantile_edges,
    total_variation_distance,
)
from .models import CategoryShift, DriftReport, FeatureDrift

DEFAULT_THRESHOLDS = {
    "psi_warning": 0.10,
    "psi_critical": 0.25,
    "ks_warning": 0.10,
    "tvd_warning": 0.10,
    "missing_warning": 0.10,
}


def _validate_options(bins: int, max_categories: int, thresholds: dict[str, float]) -> None:
    if bins < 2 or bins > 100:
        raise ConfigurationError("--bins must be between 2 and 100.")
    if max_categories < 1 or max_categories > 1000:
        raise ConfigurationError("--max-categories must be between 1 and 1000.")
    for key, value in thresholds.items():
        if not 0.0 <= value <= 1.0:
            raise ConfigurationError(f"Threshold '{key}' must be between 0 and 1.")
    if thresholds["psi_critical"] < thresholds["psi_warning"]:
        raise ConfigurationError("--psi-critical must be greater than or equal to --psi-warning.")


def _infer_kind(values: tuple[str, ...]) -> str:
    present = [value for value in values if not is_missing(value)]
    if not present:
        return "categorical"
    return "numeric" if all(parse_finite_number(value) is not None for value in present) else "categorical"


def _numbers(dataset: Dataset, column: str) -> tuple[list[float], int]:
    numbers: list[float] = []
    missing = 0
    for row_number, raw in enumerate(dataset.values(column), start=2):
        if is_missing(raw):
            missing += 1
            continue
        parsed = parse_finite_number(raw)
        if parsed is None:
            raise DataValidationError(
                f"Column '{column}' is numeric in the reference data but has a non-finite or non-numeric value "
                f"in '{dataset.source}' near data row {row_number}."
            )
        numbers.append(parsed)
    return numbers, missing


def _categories(dataset: Dataset, column: str) -> tuple[list[str], int]:
    values: list[str] = []
    missing = 0
    for raw in dataset.values(column):
        if is_missing(raw):
            missing += 1
        else:
            values.append(raw)
    return values, missing


def _severity(
    psi: float,
    missing_change: float,
    thresholds: dict[str, float],
    *,
    ks: float | None = None,
    tvd: float | None = None,
) -> tuple[str, tuple[str, ...]]:
    alerts: list[str] = []
    critical = False
    if psi >= thresholds["psi_critical"]:
        alerts.append("psi_critical")
        critical = True
    elif psi >= thresholds["psi_warning"]:
        alerts.append("psi_warning")
    if ks is not None and ks >= thresholds["ks_warning"]:
        alerts.append("ks_warning")
        critical = critical or ks >= min(1.0, thresholds["ks_warning"] * 2)
    if tvd is not None and tvd >= thresholds["tvd_warning"]:
        alerts.append("tvd_warning")
        critical = critical or tvd >= min(1.0, thresholds["tvd_warning"] * 2)
    if abs(missing_change) >= thresholds["missing_warning"]:
        alerts.append("missing_rate_warning")
        critical = critical or abs(missing_change) >= min(1.0, thresholds["missing_warning"] * 2)
    if critical:
        return "critical", tuple(alerts)
    return ("warning", tuple(alerts)) if alerts else ("stable", ())


def _compare_numeric(
    reference: Dataset,
    current: Dataset,
    column: str,
    bins: int,
    thresholds: dict[str, float],
) -> FeatureDrift:
    ref_values, ref_missing = _numbers(reference, column)
    cur_values, cur_missing = _numbers(current, column)
    if not ref_values:
        raise DataValidationError(f"Numeric column '{column}' has no non-missing reference values.")
    edges = quantile_edges(ref_values, bins)
    psi = population_stability_index(bucket_counts(ref_values, edges), bucket_counts(cur_values, edges))
    ks = kolmogorov_smirnov_distance(ref_values, cur_values)
    ref_rate = ref_missing / len(reference.rows)
    cur_rate = cur_missing / len(current.rows)
    change = cur_rate - ref_rate
    status, alerts = _severity(psi, change, thresholds, ks=ks)
    return FeatureDrift(
        column, "numeric", len(reference.rows), len(current.rows), ref_rate, cur_rate, change,
        psi, ks_distance=ks, status=status, alerts=alerts
    )


def _compare_categorical(
    reference: Dataset,
    current: Dataset,
    column: str,
    max_categories: int,
    thresholds: dict[str, float],
) -> FeatureDrift:
    ref_values, ref_missing = _categories(reference, column)
    cur_values, cur_missing = _categories(current, column)
    if not ref_values:
        raise DataValidationError(f"Column '{column}' has no non-missing reference values to compare.")
    ref_counts, cur_counts, kept_categories = category_counts(ref_values, cur_values, max_categories)
    all_categories = sorted(set(ref_counts) | set(cur_counts))
    psi = population_stability_index(
        [ref_counts[category] for category in all_categories],
        [cur_counts[category] for category in all_categories],
    ) if all_categories else 0.0
    tvd = total_variation_distance(ref_counts, cur_counts)
    ref_rate = ref_missing / len(reference.rows)
    cur_rate = cur_missing / len(current.rows)
    change = cur_rate - ref_rate
    status, alerts = _severity(psi, change, thresholds, tvd=tvd)

    shifts: list[CategoryShift] = []
    ref_total = sum(ref_counts.values())
    cur_total = sum(cur_counts.values())
    labels = set(kept_categories)
    if "(other/rare)" in ref_counts or "(other/rare)" in cur_counts:
        labels.add("(other/rare)")
    for category in sorted(labels):
        ref_share = ref_counts[category] / ref_total if ref_total else 0.0
        cur_share = cur_counts[category] / cur_total if cur_total else 0.0
        shifts.append(CategoryShift(category, ref_share, cur_share, cur_share - ref_share))
    shifts.sort(key=lambda item: abs(item.change), reverse=True)
    return FeatureDrift(
        column, "categorical", len(reference.rows), len(current.rows), ref_rate, cur_rate, change,
        psi, tvd=tvd, top_category_shifts=tuple(shifts[:10]), status=status, alerts=alerts
    )


def compare_datasets(
    reference: Dataset,
    current: Dataset,
    *,
    bins: int = 10,
    max_categories: int = 50,
    thresholds: dict[str, float] | None = None,
) -> DriftReport:
    """Compare two snapshots and return a serializable feature-level report."""
    active_thresholds = dict(DEFAULT_THRESHOLDS)
    if thresholds:
        unknown = set(thresholds) - set(DEFAULT_THRESHOLDS)
        if unknown:
            raise ConfigurationError("Unknown threshold(s): " + ", ".join(sorted(unknown)) + ".")
        active_thresholds.update(thresholds)
    _validate_options(bins, max_categories, active_thresholds)
    validate_schema(reference, current)

    features: list[FeatureDrift] = []
    for column in reference.headers:
        kind = _infer_kind(reference.values(column))
        if kind == "numeric":
            feature = _compare_numeric(reference, current, column, bins, active_thresholds)
        else:
            feature = _compare_categorical(reference, current, column, max_categories, active_thresholds)
        features.append(feature)

    return DriftReport.create(
        reference_rows=len(reference.rows),
        current_rows=len(current.rows),
        features=tuple(features),
        bins=bins,
        max_categories=max_categories,
        thresholds=active_thresholds,
    )
