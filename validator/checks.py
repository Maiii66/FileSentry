"""File validation logic for FileSentry.

Pure Python, standard library only.
"""

from __future__ import annotations

import csv
import io
import json
import os
from datetime import datetime, timezone


SUPPORTED_EXTENSIONS = {".csv", ".json", ".txt"}
DEFAULT_REQUIRED_COLUMNS = ["order_id", "customer_id", "product_id", "order_date"]
DEFAULT_DATE_FORMATS = ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y")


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
    summary = {
        "rows": None,
        "columns": None,
        "column_names": [],
        "extension": ext.lstrip("."),
        "size_bytes": size_bytes,
    }
    checks["data_quality"] = "Skipped"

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
            _validate_csv(content, checks, issues, required_columns, summary)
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
        "summary": summary,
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
    summary: dict,
) -> None:
    try:
        text = _decode_utf8(content)
    except ValueError as exc:
        issues.append(str(exc))
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"
        return

    try:
        reader = csv.reader(io.StringIO(text))
        fieldnames = next(reader, None)
        if fieldnames is None:
            issues.append("CSV file has no header row.")
            checks["file_content"] = "Failed"
            checks["required_columns"] = "Failed"
            return

        normalized: list[str] = []
        for i, name in enumerate(fieldnames):
            cleaned = name.strip()
            if i == 0:
                cleaned = cleaned.lstrip("\ufeff")
            normalized.append(cleaned)
        summary["columns"] = len(normalized)
        summary["column_names"] = normalized[:50]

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

        rows: list[tuple[int, list[str]]] = []
        for row in reader:
            if row:
                rows.append((reader.line_num, row))
        summary["rows"] = len(rows)

        if not rows:
            issues.append("File has a header but no data rows.")
            checks["file_content"] = "Failed"
        else:
            checks["file_content"] = "Passed"

        if checks["required_columns"] == "Passed" and checks["file_size"] == "Passed":
            if _data_checks_enabled():
                issue_count_before_quality = len(issues)
                _validate_data_quality(
                    normalized,
                    rows,
                    required_columns,
                    issues,
                )
                checks["data_quality"] = (
                    "Failed"
                    if not rows or len(issues) > issue_count_before_quality
                    else "Passed"
                )
            else:
                checks["data_quality"] = "Skipped"

    except csv.Error as exc:
        issues.append(f"Invalid CSV content: {exc}")
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"
    except Exception as exc:
        issues.append(f"Invalid CSV content: {exc}")
        checks["file_content"] = "Failed"
        checks["required_columns"] = "Failed"


def _data_checks_enabled() -> bool:
    return os.getenv("ENABLE_DATA_CHECKS", "true").strip().lower() not in {
        "false",
        "0",
        "no",
        "off",
    }


def _validate_data_quality(
    column_names: list[str],
    rows: list[tuple[int, list[str]]],
    required_columns: list[str],
    issues: list[str],
) -> None:
    if not rows:
        return

    indexes = {name: index for index, name in enumerate(column_names)}

    def value_for(row: list[str], column: str) -> str:
        index = indexes[column]
        return row[index] if index < len(row) else ""

    for column in required_columns:
        if column not in indexes:
            continue
        blank_rows = [
            row_number
            for row_number, row in rows
            if not value_for(row, column).strip()
        ]
        if blank_rows:
            examples = ", ".join(str(number) for number in blank_rows[:5])
            issues.append(
                f"Blank values in {column}: {len(blank_rows)} rows "
                f"(rows {examples})"
            )

    id_column = os.getenv("ID_COLUMN", "order_id").strip() or "order_id"
    if id_column in required_columns and id_column in indexes:
        id_rows: dict[str, list[int]] = {}
        for row_number, row in rows:
            value = value_for(row, id_column).strip()
            if value:
                id_rows.setdefault(value, []).append(row_number)
        duplicate_groups = [
            (value, row_numbers)
            for value, row_numbers in id_rows.items()
            if len(row_numbers) > 1
        ]
        duplicate_row_count = sum(len(row_numbers) for _, row_numbers in duplicate_groups)
        if duplicate_row_count:
            examples: list[str] = []
            included_rows = 0
            for value, row_numbers in duplicate_groups:
                remaining = 5 - included_rows
                if remaining <= 0:
                    break
                selected_rows = row_numbers[:remaining]
                examples.append(
                    f"{value} in rows {', '.join(str(number) for number in selected_rows)}"
                )
                included_rows += len(selected_rows)
            issues.append(
                f"Duplicate {id_column} values: {duplicate_row_count} "
                f"(e.g. {'; '.join(examples)})"
            )

    date_column = os.getenv("DATE_COLUMN", "order_date").strip() or "order_date"
    if date_column in required_columns and date_column in indexes:
        raw_formats = os.getenv("DATE_FORMATS")
        date_formats = (
            tuple(part.strip() for part in raw_formats.split(",") if part.strip())
            if raw_formats is not None and raw_formats.strip()
            else DEFAULT_DATE_FORMATS
        )
        invalid_dates: list[tuple[int, str]] = []
        for row_number, row in rows:
            value = value_for(row, date_column).strip()
            if not value:
                continue
            if not any(_matches_date_format(value, fmt) for fmt in date_formats):
                invalid_dates.append((row_number, value))
        if invalid_dates:
            examples = "; ".join(
                f"row {row_number}: {value!r}" for row_number, value in invalid_dates[:5]
            )
            issues.append(
                f"Invalid {date_column} in {len(invalid_dates)} rows "
                f"(e.g. {examples})"
            )


def _matches_date_format(value: str, date_format: str) -> bool:
    try:
        datetime.strptime(value, date_format)
    except ValueError:
        return False
    return True
