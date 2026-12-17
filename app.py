"""FileSentry – Smart File Monitor (Streamlit app)."""

from __future__ import annotations

import time
from datetime import datetime

import streamlit as st

from aws.s3_upload import (
    build_upload_key,
    get_report,
    get_report_key_for_upload,
    get_s3_client,
    list_reports,
    upload_file_to_s3,
)
from config import settings


SUPPORTED_EXTENSIONS = ["csv", "json", "txt"]


def _inject_css() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; padding-bottom: 2rem; max-width: 1200px; }
        .fs-badge {
            display: inline-block;
            padding: 0.35rem 0.9rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.95rem;
            letter-spacing: 0.02em;
        }
        .fs-valid { background: #D1FAE5; color: #065F46; border: 1px solid #6EE7B7; }
        .fs-rejected { background: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
        .fs-processing { background: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
        .fs-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1.1rem;
        }
        .fs-muted { color: #64748B; font-size: 0.9rem; }
        .fs-section-title { margin-bottom: 0.25rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _status_badge(status: str) -> str:
    status_norm = (status or "").strip().lower()
    if status_norm == "valid":
        label, cls = "VALID", "fs-valid"
    elif status_norm == "rejected":
        label, cls = "REJECTED", "fs-rejected"
    else:
        label, cls = "PROCESSING", "fs-processing"
    return f'<span class="fs-badge {cls}">{label}</span>'


def _fmt_time(value: object) -> str:
    if value is None:
        return "-"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S UTC")
    if isinstance(value, str):
        # Try to display ISO nicely
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
        except ValueError:
            return value
    return str(value)


def _fmt_size(num_bytes: object) -> str:
    try:
        n = float(num_bytes)
    except (TypeError, ValueError):
        return "-"
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(n)} {unit}"
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def _check_icon(value: str) -> str:
    v = (value or "").lower()
    if v == "passed":
        return "✅ Passed"
    if v == "failed":
        return "❌ Failed"
    return "⚪ Skipped"


def _load_reports(client, bucket: str, reports_prefix: str) -> list[dict]:
    return list_reports(client, bucket=bucket, reports_prefix=reports_prefix)


def _render_metrics(reports: list[dict]) -> None:
    total = len(reports)
    valid = sum(1 for r in reports if r.get("status") == "Valid")
    rejected = sum(1 for r in reports if r.get("status") == "Rejected")
    alerts = rejected
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Files processed", total)
    c2.metric("Valid", valid)
    c3.metric("Rejected", rejected)
    c4.metric("Alerts generated", alerts)


def _render_report(report: dict) -> None:
    status = report.get("status", "Processing")
    st.markdown(_status_badge(status), unsafe_allow_html=True)
    st.write("")

    meta_cols = st.columns(3)
    meta_cols[0].markdown(f"**File:** `{report.get('filename', '-')}`")
    meta_cols[1].markdown(f"**Size:** {_fmt_size(report.get('size_bytes'))}")
    meta_cols[2].markdown(f"**Processed:** {_fmt_time(report.get('processed_at'))}")

    st.markdown("#### Validation checks")
    checks = report.get("checks", {})
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown("**File type**")
    c1.write(_check_icon(checks.get("file_type", "Skipped")))
    c2.markdown("**File size**")
    c2.write(_check_icon(checks.get("file_size", "Skipped")))
    c3.markdown("**File content**")
    c3.write(_check_icon(checks.get("file_content", "Skipped")))
    c4.markdown("**Required columns**")
    c4.write(_check_icon(checks.get("required_columns", "Skipped")))

    st.markdown("#### Issues")
    issues = report.get("issues", [])
    if issues:
        for issue in issues:
            st.error(issue)
    else:
        st.success("No issues found.")


def _render_recent_uploads(reports: list[dict]) -> None:
    if not reports:
        st.info("No reports found yet. Upload a file to get started.")
        return
    rows = []
    for r in reports:
        rows.append(
            {
                "File": r.get("filename", "-"),
                "Status": r.get("status", "-"),
                "Processed (UTC)": _fmt_time(r.get("processed_at")),
                "Size": _fmt_size(r.get("size_bytes")),
                "Issues": len(r.get("issues", [])),
            }
        )
    st.dataframe(rows, use_container_width=True, hide_index=True)


def main() -> None:
    st.set_page_config(page_title="FileSentry", page_icon="🛡️", layout="wide")
    _inject_css()

    st.title("FileSentry")
    st.caption("Smart file monitor for S3 uploads with serverless validation and alerts.")

    # Sidebar
    with st.sidebar:
        st.header("FileSentry")
        st.markdown("**Smart File Monitor**")
        st.divider()
        st.markdown("**Supported formats**")
        st.markdown("- CSV (`.csv`)\n- JSON (`.json`)\n- Text (`.txt`)")
        st.markdown("**Validation rules**")
        st.markdown(
            f"- Max size: **{settings.max_file_size_mb:g} MB**\n"
            f"- Required CSV columns: `{', '.join(settings.required_columns)}`\n"
            "- File must not be empty or whitespace-only\n"
            "- Content must parse (UTF-8, CSV/JSON structure)"
        )
        st.divider()
        st.markdown("**AWS configuration**")
        st.markdown(f"- Region: `{settings.aws_region}`")
        st.markdown(f"- Bucket: `{settings.s3_bucket or '(not set)'}`")
        st.markdown(f"- Uploads prefix: `{settings.uploads_prefix}`")
        st.markdown(f"- Reports prefix: `{settings.reports_prefix}`")
        st.caption("Uses local AWS CLI credentials / default boto3 credential chain.")

    if not settings.s3_bucket:
        st.error("S3_BUCKET is not configured. Set it in your .env file (see .env.example).")
        st.stop()

    # Create client once per run (boto3 clients are lightweight; cached by Streamlit resource)
    @st.cache_resource(show_spinner=False)
    def _client(region: str):
        return get_s3_client(region)

    client = _client(settings.aws_region)

    # Session state for the last upload
    if "last_upload_key" not in st.session_state:
        st.session_state["last_upload_key"] = None
    if "last_report" not in st.session_state:
        st.session_state["last_report"] = None

    st.markdown("### Upload a file")
    uploaded = st.file_uploader(
        "Choose a CSV, JSON, or TXT file",
        type=SUPPORTED_EXTENSIONS,
        accept_multiple_files=False,
    )

    col_upload, col_refresh = st.columns([1, 1])
    with col_upload:
        upload_clicked = st.button("Upload and validate", type="primary", disabled=uploaded is None)
    with col_refresh:
        refresh_clicked = st.button("Refresh reports")

    if upload_clicked and uploaded is not None:
        content = uploaded.getvalue()
        upload_key = build_upload_key(uploaded.name, settings.uploads_prefix)
        report_key = get_report_key_for_upload(upload_key, settings.reports_prefix)

        with st.spinner("Uploading file to S3..."):
            upload_file_to_s3(
                client=client,
                bucket=settings.s3_bucket,
                key=upload_key,
                content=content,
                content_type=uploaded.type,
            )

        st.session_state["last_upload_key"] = upload_key
        st.session_state["last_report"] = None

        status_placeholder = st.empty()
        status_placeholder.markdown(_status_badge("Processing") + "  Upload received. Waiting for validation report...", unsafe_allow_html=True)

        report = None
        deadline = time.time() + settings.poll_timeout_seconds
        while time.time() < deadline:
            report = get_report(client, settings.s3_bucket, report_key)
            if report is not None:
                break
            time.sleep(settings.poll_interval_seconds)

        if report is None:
            status_placeholder.markdown(
                _status_badge("Processing")
                + "  Still processing. The report was not ready yet. Click **Refresh reports** in a moment.",
                unsafe_allow_html=True,
            )
        else:
            status_placeholder.empty()
            st.session_state["last_report"] = report
            st.markdown("### Latest result")
            _render_report(report)

    # Show last report if available (and not just rendered above)
    elif st.session_state.get("last_report") is not None:
        st.markdown("### Latest result")
        _render_report(st.session_state["last_report"])

    # Metrics and recent uploads (real data from S3)
    st.markdown("### Overview")
    try:
        with st.spinner("Loading reports from S3..."):
            reports = _load_reports(client, settings.s3_bucket, settings.reports_prefix)
    except Exception as exc:
        st.error(f"Could not load reports from S3: {exc}")
        st.stop()

    _render_metrics(reports)

    header_left, header_right = st.columns([3, 1])
    with header_left:
        st.markdown("### Recent uploads")
    with header_right:
        if refresh_clicked:
            st.rerun()

    _render_recent_uploads(reports)


if __name__ == "__main__":
    main()
