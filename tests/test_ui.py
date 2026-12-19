"""Render smoke tests for FileSentry UI components."""

import json
from datetime import datetime, timezone

from ui.components import (
    display_filename,
    render_history_table,
    render_report_card,
    render_sidebar,
    render_stat_cards,
)
from ui.exports import build_report_json


def _assert_no_codeblock_indentation(html: str) -> None:
    lines = html.split("\n")
    assert lines, "render output should not be empty"
    assert all(line != "" for line in lines), "render output should not contain blank lines"
    assert all(not line.startswith("    ") for line in lines), "render output should not contain 4-space-indented lines"


def _rejected_report() -> dict:
    return {
        "filename": "orders_2026.csv",
        "status": "Rejected",
        "checks": {
            "file_type": "Passed",
            "file_size": "Passed",
            "file_content": "Passed",
            "required_columns": "Failed",
        },
        "issues": ["Missing required columns: order_id, customer_id."],
        "size_bytes": 145408,
        "processed_at": "2026-04-04T12:00:00Z",
    }


def _valid_report() -> dict:
    return {
        "filename": "clean_orders.json",
        "status": "Valid",
        "checks": {
            "file_type": "Passed",
            "file_size": "Passed",
            "file_content": "Passed",
            "required_columns": "Passed",
        },
        "issues": [],
        "size_bytes": 2048,
        "processed_at": "2026-04-04T12:05:00Z",
    }


def _processing_report() -> dict:
    return {
        "filename": "incoming.csv",
        "status": "Processing",
        "checks": {
            "file_type": "Passed",
            "file_size": "Passed",
            "file_content": "Pending",
            "required_columns": "Pending",
        },
        "issues": [],
        "size_bytes": 512,
        "processed_at": "2026-04-04T12:10:00Z",
    }


def test_render_sidebar_returns_html():
    html = render_sidebar()
    assert isinstance(html, str)
    assert html.strip()
    assert "FileSentry" in html
    assert "Required CSV columns" in html
    _assert_no_codeblock_indentation(html)


def test_render_stat_cards_returns_html():
    html = render_stat_cards(
        {"files_processed": 10, "valid": 7, "rejected": 3, "alerts": 3}
    )
    assert isinstance(html, str)
    assert html.strip()
    assert "Files processed" in html
    assert "10" in html
    _assert_no_codeblock_indentation(html)


def test_render_report_card_rejected_returns_html_and_escapes_filename():
    report = _rejected_report()
    report["filename"] = "<script>x</script>.csv"
    report["issues"] = ["Missing required columns: <script>x</script>, order_id."]
    html = render_report_card(report)
    assert isinstance(html, str)
    assert html.strip()
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "<script>x</script>" not in html
    assert "Rejected" in html
    _assert_no_codeblock_indentation(html)


def test_render_report_card_valid_returns_html():
    html = render_report_card(_valid_report())
    assert isinstance(html, str)
    assert html.strip()
    assert "Valid" in html
    assert "No issues detected" in html
    _assert_no_codeblock_indentation(html)


def test_render_report_card_supports_old_schema():
    html = render_report_card(_valid_report())

    assert "Data quality: -" in html
    assert "<p class=\"fs-stat-value\">-</p>" in html
    _assert_no_codeblock_indentation(html)


def test_render_report_card_new_valid_schema_escapes_column_names():
    report = _valid_report()
    report["checks"]["data_quality"] = "Passed"
    report["summary"] = {
        "rows": 2,
        "columns": 9,
        "column_names": ["<script>"] + [f"column_{i}" for i in range(8)],
        "extension": "json",
        "size_bytes": 2048,
        "processing_ms": 1250,
    }

    html = render_report_card(report)

    assert "Data quality: No problems found" in html
    assert "File summary" in html
    assert "&lt;script&gt;" in html
    assert "<script>" not in html
    assert "1.2 s" in html
    assert html.count('class="fs-chip"') == 8
    _assert_no_codeblock_indentation(html)


def test_render_report_card_new_rejected_schema():
    report = _rejected_report()
    report["checks"]["data_quality"] = "Failed"
    report["summary"] = {
        "rows": 3,
        "columns": 4,
        "column_names": ["order_id", "customer_id", "product_id", "order_date"],
        "extension": "csv",
        "size_bytes": 64,
        "processing_ms": 42,
    }

    html = render_report_card(report)

    assert "Data quality: Problems found" in html
    assert "Rows" in html
    assert "Columns" in html
    assert "42 ms" in html
    _assert_no_codeblock_indentation(html)


def test_render_report_card_processing_returns_html():
    html = render_report_card(_processing_report(), processing=True)
    assert isinstance(html, str)
    assert html.strip()
    assert "Processing" in html
    assert "incoming.csv" in html
    _assert_no_codeblock_indentation(html)


def test_render_history_table_returns_html_and_escapes_filename():
    reports = [
        _rejected_report() | {"filename": "<script>x</script>.csv"},
        _valid_report(),
        _processing_report(),
    ]
    html = render_history_table(reports)
    assert isinstance(html, str)
    assert html.strip()
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "<script>x</script>" not in html
    assert "Recent processing" in html
    _assert_no_codeblock_indentation(html)


def test_display_filename_strips_upload_timestamp_prefix():
    assert display_filename("20260404-153000_orders.csv") == "orders.csv"
    assert display_filename("20260101-000000_my file.json") == "my file.json"


def test_display_filename_keeps_nonmatching_names():
    assert display_filename("orders.csv") == "orders.csv"
    assert display_filename("2026040-153000_orders.csv") == "2026040-153000_orders.csv"
    assert display_filename("20260404-15300_orders.csv") == "20260404-15300_orders.csv"
    assert display_filename("") == ""


def test_report_json_download_handles_datetime_and_removes_internal_keys():
    report = {
        "filename": "orders.csv",
        "status": "Valid",
        "processed_at": datetime(2026, 12, 18, tzinfo=timezone.utc),
        "_report_key": "reports/orders.json",
        "_last_modified": datetime(2026, 12, 18, tzinfo=timezone.utc),
        "_display_filename": "orders.csv",
        "private_metadata": "not stored",
    }

    payload = json.loads(build_report_json(report))

    assert payload["processed_at"] == "2026-12-18 00:00:00+00:00"
    assert "_report_key" not in payload
    assert "_last_modified" not in payload
    assert "_display_filename" not in payload
    assert "private_metadata" not in payload
