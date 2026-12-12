from __future__ import annotations

import unittest

from shiftwatch.metrics import (
    bucket_counts,
    category_counts,
    kolmogorov_smirnov_distance,
    parse_finite_number,
    population_stability_index,
    quantile_edges,
    total_variation_distance,
)


class MetricTests(unittest.TestCase):
    def test_parse_finite_number_rejects_non_finite_values(self) -> None:
        self.assertEqual(parse_finite_number("1.25"), 1.25)
        self.assertIsNone(parse_finite_number("abc"))
        self.assertIsNone(parse_finite_number("nan"))
        self.assertIsNone(parse_finite_number("inf"))

    def test_quantile_edges_are_reference_based_and_unique(self) -> None:
        self.assertEqual(quantile_edges([4.0, 4.0, 4.0], 10), ())
        edges = quantile_edges([1.0, 1.0, 2.0, 3.0, 4.0], 4)
        self.assertEqual(edges, tuple(sorted(set(edges))))
        self.assertTrue(all(edge < 4.0 for edge in edges))

    def test_bucket_counts_include_every_value(self) -> None:
        counts = bucket_counts([0.0, 1.0, 2.0, 5.0], [1.0, 3.0])
        self.assertEqual(counts, [2, 1, 1])

    def test_psi_is_zero_for_same_distribution_and_positive_for_shift(self) -> None:
        same = population_stability_index([4, 0], [4, 0])
        shifted = population_stability_index([4, 0], [0, 4])
        self.assertAlmostEqual(same, 0.0)
        self.assertGreater(shifted, 1.0)

    def test_psi_rejects_misaligned_counts(self) -> None:
        with self.assertRaises(ValueError):
            population_stability_index([1], [1, 0])

    def test_ks_distance_covers_identical_and_separated_samples(self) -> None:
        self.assertEqual(kolmogorov_smirnov_distance([1, 2], [1, 2]), 0.0)
        self.assertEqual(kolmogorov_smirnov_distance([1, 2], [10, 11]), 1.0)
        self.assertEqual(kolmogorov_smirnov_distance([], [10]), 0.0)

    def test_tvd_and_category_grouping(self) -> None:
        ref, cur, kept = category_counts(["a", "a", "b"], ["a", "c", "c"], 1)
        self.assertEqual(kept, ("a",))
        self.assertAlmostEqual(total_variation_distance(ref, cur), 1 / 3)
        self.assertAlmostEqual(total_variation_distance(ref, ref), 0.0)


if __name__ == "__main__":
    unittest.main()
