"""CSV loading and safe dataset validation."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from .errors import DataValidationError

MISSING_TOKENS = {"", "na", "n/a", "null", "none", "nan"}


@dataclass(frozen=True)
class Dataset:
    headers: tuple[str, ...]
    rows: tuple[dict[str, str], ...]
    source: str = "<memory>"

    def values(self, column: str) -> tuple[str, ...]:
        return tuple(row[column] for row in self.rows)


def is_missing(value: str | None) -> bool:
    return value is None or value.strip().casefold() in MISSING_TOKENS


def load_csv(path: str | Path) -> Dataset:
    """Load a rectangular CSV, preserving cell text for explicit inference."""
    file_path = Path(path)
    try:
        handle = file_path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise DataValidationError(f"Cannot open CSV '{file_path}': {exc}") from exc

    with handle:
        reader = csv.reader(handle)
        try:
            raw_headers = next(reader)
        except StopIteration as exc:
            raise DataValidationError(f"CSV '{file_path}' is empty.") from exc
        headers = tuple(header.strip() for header in raw_headers)
        if not headers or any(not header for header in headers):
            raise DataValidationError(f"CSV '{file_path}' has a blank column name.")
        if len(set(headers)) != len(headers):
            raise DataValidationError(f"CSV '{file_path}' contains duplicate column names.")

        rows: list[dict[str, str]] = []
        for line_number, cells in enumerate(reader, start=2):
            if not cells or all(not cell.strip() for cell in cells):
                continue
            if len(cells) != len(headers):
                raise DataValidationError(
                    f"CSV '{file_path}' line {line_number} has {len(cells)} values; expected {len(headers)}."
                )
            rows.append({header: cell.strip() for header, cell in zip(headers, cells, strict=True)})

    if not rows:
        raise DataValidationError(f"CSV '{file_path}' has a header but no data rows.")
    return Dataset(headers, tuple(rows), str(file_path))


def validate_schema(reference: Dataset, current: Dataset) -> None:
    """Ensure both inputs contain the same named columns, independent of order."""
    ref_set = set(reference.headers)
    cur_set = set(current.headers)
    missing = sorted(ref_set - cur_set)
    added = sorted(cur_set - ref_set)
    if missing or added:
        details = []
        if missing:
            details.append("missing in current: " + ", ".join(missing))
        if added:
            details.append("new in current: " + ", ".join(added))
        raise DataValidationError("Schema mismatch (" + "; ".join(details) + ").")
