"""Render smoke tests for FileSentry UI components."""

from ui.components import (
    render_history_table,
    render_report_card,
    render_sidebar,
    render_stat_cards,
)


def _sample_report(filename: str = "orders.csv", status: str = "Rejected") -> dict:
    return {
        "filename": filename,
        "status": status,
        "checks": {
            "file_type": "Passed",
            "file_size": "Passed",
            "file_content": "Passed",
            "required_columns": "Failed" if status == "Rejected" else "Passed",
        },
        "issues": ["Missing required columns: order_id, customer_id."] if status == "Rejected" else [],
        "size_bytes": 145408,
        "processed_at": "2026-01-10T12:00:00Z",
    }


def test_render_sidebar_returns_html():
    html = render_sidebar()
    assert isinstance(html, str)
    assert html.strip()
    assert "FileSentry" in html
    assert "Required CSV columns" in html


def test_render_stat_cards_returns_html():
    html = render_stat_cards(
        {"files_processed": 10, "valid": 7, "rejected": 3, "alerts": 3}
    )
    assert isinstance(html, str)
    assert html.strip()
    assert "Files processed" in html
    assert "10" in html


def test_render_report_card_rejected_returns_html_and_escapes_filename():
    report = _sample_report(filename="<script>x</script>.csv", status="Rejected")
    report["issues"] = ["Missing required columns: <script>x</script>, order_id."]
    html = render_report_card(report)
    assert isinstance(html, str)
    assert html.strip()
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "<script>x</script>" not in html
    assert "Rejected" in html


def test_render_report_card_valid_returns_html():
    html = render_report_card(_sample_report(filename="clean.json", status="Valid"))
    assert isinstance(html, str)
    assert html.strip()
    assert "Valid" in html
    assert "No issues detected" in html


def test_render_report_card_processing_returns_html():
    html = render_report_card(None, processing=True, pending_filename="incoming.csv")
    assert isinstance(html, str)
    assert html.strip()
    assert "Processing" in html
    assert "incoming.csv" in html


def test_render_history_table_returns_html_and_escapes_filename():
    reports = [
        _sample_report(filename="<script>x</script>.csv", status="Rejected"),
        _sample_report(filename="ok.json", status="Valid"),
    ]
    html = render_history_table(reports)
    assert isinstance(html, str)
    assert html.strip()
    assert "&lt;script&gt;x&lt;/script&gt;" in html
    assert "<script>x</script>" not in html
    assert "Recent processing" in html
