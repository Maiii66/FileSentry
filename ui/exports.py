"""Pure report export helpers for FileSentry."""

from __future__ import annotations

import json
import csv
import html
import io
import os
import re
from datetime import datetime, timezone
from typing import Any, Mapping


_REPORT_SCHEMA_KEYS = {
    "filename",
    "status",
    "checks",
    "issues",
    "issue_details",
    "size_bytes",
    "processed_at",
    "timestamp",
    "summary",
}
_UPLOAD_TIMESTAMP_PREFIX = re.compile(r"^\d{8}-\d{6}_")
_CHECK_ROWS = (
    ("File type", "file_type"),
    ("File size", "file_size"),
    ("File content", "file_content"),
    ("Required columns", "required_columns"),
    ("Data quality", "data_quality"),
)


def clean_report(report: Mapping[str, Any]) -> dict[str, Any]:
    """Return a copy containing only fields in the stored report schema."""
    return {
        key: value
        for key, value in report.items()
        if key in _REPORT_SCHEMA_KEYS
    }


def build_report_json(report: Mapping[str, Any]) -> str:
    """Serialize a stored report while tolerating datetime values."""
    return json.dumps(
        clean_report(report),
        indent=2,
        ensure_ascii=False,
        default=str,
    )


def report_download_basename(report: Mapping[str, Any]) -> str:
    filename = str(report.get("filename") or "report")
    filename = _UPLOAD_TIMESTAMP_PREFIX.sub("", filename, count=1)
    return os.path.splitext(filename)[0] or "report"


def build_issues_csv(report: Mapping[str, Any]) -> bytes:
    """Build a spreadsheet-safe CSV containing structured or legacy issues."""
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    _write_csv_row(
        writer,
        ["Check", "Problem", "Column", "Rows affected", "Row numbers", "Example values"],
    )
    details = report.get("issue_details")
    if not isinstance(details, list):
        details = []
    usable_details = [detail for detail in details if isinstance(detail, Mapping)]
    if usable_details:
        for detail in usable_details:
            rows = detail.get("rows")
            examples = detail.get("examples")
            _write_csv_row(
                writer,
                [
                    detail.get("check", ""),
                    detail.get("message", ""),
                    detail.get("column", ""),
                    detail.get("count", ""),
                    ";".join(str(row) for row in rows[:100])
                    if isinstance(rows, list)
                    else "",
                    "; ".join(str(example) for example in examples[:5])
                    if isinstance(examples, list)
                    else "",
                ]
            )
    else:
        for issue in report.get("issues", []) or []:
            _write_csv_row(writer, ["", issue, "", "", "", ""])
    return output.getvalue().encode("utf-8-sig")


