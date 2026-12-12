from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from shiftwatch.cli import main
from shiftwatch.data import Dataset
from shiftwatch.engine import compare_datasets
from shiftwatch.report import render_markdown, write_json, write_markdown


class ReportAndCliTests(unittest.TestCase):
    def example_path(self, name: str) -> str:
        return str(Path(__file__).parents[1] / "examples" / name)

    def test_markdown_and_json_reports_include_summary_and_features(self) -> None:
        reference = Dataset(("group",), ({"group": "a"}, {"group": "b"}))
        current = Dataset(("group",), ({"group": "c"}, {"group": "c"}))
        report = compare_datasets(reference, current)
        markdown = render_markdown(report)
        self.assertIn("# ShiftWatch drift report", markdown)
        self.assertIn("### group", markdown)
        with tempfile.TemporaryDirectory() as folder:
            json_path = Path(folder) / "nested" / "report.json"
            md_path = Path(folder) / "nested" / "report.md"
            write_json(report, json_path)
            write_markdown(report, md_path)
            content = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(content["feature_count"], 1)
            self.assertIn("drift report", md_path.read_text(encoding="utf-8"))

    def test_cli_writes_both_report_formats(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            json_path = Path(folder) / "out.json"
            md_path = Path(folder) / "out.md"
            result = main([
                "compare", "--reference", self.example_path("reference.csv"),
                "--current", self.example_path("current.csv"), "--json", str(json_path),
                "--markdown", str(md_path),
            ])
            self.assertEqual(result, 0)
            self.assertTrue(json_path.exists())
            self.assertTrue(md_path.exists())

    def test_cli_fail_on_alert_returns_two_and_bad_path_returns_one(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            result = main([
                "compare", "--reference", self.example_path("reference.csv"),
                "--current", self.example_path("current.csv"), "--fail-on-alert",
            ])
        self.assertEqual(result, 2)
        self.assertIn("comparison complete", stdout.getvalue())
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            missing = main(["compare", "--reference", "does-not-exist.csv", "--current", "also-missing.csv"])
        self.assertEqual(missing, 1)
        self.assertIn("Cannot open CSV", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
