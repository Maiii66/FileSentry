"""Tests for FileSentry validator."""

import json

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