def build_report_html(report: Mapping[str, Any]) -> str:
    """Render a self-contained, printable HTML validation report."""
    filename = _UPLOAD_TIMESTAMP_PREFIX.sub(
        "", str(report.get("filename") or "-"), count=1
    )
    status = str(report.get("status") or "Processing")
    status_class = status.lower()
    if status_class not in {"valid", "rejected"}:
        status_class = "processing"
    checks = report.get("checks")
    if not isinstance(checks, Mapping):
        checks = {}
    check_rows = "".join(
        "<tr><th>" + _escape(label) + "</th><td>" + _escape(checks.get(key, "-")) + "</td></tr>"
        for label, key in _CHECK_ROWS
    )

    details = report.get("issue_details")
    issues: list[str] = []
    if isinstance(details, list):
        issues = [
            str(detail.get("message", ""))
            for detail in details
            if isinstance(detail, Mapping) and detail.get("message") is not None
        ]
    if not issues:
        issues = [str(issue) for issue in (report.get("issues", []) or [])]
    issue_items = "".join(f"<li>{_escape(issue)}</li>" for issue in issues)
    if not issue_items:
        issue_items = "<li>No issues reported.</li>"

    summary = report.get("summary")
    if not isinstance(summary, Mapping):
        summary = {}
    summary_values = (
        ("Rows", _display_value(summary.get("rows"))),
        ("Columns", _display_value(summary.get("columns"))),
        (
            "Size",
            _format_size(summary.get("size_bytes", report.get("size_bytes"))),
        ),
        ("Processing time", _format_processing_time(summary.get("processing_ms"))),
    )
    summary_html = "".join(
        f"<div class=\"summary-item\"><dt>{_escape(label)}</dt>"
        f"<dd>{_escape(value)}</dd></div>"
        for label, value in summary_values
    )
    column_names = summary.get("column_names")
    if not isinstance(column_names, (list, tuple)):
        column_names = []
    columns_html = "".join(
        f"<code>{_escape(column)}</code>" for column in column_names[:50]
    )
    if not columns_html:
        columns_html = "<span>-</span>"
    processed_at = _format_processed_at(
        report.get("processed_at", report.get("timestamp"))
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FileSentry report - {_escape(filename)}</title>
<style>
@page {{ size: A4; margin: 18mm; }}
body {{ font-family: Arial, sans-serif; color: #202733; margin: 0; line-height: 1.5; }}
main {{ max-width: 900px; margin: 32px auto; padding: 28px; }}
header {{ border-bottom: 2px solid #d9e0e8; padding-bottom: 18px; }}
h1, h2 {{ margin: 0 0 12px; }}
h1 {{ font-size: 25px; }}
h2 {{ font-size: 17px; margin-top: 24px; }}
.brand {{ font-weight: 700; color: #2f80ed; }}
.meta {{ color: #596575; }}
.badge {{ display: inline-block; border-radius: 12px; padding: 3px 10px; font-weight: 700; }}
.valid {{ color: #146c43; background: #d9f2e5; }}
.rejected {{ color: #a51d27; background: #f9dfe1; }}
.processing {{ color: #775c00; background: #fff1bd; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #d9e0e8; }}
th {{ width: 35%; }}
ul {{ padding-left: 22px; }}
li {{ margin: 6px 0; overflow-wrap: anywhere; }}
.summary {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.summary-item {{ border: 1px solid #d9e0e8; border-radius: 6px; padding: 10px; }}
dt {{ color: #596575; font-size: 12px; }}
dd {{ margin: 3px 0 0; font-weight: 700; overflow-wrap: anywhere; }}
.columns {{ display: flex; flex-wrap: wrap; gap: 6px; }}
code {{ border: 1px solid #d9e0e8; border-radius: 4px; padding: 3px 6px; }}
footer {{ margin-top: 30px; border-top: 1px solid #d9e0e8; padding-top: 12px; color: #596575; }}
@media print {{
  body {{ color: #000; }}
  main {{ max-width: none; margin: 0; padding: 0; }}
  .badge, .summary-item {{ print-color-adjust: exact; }}
  h2 {{ break-after: avoid; }}
}}
</style>
</head>
<body>
<main>
<header>
<div class="brand">FileSentry</div>
<h1>{_escape(filename)}</h1>
<p><span class="badge {status_class}">{_escape(status)}</span></p>
<div class="meta">Processed: {_escape(processed_at)}</div>
</header>
<section>
<h2>Checks</h2>
<table><tbody>{check_rows}</tbody></table>
</section>
<section>
<h2>Issues</h2>
<ul>{issue_items}</ul>
</section>
<section>
<h2>File summary</h2>
<dl class="summary">{summary_html}</dl>
</section>
<section>
<h2>Column names</h2>
<div class="columns">{columns_html}</div>
</section>
<footer>Generated by FileSentry</footer>
</main>
</body>
</html>"""


def _escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _display_value(value: Any) -> Any:
    return "-" if value is None else value


def _format_size(value: Any) -> str:
    try:
        size = float(value)
    except (TypeError, ValueError):
        return "-"
    if size < 0:
        return "-"
    if size < 1024:
        return f"{int(size)} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def _format_processing_time(value: Any) -> str:
    try:
        milliseconds = float(value)
    except (TypeError, ValueError):
        return "-"
    if milliseconds < 0:
        return "-"
    return f"{int(milliseconds)} ms" if milliseconds < 1000 else f"{milliseconds / 1000:.1f} s"


def _format_processed_at(value: Any) -> str:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return value
    else:
        return "-"
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _neutralize_formula(value: Any) -> str:
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def _write_csv_row(writer: Any, values: list[Any]) -> None:
    writer.writerow([_neutralize_formula(value) for value in values])
