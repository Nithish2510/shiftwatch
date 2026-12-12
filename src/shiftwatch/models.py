"""Small immutable records used by the comparison engine and reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class CategoryShift:
    category: str
    reference_share: float
    current_share: float
    change: float


@dataclass(frozen=True)
class FeatureDrift:
    name: str
    kind: str
    reference_count: int
    current_count: int
    reference_missing_rate: float
    current_missing_rate: float
    missing_rate_change: float
    psi: float
    ks_distance: float | None = None
    tvd: float | None = None
    top_category_shifts: tuple[CategoryShift, ...] = ()
    status: str = "stable"
    alerts: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DriftReport:
    generated_at: str
    reference_rows: int
    current_rows: int
    features: tuple[FeatureDrift, ...]
    bins: int
    max_categories: int
    thresholds: dict[str, float]

    @classmethod
    def create(
        cls,
        *,
        reference_rows: int,
        current_rows: int,
        features: tuple[FeatureDrift, ...],
        bins: int,
        max_categories: int,
        thresholds: dict[str, float],
    ) -> "DriftReport":
        timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        return cls(timestamp, reference_rows, current_rows, features, bins, max_categories, thresholds)

    @property
    def warning_count(self) -> int:
        return sum(feature.status == "warning" for feature in self.features)

    @property
    def critical_count(self) -> int:
        return sum(feature.status == "critical" for feature in self.features)

    @property
    def alert_count(self) -> int:
        return self.warning_count + self.critical_count

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "reference_rows": self.reference_rows,
            "current_rows": self.current_rows,
            "feature_count": len(self.features),
            "warning_count": self.warning_count,
            "critical_count": self.critical_count,
            "bins": self.bins,
            "max_categories": self.max_categories,
            "thresholds": dict(self.thresholds),
            "features": [feature.to_dict() for feature in self.features],
        }
