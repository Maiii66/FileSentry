"""Configuration for FileSentry."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _apply_streamlit_secrets_to_env() -> None:
    try:
        import streamlit as st
    except Exception:
        return
    try:
        secrets = st.secrets
    except Exception:
        return
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_DEFAULT_REGION"):
        if os.getenv(name):
            continue
        try:
            value = secrets.get(name)
        except Exception:
            value = None
        if value is not None and str(value).strip() != "":
            os.environ[name] = str(value).strip()


_apply_streamlit_secrets_to_env()


def _get_env(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is not None and value.strip() != "":
        return value.strip()
    try:
        import streamlit as st

        secret = st.secrets.get(name)
    except Exception:
        secret = None
    if secret is not None and str(secret).strip() != "":
        return str(secret).strip()
    return default


def _get_int_env(name: str, default: int) -> int:
    raw = _get_env(name, str(default))
    try:
        return int(raw)
    except ValueError:
        return default


def _get_float_env(name: str, default: float) -> float:
    raw = _get_env(name, str(default))
    try:
        return float(raw)
    except ValueError:
        return default


def _get_csv_env(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        try:
            import streamlit as st

            raw = st.secrets.get(name)
        except Exception:
            raw = None
    if raw is None or str(raw).strip() == "":
        return default[:]
    return [item.strip() for item in str(raw).split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    aws_region: str
    s3_bucket: str
    max_file_size_mb: float
    supported_extensions: list[str]
    required_columns: list[str]
    uploads_prefix: str
    reports_prefix: str
    poll_interval_seconds: int
    poll_timeout_seconds: int


def get_settings() -> Settings:
    bucket = _get_env("S3_BUCKET", "")
    if bucket.lower().startswith("s3://"):
        bucket = bucket[5:].split("/", 1)[0]
    bucket = bucket.split("/", 1)[0].strip()
    return Settings(
        aws_region=_get_env("AWS_REGION", "us-east-1"),
        s3_bucket=bucket,
        max_file_size_mb=_get_float_env("MAX_FILE_SIZE_MB", 5.0),
        supported_extensions=["csv", "json", "txt"],
        required_columns=_get_csv_env(
            "REQUIRED_COLUMNS",
            ["order_id", "customer_id", "product_id", "order_date"],
        ),
        uploads_prefix=_get_env("UPLOADS_PREFIX", "uploads/"),
        reports_prefix=_get_env("REPORTS_PREFIX", "reports/"),
        poll_interval_seconds=_get_int_env("POLL_INTERVAL_SECONDS", 2),
        poll_timeout_seconds=_get_int_env("POLL_TIMEOUT_SECONDS", 30),
    )


settings = get_settings()
