"""FileSentry – Smart File Monitor (Streamlit app)."""

from __future__ import annotations

import time
from datetime import datetime, timezone

import streamlit as st

from botocore.exceptions import ClientError, NoCredentialsError

from aws.s3_upload import (
    build_upload_key,
    get_report,
    get_report_key_for_upload,
    get_s3_client,
    list_reports,
    upload_file_to_s3,
)
from config import settings
from ui.components import (
    format_size_compact,
    relative_time,
    render_history_table,
    render_report_card,
    render_sidebar,
    render_stat_cards,
    status_label,
)
from ui.exports import (
    build_issues_csv,
    build_report_html,
    build_report_json,
    report_download_basename,
)
from ui.styles import get_app_css


SUPPORTED_EXTENSIONS = settings.supported_extensions


# No demo/sample data: all UI values come from config or real S3 reports.


def _compute_stats(reports: list[dict]) -> dict[str, int]:
    total = len(reports)
    valid = sum(1 for r in reports if status_label(r.get("status")) == "Valid")
    rejected = sum(1 for r in reports if status_label(r.get("status")) == "Rejected")
    return {
        "files_processed": total,
        "valid": valid,
        "rejected": rejected,
        "alerts": rejected,
    }


def _s3_error_message(exc: Exception, bucket: str, region: str) -> str:
    if isinstance(exc, NoCredentialsError):
        return "AWS credentials not found. Add AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in Streamlit secrets (or configure AWS locally)."
    if isinstance(exc, ClientError):
        err = exc.response.get("Error", {})
        code = err.get("Code", "ClientError")
        msg = err.get("Message", str(exc))
        hint = ""
        if code in {"AccessDenied", "AccessDeniedException"}:
            hint = " Check the IAM policy allows s3:ListBucket/GetObject on this bucket/prefix."
        elif code in {"NoSuchBucket"}:
            hint = " Check S3_BUCKET (name only) and AWS_REGION."
        elif code in {"InvalidAccessKeyId", "SignatureDoesNotMatch"}:
            hint = " Check AWS_ACCESS_KEY_ID/AWS_SECRET_ACCESS_KEY."
        elif code in {"PermanentRedirect", "AuthorizationHeaderMalformed", "301"}:
            hint = " Bucket region may not match AWS_REGION."
        return f"Could not load reports from S3 ({code}): {msg} [bucket={bucket}, region={region}].{hint}"
    return f"Could not load reports from S3. ({exc.__class__.__name__}: {exc})"


def _load_reports_safe(client, bucket: str, reports_prefix: str) -> tuple[list[dict], str | None]:
    try:
        return list_reports(client, bucket=bucket, reports_prefix=reports_prefix), None
    except Exception as exc:
        return [], _s3_error_message(exc, bucket, settings.aws_region)


