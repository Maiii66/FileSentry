"""S3 helper functions for FileSentry (used by the Streamlit app)."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any

import boto3
from botocore.exceptions import ClientError

_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]")


def get_s3_client(region_name: str):
    return boto3.client("s3", region_name=region_name)


def sanitize_filename(filename: str) -> str:
    base_name = (filename or "unnamed").replace("\\", "/").split("/")[-1]
    sanitized = _SAFE_FILENAME_RE.sub("_", base_name)
    sanitized = sanitized.strip("._") or "unnamed"
    return sanitized


def build_upload_key(filename: str, uploads_prefix: str = "uploads/") -> str:
    safe_name = sanitize_filename(filename)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    prefix = uploads_prefix if uploads_prefix.endswith("/") else f"{uploads_prefix}/"
    return f"{prefix}{timestamp}_{safe_name}"


def upload_file_to_s3(
    client,
    bucket: str,
    key: str,
    content: bytes,
    content_type: str | None = None,
) -> None:
    extra: dict[str, Any] = {}
    if content_type:
        extra["ContentType"] = content_type
    client.put_object(Bucket=bucket, Key=key, Body=content, **extra)


def get_report_key_for_upload(upload_key: str, reports_prefix: str = "reports/") -> str:
    prefix = reports_prefix if reports_prefix.endswith("/") else f"{reports_prefix}/"
    base_name = upload_key.rsplit("/", 1)[-1]
    return f"{prefix}{base_name}.json"


def get_report(client, bucket: str, report_key: str) -> dict | None:
    try:
        response = client.get_object(Bucket=bucket, Key=report_key)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in {"NoSuchKey", "404", "NotFound"}:
            return None
        raise
    body = response["Body"].read()
    return json.loads(body.decode("utf-8"))


def list_reports(client, bucket: str, reports_prefix: str = "reports/") -> list[dict]:
    prefix = reports_prefix if reports_prefix.endswith("/") else f"{reports_prefix}/"
    reports: list[dict] = []
    paginator = client.get_paginator("list_objects_v2")

    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for obj in page.get("Contents", []):
            key = obj.get("Key", "")
            if not key.endswith(".json"):
                continue
            try:
                report = get_report(client, bucket, key)
            except Exception:
                # Skip malformed/unreadable report objects but keep listing others.
                continue
            if report:
                report["_report_key"] = key
                report["_last_modified"] = obj.get("LastModified")
                reports.append(report)

    reports.sort(key=lambda r: r.get("processed_at", ""), reverse=True)
    return reports
