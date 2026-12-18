"""AWS Lambda handler for FileSentry.

Triggered by S3 object creation under uploads/. Validates the file, writes a
JSON report under reports/, and publishes an SNS alert when rejected.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.parse
from datetime import datetime, timezone
from typing import Any

import boto3

from validator.checks import validate_file


s3_client = boto3.client("s3")
sns_client = boto3.client("sns")

_TS_PREFIX_RE = re.compile(r"^\d{8}-\d{6}_")


def _display_filename(name: str) -> str:
    raw = "" if name is None else str(name)
    return _TS_PREFIX_RE.sub("", raw, count=1)


def _ascii_subject(text: str, max_len: int = 100) -> str:
    cleaned = []
    for ch in str(text):
        if ch in "\r\n" or ord(ch) > 127:
            cleaned.append("_")
        else:
            cleaned.append(ch)
    result = "".join(cleaned).strip()
    if len(result) > max_len:
        result = result[:max_len].rstrip()
    return result or "FileSentry: Rejected"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _get_required_columns() -> list[str]:
    raw = os.getenv("REQUIRED_COLUMNS", "order_id,customer_id,product_id,order_date")
    return [col.strip() for col in raw.split(",") if col.strip()]


def _get_max_file_size_mb() -> float:
    raw = os.getenv("MAX_FILE_SIZE_MB", "5")
    try:
        return float(raw)
    except ValueError:
        return 5.0


def _report_key_for(upload_key: str, reports_prefix: str) -> str:
    prefix = reports_prefix if reports_prefix.endswith("/") else f"{reports_prefix}/"
    base_name = upload_key.rsplit("/", 1)[-1]
    return f"{prefix}{base_name}.json"


def _build_error_report(filename: str, error: Exception) -> dict[str, Any]:
    return {
        "filename": filename,
        "status": "Rejected",
        "checks": {
            "file_type": "Failed",
            "file_size": "Skipped",
            "file_content": "Failed",
            "required_columns": "Skipped",
            "data_quality": "Skipped",
        },
        "issues": [f"Processing error: {error}"],
        "size_bytes": 0,
        "summary": {
            "rows": None,
            "columns": None,
            "column_names": [],
            "extension": filename.rsplit(".", 1)[-1].lower() if "." in filename else "",
            "size_bytes": 0,
        },
        "processed_at": _utc_now_iso(),
    }


def _publish_sns_alert(topic_arn: str, report: dict[str, Any], bucket: str, key: str) -> None:
    if not topic_arn:
        return
    filename = _display_filename(str(report.get("filename") or key.rsplit("/", 1)[-1]))
    subject = _ascii_subject(f"FileSentry: Rejected - {filename}", max_len=100)
    issues = report.get("issues", []) or []
    if not issues:
        issues = ["Validation failed."]
    issue_lines = "\n".join(f"- {issue}" for issue in issues)
    processed_at = report.get("processed_at") or report.get("timestamp") or _utc_now_iso()
    summary = report.get("summary") or {}
    optional_lines = []
    if summary.get("rows") is not None:
        optional_lines.append(f"Rows checked: {summary['rows']}")
    data_quality = (report.get("checks") or {}).get("data_quality")
    if data_quality is not None:
        optional_lines.append(f"Data quality: {data_quality}")
    optional_text = "\n".join(optional_lines)
    if optional_text:
        optional_text += "\n"
    message = (
        f"File: {filename}\n"
        f"Status: Rejected\n"
        f"{optional_text}"
        f"Problems:\n"
        f"{issue_lines}\n"
        f"Time (UTC): {processed_at}\n"
        f"Location: {bucket}/{key}"
    )
    sns_client.publish(
        TopicArn=topic_arn,
        Subject=subject,
        Message=message,
    )


def _process_record(record: dict[str, Any]) -> dict[str, Any]:
    bucket = record["s3"]["bucket"]["name"]
    raw_key = record["s3"]["object"]["key"]
    key = urllib.parse.unquote_plus(raw_key)

    reports_prefix = os.getenv("REPORTS_PREFIX", "reports/")
    sns_topic_arn = os.getenv("SNS_TOPIC_ARN", "")
    required_columns = _get_required_columns()
    max_file_size_mb = _get_max_file_size_mb()

    filename = key.rsplit("/", 1)[-1]
    report_key = _report_key_for(key, reports_prefix)

    processing_started = time.perf_counter()
    try:
        obj = s3_client.get_object(Bucket=bucket, Key=key)
        content = obj["Body"].read()
        report = validate_file(
            filename=filename,
            content=content,
            max_size_mb=max_file_size_mb,
            required_columns=required_columns,
        )
    except Exception as exc:
        report = _build_error_report(filename=filename, error=exc)

    processing_ms = int((time.perf_counter() - processing_started) * 1000)
    summary = report.setdefault(
        "summary",
        {
            "rows": None,
            "columns": None,
            "column_names": [],
            "extension": filename.rsplit(".", 1)[-1].lower() if "." in filename else "",
            "size_bytes": report.get("size_bytes", 0),
        },
    )
    summary["processing_ms"] = processing_ms

    # Always write the report, even on processing errors.
    s3_client.put_object(
        Bucket=bucket,
        Key=report_key,
        Body=json.dumps(report, indent=2).encode("utf-8"),
        ContentType="application/json",
    )

    if report.get("status") == "Rejected":
        try:
            _publish_sns_alert(sns_topic_arn, report, bucket, key)
        except Exception:
            # Do not fail the whole invocation if alert publishing fails; the report
            # is already written to S3 for visibility.
            pass

    return {"bucket": bucket, "key": key, "report_key": report_key, "status": report.get("status")}


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    errors: list[str] = []

    records = event.get("Records", [])
    if not records:
        return {"ok": False, "error": "No S3 records found in event.", "results": []}

    for record in records:
        try:
            results.append(_process_record(record))
        except Exception as exc:
            # Last-resort guard: never crash the handler without returning info.
            errors.append(str(exc))

    return {"ok": len(errors) == 0, "results": results, "errors": errors}