def main() -> None:
    st.set_page_config(page_title="FileSentry", page_icon="🛡️", layout="wide")
    st.markdown(get_app_css(), unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(render_sidebar(active="Upload"), unsafe_allow_html=True)

    st.markdown('<div class="fs-main">', unsafe_allow_html=True)
    header_title, header_actions = st.columns([1.5, 1])
    with header_title:
        st.markdown(
            '<div class="fs-page-header"><h1 class="fs-page-title">File Monitoring</h1>'
            '<p class="fs-page-subtitle">Upload and validate your files</p></div>',
            unsafe_allow_html=True,
        )
    with header_actions:
        updated_col, refresh_col = st.columns([1.5, 0.6])
        with updated_col:
            last_updated_slot = st.empty()
            previous_fetch = st.session_state.get("last_s3_fetch")
            last_updated_slot.markdown(
                f'<div class="fs-last-updated">Last updated '
                f'{previous_fetch.strftime("%H:%M:%S")} UTC</div>'
                if previous_fetch
                else '<div class="fs-last-updated">Last updated - UTC</div>',
                unsafe_allow_html=True,
            )
        with refresh_col:
            refresh_clicked = st.button(
                "↻ Refresh",
                type="secondary",
                key="refresh_reports",
            )

    # Upload section
    st.markdown('<section id="upload" class="fs-section-anchor" aria-label="File Upload">', unsafe_allow_html=True)
    st.markdown('<div class="fs-upload-wrap">', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload file",
        type=SUPPORTED_EXTENSIONS,
        accept_multiple_files=False,
        label_visibility="collapsed",
        key="file_uploader",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    upload_button_col, _ = st.columns([1, 3])
    with upload_button_col:
        upload_clicked = st.button(
            "Upload and validate",
            type="primary",
            disabled=uploaded is None,
        )
    st.markdown("</section>", unsafe_allow_html=True)

    # Session state
    if "last_upload_key" not in st.session_state:
        st.session_state["last_upload_key"] = None
    if "last_report" not in st.session_state:
        st.session_state["last_report"] = None
    if "last_pending_filename" not in st.session_state:
        st.session_state["last_pending_filename"] = None
    if "processing_notice" not in st.session_state:
        st.session_state["processing_notice"] = None

    reports: list[dict] = []
    load_error: str | None = None
    client = None

    if not settings.s3_bucket:
        st.error("S3_BUCKET is not configured. Set it in .env (local) or in Streamlit secrets (deployed). See .env.example.")
        st.markdown(render_stat_cards(_compute_stats([])), unsafe_allow_html=True)
        st.markdown(render_report_card(None, processing=False), unsafe_allow_html=True)
        st.markdown(render_history_table([]), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        return

    @st.cache_resource(show_spinner=False)
    def _client(region: str):
        return get_s3_client(region)

    try:
        client = _client(settings.aws_region)
    except Exception as exc:
        st.error(f"Could not initialize AWS S3 client. Check local AWS credentials/config. ({exc.__class__.__name__})")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    if upload_clicked and uploaded is not None:
        content = uploaded.getvalue()
        upload_key = build_upload_key(uploaded.name, settings.uploads_prefix)
        report_key = get_report_key_for_upload(upload_key, settings.reports_prefix)
        st.session_state["last_upload_key"] = upload_key
        st.session_state["last_pending_filename"] = uploaded.name
        st.session_state["last_report"] = None
        st.session_state["processing_notice"] = None

        try:
            upload_file_to_s3(
                client=client,
                bucket=settings.s3_bucket,
                key=upload_key,
                content=content,
                content_type=uploaded.type,
            )
        except Exception as exc:
            st.session_state["processing_notice"] = None
            st.error(f"Upload to S3 failed. Check bucket permissions and network access. ({exc.__class__.__name__})")
            st.markdown("</div>", unsafe_allow_html=True)
            return

        with st.spinner("Validating file..."):
            report = None
            deadline = time.time() + settings.poll_timeout_seconds
            while time.time() < deadline:
                try:
                    report = get_report(client, settings.s3_bucket, report_key)
                except Exception as exc:
                    st.error(f"Could not read validation report from S3. ({exc.__class__.__name__})")
                    st.markdown("</div>", unsafe_allow_html=True)
                    return
                if report is not None:
                    break
                time.sleep(settings.poll_interval_seconds)

        if report is None:
            st.session_state["processing_notice"] = "Still processing - press Refresh."
        else:
            report["_display_filename"] = uploaded.name
            st.session_state["last_report"] = report
            st.session_state["processing_notice"] = None

    # Load reports (real) after upload/poll so stats reflect latest result.
    with st.spinner("Loading reports from S3..."):
        reports, load_error = _load_reports_safe(client, settings.s3_bucket, settings.reports_prefix)
    if load_error is None:
        st.session_state["last_s3_fetch"] = datetime.now(timezone.utc)
        last_updated_slot.markdown(
            f'<div class="fs-last-updated">Last updated '
            f'{st.session_state["last_s3_fetch"].strftime("%H:%M:%S")} UTC</div>',
            unsafe_allow_html=True,
        )
    if load_error:
        st.error(load_error)

    stats = _compute_stats(reports)
    st.markdown(render_stat_cards(stats), unsafe_allow_html=True)

    latest = st.session_state.get("last_report")
    if latest is None and reports:
        latest = reports[0]
    if st.session_state.get("processing_notice") and (latest is None or st.session_state.get("last_pending_filename") == (latest or {}).get("filename")):
        if latest is None:
            st.warning(st.session_state["processing_notice"])
            st.markdown(
                render_report_card(None, processing=True, pending_filename=st.session_state.get("last_pending_filename")),
                unsafe_allow_html=True,
            )
        else:
            st.markdown(render_report_card(latest, processing=False), unsafe_allow_html=True)
    else:
        st.markdown(render_report_card(latest, processing=False), unsafe_allow_html=True)

    latest_status = status_label(latest.get("status")) if latest is not None else "Processing"
    if (
        latest is not None
        and latest_status in {"Valid", "Rejected"}
        and not st.session_state.get("processing_notice")
    ):
        basename = report_download_basename(latest)
        with st.popover("Download"):
            if latest_status != "Valid":
                st.download_button(
                    "Issues to fix (CSV)",
                    data=build_issues_csv(latest),
                    file_name=f"{basename}_issues.csv",
                    mime="text/csv",
                    key="download_issues_csv",
                )
            st.download_button(
                "Printable report (HTML)",
                data=build_report_html(latest),
                file_name=f"{basename}_report.html",
                mime="text/html",
                key="download_report_html",
            )
            st.download_button(
                "Raw data (JSON)",
                data=build_report_json(latest),
                file_name=f"{basename}_report.json",
                mime="application/json",
                key="download_report_json",
            )

    if refresh_clicked:
        st.rerun()

    st.markdown(render_history_table(reports), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
