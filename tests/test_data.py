from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from shiftwatch.data import Dataset, is_missing, load_csv, validate_schema
from shiftwatch.errors import DataValidationError


class DataTests(unittest.TestCase):
    def write_csv(self, folder: str, name: str, content: str) -> Path:
        path = Path(folder) / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_loads_bom_and_ignores_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_csv(folder, "bom.csv", "\ufeffa,b\n1,2\n\n3,4\n")
            data = load_csv(path)
        self.assertEqual(data.headers, ("a", "b"))
        self.assertEqual(len(data.rows), 2)
        self.assertEqual(data.values("b"), ("2", "4"))

    def test_rejects_duplicate_or_blank_headers(self) -> None:
        for content in ("a,a\n1,2\n", "a, \n1,2\n"):
            with self.subTest(content=content), tempfile.TemporaryDirectory() as folder:
                path = self.write_csv(folder, "bad.csv", content)
                with self.assertRaises(DataValidationError):
                    load_csv(path)

    def test_rejects_wrong_width_rows_and_empty_data(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            wrong_width = self.write_csv(folder, "wide.csv", "a,b\n1,2,3\n")
            no_rows = self.write_csv(folder, "empty.csv", "a,b\n")
            with self.assertRaisesRegex(DataValidationError, "expected 2"):
                load_csv(wrong_width)
            with self.assertRaisesRegex(DataValidationError, "no data rows"):
                load_csv(no_rows)

    def test_missing_tokens_are_case_insensitive(self) -> None:
        for value in ("", "  ", "NA", "n/a", "null", "None", "NaN"):
            with self.subTest(value=value):
                self.assertTrue(is_missing(value))
        self.assertFalse(is_missing("0"))

    def test_schema_ignores_order_but_reports_added_and_missing(self) -> None:
        reference = Dataset(("a", "b"), ({"a": "1", "b": "2"},))
        reordered = Dataset(("b", "a"), ({"b": "2", "a": "1"},))
        validate_schema(reference, reordered)
        changed = Dataset(("a", "c"), ({"a": "1", "c": "3"},))
        with self.assertRaisesRegex(DataValidationError, "missing in current: b; new in current: c"):
            validate_schema(reference, changed)


if __name__ == "__main__":
    unittest.main()
