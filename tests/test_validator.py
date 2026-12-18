"""Tests for FileSentry validator."""

import json
import re
from pathlib import Path

from validator.checks import validate_file


DEFAULT_REQUIRED = ["order_id", "customer_id", "product_id", "order_date"]


def test_valid_csv():
    content = (
        "order_id,customer_id,product_id,order_date,amount\n"
        "1001,C001,P100,2026-01-10,49.99\n"
        "1002,C002,P200,2026-01-11,19.50\n"
    ).encode("utf-8")
    result = validate_file("orders.csv", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Valid"
    assert result["issues"] == []
    assert result["checks"]["file_type"] == "Passed"
    assert result["checks"]["file_size"] == "Passed"
    assert result["checks"]["file_content"] == "Passed"
    assert result["checks"]["required_columns"] == "Passed"
    assert result["filename"] == "orders.csv"
    assert result["size_bytes"] == len(content)
    assert result["processed_at"].endswith("Z")


def test_csv_missing_columns():
    content = (
        "product_id,order_date,amount\n"
        "P100,2026-01-10,49.99\n"
    ).encode("utf-8")
    result = validate_file("bad_orders.csv", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["required_columns"] == "Failed"
    assert result["checks"]["file_type"] == "Passed"
    assert result["checks"]["file_size"] == "Passed"
    # content parsed and has data rows, so content is Passed
    assert result["checks"]["file_content"] == "Passed"
    assert any("order_id" in issue for issue in result["issues"])
    assert any("customer_id" in issue for issue in result["issues"])
    assert any("Missing required columns" in issue for issue in result["issues"])


def test_empty_file():
    result = validate_file("empty.csv", b"", 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_content"] == "Failed"
    assert any("empty" in issue.lower() for issue in result["issues"])


def test_unsupported_extension():
    content = b"%PDF-1.4 fake pdf content"
    result = validate_file("report.pdf", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_type"] == "Failed"
    assert any("Unsupported file type" in issue for issue in result["issues"])


def test_invalid_json():
    content = b'{"order_id": 1, "customer_id": '  # malformed JSON
    result = validate_file("data.json", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_type"] == "Passed"
    assert result["checks"]["file_content"] == "Failed"
    assert result["checks"]["required_columns"] == "Skipped"
    assert any("Invalid JSON" in issue for issue in result["issues"])


def test_valid_json():
    content = json.dumps({"order_id": 1, "customer_id": "C001"}).encode("utf-8")
    result = validate_file("data.json", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Valid"
    assert result["checks"]["file_content"] == "Passed"
    assert result["checks"]["required_columns"] == "Skipped"


def test_valid_txt():
    result = validate_file("notes.txt", b"hello world\n", 5, DEFAULT_REQUIRED)

    assert result["status"] == "Valid"
    assert result["checks"]["file_content"] == "Passed"
    assert result["checks"]["required_columns"] == "Skipped"


def test_whitespace_only_file():
    result = validate_file("blank.txt", b"   \n\t  \n", 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert any("whitespace" in issue.lower() for issue in result["issues"])


def test_oversized_file():
    content = b"a" * (6 * 1024 * 1024)  # 6 MB
    result = validate_file("big.txt", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_size"] == "Failed"
    assert any("exceeds limit" in issue for issue in result["issues"])


def test_csv_header_no_data_rows():
    content = b"order_id,customer_id,product_id,order_date\n"
    result = validate_file("headers_only.csv", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_content"] == "Failed"
    assert any("no data rows" in issue.lower() for issue in result["issues"])


def _sample_content(filename: str) -> bytes:
    sample_path = Path(__file__).parent.parent / "sample_data" / filename
    return sample_path.read_bytes()


def test_header_only_csv_is_rejected_by_data_quality():
    result = validate_file(
        "header_only_orders.csv",
        _sample_content("header_only_orders.csv"),
        5,
        DEFAULT_REQUIRED,
    )

    assert result["status"] == "Rejected"
    assert result["checks"]["data_quality"] == "Failed"
    assert "File has a header but no data rows." in result["issues"]


def test_blank_required_values_are_reported_with_at_most_five_rows():
    result = validate_file(
        "blank_values_orders.csv",
        _sample_content("blank_values_orders.csv"),
        5,
        DEFAULT_REQUIRED,
    )
    issue = next(issue for issue in result["issues"] if "Blank values in order_id" in issue)

    assert result["status"] == "Rejected"
    assert "order_id" in issue
    assert ": 6 rows" in issue
    row_examples = re.search(r"\(rows ([^)]+)\)", issue)
    assert row_examples is not None
    assert len(row_examples.group(1).split(", ")) <= 5


def test_duplicate_ids_are_reported_with_at_most_five_rows():
    result = validate_file(
        "duplicate_ids_orders.csv",
        _sample_content("duplicate_ids_orders.csv"),
        5,
        DEFAULT_REQUIRED,
    )
    issue = next(issue for issue in result["issues"] if "Duplicate order_id" in issue)

    assert result["status"] == "Rejected"
    assert "order_id" in issue
    assert "values: 6" in issue
    row_examples = re.search(r"\brows ([0-9, ]+)\)", issue)
    assert row_examples is not None
    assert len(row_examples.group(1).split(", ")) <= 5


def test_invalid_dates_are_reported_with_at_most_five_rows():
    result = validate_file(
        "bad_dates_orders.csv",
        _sample_content("bad_dates_orders.csv"),
        5,
        DEFAULT_REQUIRED,
    )
    issue = next(issue for issue in result["issues"] if "Invalid order_date" in issue)

    assert result["status"] == "Rejected"
    assert "order_date" in issue
    assert "in 6 rows" in issue
    assert len(re.findall(r"\brow \d+:", issue)) <= 5


def test_data_checks_can_be_disabled(monkeypatch):
    monkeypatch.setenv("ENABLE_DATA_CHECKS", "false")
    content = (
        "order_id,customer_id,product_id,order_date\n"
        ",C001,P100,tomorrow\n"
    ).encode("utf-8")

    result = validate_file("orders.csv", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Valid"
    assert result["checks"]["data_quality"] == "Skipped"


def test_data_checks_are_skipped_after_an_earlier_rejection():
    content = (
        "order_id,customer_id,product_id,order_date\n"
        "1001,C001,P100,2026-01-10\n"
        "1001,C002,P200,2026-01-11\n"
    ).encode("utf-8")

    result = validate_file("orders.csv", content, 0, DEFAULT_REQUIRED)

    assert result["status"] == "Rejected"
    assert result["checks"]["file_size"] == "Failed"
    assert result["checks"]["data_quality"] == "Skipped"


def test_json_and_txt_skip_data_quality_and_have_unknown_row_counts():
    for filename, content in (
        ("data.json", b'{"ok": true}'),
        ("notes.txt", b"plain text"),
    ):
        result = validate_file(filename, content, 5, DEFAULT_REQUIRED)

        assert result["checks"]["data_quality"] == "Skipped"
        assert result["summary"]["rows"] is None


def test_valid_csv_summary_is_correct():
    content = (
        "order_id,customer_id,product_id,order_date,amount\n"
        "1001,C001,P100,2026-01-10,49.99\n"
        "1002,C002,P200,2026-01-11,19.50\n"
    ).encode("utf-8")

    result = validate_file("orders.csv", content, 5, DEFAULT_REQUIRED)

    assert result["status"] == "Valid"
    assert result["summary"] == {
        "rows": 2,
        "columns": 5,
        "column_names": ["order_id", "customer_id", "product_id", "order_date", "amount"],
        "extension": "csv",
        "size_bytes": len(content),
    }
