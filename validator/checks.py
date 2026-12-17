"""File validation logic for FileSentry.

Pure Python, standard library only.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone


SUPPORTED_EXTENSIONS = {".csv", ".json", ".txt"}
DEFAULT_REQUIRED_COLUMNS = ["order_id", "customer_id", "product_id", "order_date"]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _get_extension(filename: str) -> str:
    name = (filename or "").strip().lower()
    dot = name.rfind(".")
    if dot == -1:
        return ""
    return name[dot:]


def validate_file(
    filename: str,
    content: bytes,
    max_size_mb: float,
    required_columns: list[str],
) -> dict:
    """Validate an uploaded file and return a structured report."""
    issues: list[str] = []
    checks = {
        "file_type": "Failed",
        "file_size": "Failed",
        "file_content": "Failed",
        "required_columns": "Skipped",
    }
    size_bytes = len(content) if content is not None else 0
    ext = _get_extension(filename)

    # File type check
    if ext in SUPPORTED_EXTENSIONS:
        checks["file_type"] = "Passed"
    else:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        issues.append(
            f"Unsupported file type '{ext or '(none)'}'. Supported types: {supported}."
        )

    # File size check
    max_bytes = float(max_size_mb) * 1024 * 1024
    if size_bytes > max_bytes:
        issues.append(
            f"File size {size_bytes} bytes exceeds limit of {max_size_mb} MB ({int(max_bytes)} bytes)."
        )
    else:
        checks["file_size"] = "Passed"

    # Empty / whitespace-only check (applies to all supported types)
    if size_bytes == 0:
        issues.append("File is empty.")
    else:
        # If it's empty after stripping whitespace, treat as empty content.
        try:
            text_preview = content.decode("utf-8")
        except UnicodeDecodeError:
            text_preview = None
        if text_preview is not None and text_preview.strip() == "":
            issues.append("File contains only whitespace.")

    # Content validation depends on type
    if checks["file_type"] == "Passed" and "File is empty." not in issues and "File contains only whitespace." not in issues:
        if ext == ".json":
            _validate_json(content, checks, issues)
        elif ext == ".csv":
            _validate_csv(content, checks, issues, required_columns)
        elif ext == ".txt":
            _validate_txt(content, checks, issues)
    else:
        # If type is bad or empty, content/columns remain Failed/Skipped as appropriate.
        # But if it was an unsupported type yet had content, keep content as Failed.
        if checks["file_type"] != "Passed":
            checks["file_content"] = "Failed"
            checks["required_columns"] = "Skipped"

    # If file type passed but content was empty/whitespace, mark content failed.
    if checks["file_type"] == "Passed" and ("File is empty." in issues or "File contains only whitespace." in issues):
        checks["file_content"] = "Failed"
        if ext == ".csv":
            checks["required_columns"] = "Failed"
        else:
            checks["required_columns"] = "Skipped"

    status = "Valid" if not issues else "Rejected"

    # Ensure checks consistency: if any issue exists related to a check, it should not be Passed.
    if checks["file_type"] == "Failed":
        pass
    if checks["file_size"] == "Failed":
        pass
    if checks["file_content"] == "Failed" and status == "Valid":
        status = "Rejected"
    if checks["required_columns"] == "Failed" and status == "Valid":
        status = "Rejected"

    # If everything passed, status Valid.
    if not issues:
        status = "Valid"
        # For non-csv, required_columns should remain Skipped.
        if ext != ".csv":
            checks["required_columns"] = "Skipped"

    return {
        "filename": filename,
        "status": status,
        "checks": checks,
        "issues": issues,
        "size_bytes": size_bytes,
        "processed_at": _utc_now_iso(),
    }


def _decode_utf8(content: bytes) -> str:
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"File is not valid UTF-8 text: {exc}") from exc


def _validate_json(content: bytes, checks: dict, issues: list[str]) -> None:
    try:
        text = _decode_utf8(content)
    except ValueError as exc:
        issues.append(str(exc))
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Skipped"
        return
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        issues.append(f"Invalid JSON content: {exc.msg} (line {exc.lineno}, column {exc.colno}).")
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Skipped"
        return
    checks["file_content"] = "Passed"
    checks["required_columns"] = "Skipped"


def _validate_txt(content: bytes, checks: dict, issues: list[str]) -> None:
    try:
        text = _decode_utf8(content)
    except ValueError as exc:
        issues.append(str(exc))
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Skipped"
        return
    if text.strip() == "":
        # Should have been caught earlier, but guard anyway.
        issues.append("File contains only whitespace.")
        checks["file_content"] = "Failed"
    else:
        checks["file_content"] = "Passed"
    checks["required_columns"] = "Skipped"


def _validate_csv(
    content: bytes,
    checks: dict,
    issues: list[str],
    required_columns: list[str],
) -> None:
    try:
        text = _decode_utf8(content)
    except ValueError as exc:
        issues.append(str(exc))
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"
        return

    try:
        # Use csv module to parse; handle potential dialect issues.
        stream = io.StringIO(text)
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames
        if fieldnames is None:
            issues.append("CSV file has no header row.")
            checks["file_content"] = "Failed"
            checks["required_columns"] = "Failed"
            return

        # Normalize header names (strip whitespace/BOM on first col)
        normalized = []
        for i, name in enumerate(fieldnames):
            if name is None:
                normalized.append("")
                continue
            cleaned = name.strip()
            if i == 0:
                cleaned = cleaned.lstrip("\ufeff")
            normalized.append(cleaned)

        # Detect a header that is effectively empty
        if all(col == "" for col in normalized):
            issues.append("CSV header row is empty or invalid.")
            checks["file_content"] = "Failed"
            checks["required_columns"] = "Failed"
            return

        # Check for required columns
        missing = [col for col in required_columns if col not in normalized]
        if missing:
            issues.append(f"Missing required columns: {', '.join(missing)}.")
            checks["required_columns"] = "Failed"
        else:
            checks["required_columns"] = "Passed"

        # Check for data rows
        row_count = 0
        for row in reader:
            # Consider a row a data row if any value is non-empty/non-whitespace
            if any((v or "").strip() != "" for v in row.values() if v is not None):
                row_count += 1
        if row_count == 0:
            issues.append("CSV file contains a header but no data rows.")
            checks["file_content"] = "Failed"
        else:
            # Content parsed successfully and has data rows.
            checks["file_content"] = "Passed"

    except csv.Error as exc:
        issues.append(f"Invalid CSV content: {exc}")
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"
    except Exception as exc:
        issues.append(f"Invalid CSV content: {exc}")
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"
