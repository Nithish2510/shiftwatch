"""Command-line interface for ShiftWatch."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .data import load_csv
from .engine import DEFAULT_THRESHOLDS, compare_datasets
from .errors import ShiftWatchError
from .report import write_json, write_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shiftwatch",
        description="Compare a reference CSV with a current CSV and report feature drift.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    compare = subparsers.add_parser("compare", help="compare two tabular snapshots")
    compare.add_argument("--reference", required=True, help="reference CSV used during model development")
    compare.add_argument("--current", required=True, help="current CSV snapshot to inspect")
    compare.add_argument("--json", dest="json_path", help="write a structured JSON report")
    compare.add_argument("--markdown", dest="markdown_path", help="write a readable Markdown report")
    compare.add_argument("--bins", type=int, default=10, help="reference quantile bins for numeric PSI (2-100)")
    compare.add_argument("--max-categories", type=int, default=50, help="top reference categories to keep (1-1000)")
    compare.add_argument("--psi-warning", type=float, default=DEFAULT_THRESHOLDS["psi_warning"])
    compare.add_argument("--psi-critical", type=float, default=DEFAULT_THRESHOLDS["psi_critical"])
    compare.add_argument("--ks-warning", type=float, default=DEFAULT_THRESHOLDS["ks_warning"])
    compare.add_argument("--tvd-warning", type=float, default=DEFAULT_THRESHOLDS["tvd_warning"])
    compare.add_argument("--missing-warning", type=float, default=DEFAULT_THRESHOLDS["missing_warning"])
    compare.add_argument(
        "--fail-on-alert", action="store_true",
        help="return exit code 2 if any feature is warning or critical",
    )
    return parser


def _print_summary(report) -> None:
    print("ShiftWatch comparison complete")
    print(f"Reference rows: {report.reference_rows} | Current rows: {report.current_rows}")
    print(f"Features: {len(report.features)} | Warnings: {report.warning_count} | Critical: {report.critical_count}")
    print()
    print(f"{'Feature':<24} {'Type':<12} {'PSI':>8} {'KS/TVD':>8} {'Missing change':>15}  Status")
    print("-" * 78)
    for feature in report.features:
        distance = feature.ks_distance if feature.ks_distance is not None else feature.tvd
        distance_text = "—" if distance is None else f"{distance:.3f}"
        print(
            f"{feature.name[:24]:<24} {feature.kind:<12} {feature.psi:>8.3f} {distance_text:>8} "
            f"{feature.missing_rate_change:>10.3f}  {feature.status}"
        )


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "compare":
        parser.error("unknown command")
    thresholds = {
        "psi_warning": args.psi_warning,
        "psi_critical": args.psi_critical,
        "ks_warning": args.ks_warning,
        "tvd_warning": args.tvd_warning,
        "missing_warning": args.missing_warning,
    }
    try:
        reference = load_csv(args.reference)
        current = load_csv(args.current)
        report = compare_datasets(
            reference, current, bins=args.bins, max_categories=args.max_categories, thresholds=thresholds
        )
        _print_summary(report)
        if args.json_path:
            write_json(report, args.json_path)
            print(f"JSON report: {args.json_path}")
        if args.markdown_path:
            write_markdown(report, args.markdown_path)
            print(f"Markdown report: {args.markdown_path}")
    except (ShiftWatchError, OSError, ValueError) as exc:
        print(f"shiftwatch: {exc}", file=sys.stderr)
        return 1
    if args.fail_on_alert and report.alert_count:
        return 2
    return 0
