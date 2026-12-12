"""Transparent tabular data-drift checks."""

from .engine import compare_datasets
from .models import DriftReport, FeatureDrift

__all__ = ["DriftReport", "FeatureDrift", "compare_datasets"]
__version__ = "0.1.0"
