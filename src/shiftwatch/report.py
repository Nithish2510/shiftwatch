"""JSON and Markdown report rendering."""

from __future__ import annotations

import json
from pathlib import Path

from .models import DriftReport, FeatureDrift


def _format(value: float | None) -> str:
    return "—" if value is None else f"{value:.3f}"


def render_markdown(report: DriftReport) -> str:
    lines = [
        "# ShiftWatch drift report",
        "",
        f"- Generated: `{report.generated_at}`",
        f"- Reference rows: **{report.reference_rows}**",
        f"- Current rows: **{report.current_rows}**",
        f"- Features: **{len(report.features)}**",
        f"- Warnings: **{report.warning_count}** · Critical: **{report.critical_count}**",
        "",
        "| Feature | Type | PSI | KS / TVD | Missing rate change | Status |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for feature in report.features:
        distance = feature.ks_distance if feature.ks_distance is not None else feature.tvd
        lines.append(
            f"| `{feature.name}` | {feature.kind} | {_format(feature.psi)} | {_format(distance)} | "
            f"{_format(feature.missing_rate_change)} | **{feature.status}** |"
        )
    lines.extend(["", "## Feature details", ""])
    for feature in report.features:
        lines.extend(_feature_markdown(feature))
    lines.extend([
        "## Interpretation",
        "",
        "Alerts indicate distribution differences that may deserve investigation. They do not establish model quality, "
        "causation, or the need to retrain. Review data collection changes and model performance before taking action.",
        "",
    ])
    return "\n".join(lines)


def _feature_markdown(feature: FeatureDrift) -> list[str]:
    lines = [
        f"### {feature.name}",
        "",
        f"- Type: {feature.kind}",
        f"- PSI: {_format(feature.psi)}",
    ]
    if feature.ks_distance is not None:
        lines.append(f"- KS distance: {_format(feature.ks_distance)}")
    if feature.tvd is not None:
        lines.append(f"- Total variation distance: {_format(feature.tvd)}")
    lines.extend([
        f"- Missing rate: {_format(feature.reference_missing_rate)} → {_format(feature.current_missing_rate)} "
        f"(change {_format(feature.missing_rate_change)})",
        f"- Status: **{feature.status}**",
    ])
    if feature.alerts:
        lines.append("- Alerts: " + ", ".join(f"`{alert}`" for alert in feature.alerts))
    if feature.top_category_shifts:
        lines.extend(["", "Largest category share changes:", "", "| Category | Reference | Current | Change |", "| --- | ---: | ---: | ---: |"])
        for shift in feature.top_category_shifts:
            escaped = shift.category.replace("|", "\\|")
            lines.append(f"| {escaped} | {_format(shift.reference_share)} | {_format(shift.current_share)} | {_format(shift.change)} |")
    lines.append("")
    return lines


def write_json(report: DriftReport, path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_markdown(report: DriftReport, path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown(report), encoding="utf-8")
