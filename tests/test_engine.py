from __future__ import annotations

import unittest

from shiftwatch.data import Dataset
from shiftwatch.engine import compare_datasets
from shiftwatch.errors import ConfigurationError, DataValidationError


def dataset(column: str, values: list[str], name: str = "<memory>") -> Dataset:
    return Dataset((column,), tuple({column: value} for value in values), name)


class EngineTests(unittest.TestCase):
    def test_identical_numeric_snapshot_is_stable(self) -> None:
        sample = dataset("amount", ["1", "2", "3", "4"])
        report = compare_datasets(sample, sample)
        feature = report.features[0]
        self.assertEqual(feature.kind, "numeric")
        self.assertEqual(feature.status, "stable")
        self.assertAlmostEqual(feature.psi, 0.0)
        self.assertEqual(feature.ks_distance, 0.0)

    def test_shifted_numeric_snapshot_is_flagged(self) -> None:
        reference = dataset("amount", ["1", "2", "3", "4"])
        current = dataset("amount", ["10", "11", "12", "13"])
        feature = compare_datasets(reference, current).features[0]
        self.assertEqual(feature.status, "critical")
        self.assertIn("psi_critical", feature.alerts)
        self.assertEqual(feature.ks_distance, 1.0)

    def test_categorical_drift_has_tvd_and_share_changes(self) -> None:
        reference = dataset("region", ["north", "north", "south", "south"])
        current = dataset("region", ["east", "east", "east", "east"])
        feature = compare_datasets(reference, current).features[0]
        self.assertEqual(feature.kind, "categorical")
        self.assertEqual(feature.tvd, 1.0)
        self.assertEqual(feature.status, "critical")
        self.assertGreater(len(feature.top_category_shifts), 0)

    def test_missing_rate_change_is_reported(self) -> None:
        reference = dataset("amount", ["1", "2", "3", "4"])
        current = dataset("amount", ["1", "NA", "", "4"])
        feature = compare_datasets(reference, current).features[0]
        self.assertEqual(feature.current_missing_rate, 0.5)
        self.assertEqual(feature.missing_rate_change, 0.5)
        self.assertIn("missing_rate_warning", feature.alerts)

    def test_current_schema_order_does_not_change_feature_order(self) -> None:
        reference = Dataset(("amount", "kind"), (
            {"amount": "1", "kind": "a"}, {"amount": "2", "kind": "b"}
        ))
        current = Dataset(("kind", "amount"), (
            {"kind": "a", "amount": "1"}, {"kind": "b", "amount": "2"}
        ))
        report = compare_datasets(reference, current)
        self.assertEqual([feature.name for feature in report.features], ["amount", "kind"])

    def test_numeric_reference_rejects_text_in_current_data(self) -> None:
        reference = dataset("amount", ["1", "2"])
        current = Dataset(("amount",), ({"amount": "unknown"},))
        with self.assertRaisesRegex(DataValidationError, "non-numeric"):
            compare_datasets(reference, current)

    def test_all_missing_reference_column_is_rejected(self) -> None:
        reference = dataset("status", ["NA", ""])
        current = dataset("status", ["ok", "ready"])
        with self.assertRaisesRegex(DataValidationError, "no non-missing reference values"):
            compare_datasets(reference, current)

    def test_invalid_options_and_unknown_thresholds_are_rejected(self) -> None:
        sample = dataset("amount", ["1", "2"])
        with self.assertRaises(ConfigurationError):
            compare_datasets(sample, sample, bins=1)
        with self.assertRaises(ConfigurationError):
            compare_datasets(sample, sample, thresholds={"surprise": 0.2})
        with self.assertRaises(ConfigurationError):
            compare_datasets(sample, sample, thresholds={"psi_warning": 0.4, "psi_critical": 0.2})

    def test_report_summary_counts_features_once(self) -> None:
        report = compare_datasets(dataset("amount", ["1", "2"]), dataset("amount", ["20", "30"]))
        self.assertEqual(report.alert_count, report.warning_count + report.critical_count)
        self.assertEqual(len(report.to_dict()["features"]), 1)


if __name__ == "__main__":
    unittest.main()
