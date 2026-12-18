"""HTML render helpers for FileSentry Streamlit UI."""

from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from typing import Any

from config import settings

_UPLOAD_TS_PREFIX_RE = re.compile(r"^\d{8}-\d{6}_")


def display_filename(name: str) -> str:
    raw = "" if name is None else str(name)
    return _UPLOAD_TS_PREFIX_RE.sub("", raw, count=1)


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def html_block(s: str) -> str:
    """Normalize HTML for Streamlit markdown rendering.

    Strips leading whitespace from each line and removes blank lines so Markdown
    does not interpret indented HTML as a code block.
    """
    lines = []
    for line in str(s).replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        stripped = line.lstrip()
        if stripped == "":
            continue
        lines.append(stripped)
    return "\n".join(lines)


def _parse_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        raw = value.strip()
        if not raw:
            return None
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def relative_time(value: Any, now: datetime | None = None) -> str:
    dt = _parse_dt(value)
    if dt is None:
        return "-"
    now_dt = now or datetime.now(timezone.utc)
    seconds = int((now_dt - dt).total_seconds())
    if seconds < 0:
        seconds = 0
    if seconds < 60:
        return "Just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min ago" if minutes == 1 else f"{minutes} mins ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour ago" if hours == 1 else f"{hours} hours ago"
    days = hours // 24
    if days < 30:
        return f"{days} day ago" if days == 1 else f"{days} days ago"
    return dt.strftime("%Y-%m-%d")


def format_size(num_bytes: Any) -> str:
    try:
        n = float(num_bytes)
    except (TypeError, ValueError):
        return "-"
    if n < 0:
        return "-"
    units = ["B", "KB", "MB", "GB"]
    for unit in units:
        if n < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(n)} B"
            return f"{n:.1f} MB" if unit == "MB" and n >= 10 else f"{n:.1f} {unit}" if unit != "MB" else f"{n:.1f} MB"
        n /= 1024
    return f"{n:.1f} GB"


def format_size_compact(num_bytes: Any) -> str:
    try:
        n = float(num_bytes)
    except (TypeError, ValueError):
        return "-"
    if n < 0:
        return "-"
    if n < 1024:
        return f"{int(n)} B"
    n_kb = n / 1024
    if n_kb < 1024:
        return f"{n_kb:.1f} KB" if n_kb < 100 else f"{int(round(n_kb))} KB"
    n_mb = n_kb / 1024
    if n_mb < 10:
        return f"{n_mb:.1f} MB"
    return f"{n_mb:.1f} MB"


def _status_norm(status: Any) -> str:
    return str(status or "").strip().lower()


def status_label(status: Any) -> str:
    s = _status_norm(status)
    if s == "valid":
        return "Valid"
    if s == "rejected":
        return "Rejected"
    return "Processing"


def _pill_html(status: Any, large: bool = True) -> str:
    s = _status_norm(status)
    if s == "valid":
        cls = "fs-pill-valid"
        icon = '<span class="material-symbols-outlined fs-filled" aria-hidden="true">check_circle</span>'
        label = "Valid"
    elif s == "rejected":
        cls = "fs-pill-rejected"
        icon = '<span class="material-symbols-outlined fs-filled" aria-hidden="true">cancel</span>'
        label = "Rejected"
    else:
        cls = "fs-pill-processing"
        icon = '<span class="fs-spinner" aria-hidden="true"></span>'
        label = "Processing"
    if not large:
        return (
            f'<span class="fs-status-pill fs-status-{esc(s if s in {"valid","rejected"} else "processing")}" role="status">'
            f'<span class="fs-dot" aria-hidden="true"></span><span>{esc(label)}</span></span>'
        )
    return f'<span class="fs-pill {cls}" role="status">{icon}<span>{esc(label)}</span></span>'


def _file_type_label(filename: str) -> str:
    name = (filename or "").lower()
    if name.endswith(".csv"):
        return "CSV"
    if name.endswith(".json"):
        return "JSON"
    if name.endswith(".txt"):
        return "TXT"
    return "file"


def _check_row(label: str, value: str, state: str, icon: str) -> str:
    state_cls = {
        "pass": "fs-check-pass",
        "fail": "fs-check-fail",
        "warn": "fs-check-warn",
        "skip": "fs-check-skip",
    }.get(state, "fs-check-skip")
    return f"""
    <li class="fs-check-item {state_cls}">
      <span class="material-symbols-outlined {'fs-filled' if state in {'pass','fail'} else ''}" aria-hidden="true">{esc(icon)}</span>
      <span class="fs-check-text">{esc(label)}: {esc(value)}</span>
    </li>"""


def _check_row_html(label: str, value_html: str, state: str, icon: str, spinning: bool = False) -> str:
    state_cls = {
        "pass": "fs-check-pass",
        "fail": "fs-check-fail",
        "warn": "fs-check-warn",
        "skip": "fs-check-skip",
    }.get(state, "fs-check-skip")
    icon_html = (
        '<span class="fs-spinner" aria-hidden="true"></span>'
        if spinning
        else f'<span class="material-symbols-outlined {"fs-filled" if state in {"pass","fail"} else ""}" aria-hidden="true">{esc(icon)}</span>'
    )
    return f"""
    <li class="fs-check-item {state_cls}">
      {icon_html}
      <span class="fs-check-text">{esc(label)}: {value_html}</span>
    </li>"""


def _issue_html(issue: str, required_columns: list[str]) -> str:
    safe = esc(issue)
    # Wrap known required column names in <code> when mentioned.
    for col in required_columns:
        col_esc = esc(col)
        if col_esc and col_esc in safe:
            safe = safe.replace(col_esc, f"<code>{col_esc}</code>")
    # Also wrap backticked-ish common column tokens (simple fallback for snake_case identifiers).
    safe = re.sub(r"\b([a-z][a-z0-9_]{1,40})\b", lambda m: f"<code>{m.group(1)}</code>" if m.group(1) in {esc(c) for c in required_columns} else m.group(1), safe)
    return f"""
    <div class="fs-issue-row">
      <span class="material-symbols-outlined" aria-hidden="true">error</span>
      <span>{safe}</span>
    </div>"""


def render_sidebar(active: str = "Upload") -> str:
    cols = settings.required_columns
    chips = "".join(f'<code class="fs-chip">{esc(col)}</code>' for col in cols)
    nav_items = [
        ("Upload", "cloud_upload", "#upload"),
        ("Reports", "assignment", "#reports"),
        ("History", "history", "#history"),
    ]
    nav_html = []
    for label, icon, href in nav_items:
        cls = "active" if label.lower() == (active or "").lower() else ""
        aria = ' aria-current="page"' if cls else ""
        nav_html.append(
            f'<a href="{href}" class="{cls}"{aria}>'
            f'<span class="material-symbols-outlined" aria-hidden="true">{icon}</span>'
            f"<span>{esc(label)}</span></a>"
        )

    return html_block(f"""
<div class="fs-sidebar-brand">
  <div class="fs-brand-row">
    <div class="fs-brand-icon">
      <span class="material-symbols-outlined fs-filled" style="color:#2F80ED;font-size:20px;" aria-hidden="true">shield</span>
    </div>
    <span class="fs-brand-name">FileSentry</span>
  </div>
  <div class="fs-brand-tagline">Upload. Validate. Detect. Notify.</div>
</div>
<nav class="fs-nav" aria-label="Primary Navigation">
  {''.join(nav_html)}
</nav>
<div class="fs-rules-box">
  <div class="fs-rules-title">
    <span class="material-symbols-outlined" aria-hidden="true">info</span>
    <span>Validation Rules</span>
  </div>
  <div class="fs-rules-row">
    <span class="fs-rules-label">Formats</span>
    <span class="fs-rules-value">CSV, JSON, TXT</span>
  </div>
  <div class="fs-rules-row">
    <span class="fs-rules-label">Max size</span>
    <span class="fs-rules-value">{esc(format(settings.max_file_size_mb, 'g'))} MB</span>
  </div>
  <div class="fs-rules-divider">
    <span class="fs-rules-label">Required CSV columns</span>
    <div class="fs-chip-wrap">{chips}</div>
  </div>
</div>
""")


def render_stat_cards(stats: dict[str, int]) -> str:
    cards = [
        ("Files processed", stats.get("files_processed", 0), "folder_open", "fs-icon-blue"),
        ("Valid files", stats.get("valid", 0), "check_circle", "fs-icon-green"),
        ("Rejected files", stats.get("rejected", 0), "cancel", "fs-icon-red"),
        ("Alerts generated", stats.get("alerts", 0), "notifications_active", "fs-icon-amber"),
    ]
    parts = ['<section aria-label="Monitoring Summary" class="fs-stats-grid">']
    for label, value, icon, icon_cls in cards:
        parts.append(
            f"""
<article class="fs-stat-card">
  <div class="fs-stat-head">
    <h3 class="fs-stat-label">{esc(label)}</h3>
    <div class="fs-stat-icon {icon_cls}">
      <span class="material-symbols-outlined {'fs-filled' if icon in {'check_circle','cancel','notifications_active'} else ''}" aria-hidden="true">{icon}</span>
    </div>
  </div>
  <p class="fs-stat-value">{int(value)}</p>
</article>"""
        )
    parts.append("</section>")
    return html_block("".join(parts))


def _map_checks(report: dict[str, Any], processing: bool = False) -> list[str]:
    checks = report.get("checks", {}) or {}
    filename = str(report.get("filename", "file"))
    ext_label = _file_type_label(filename)
    rows: list[str] = []

    # File type
    ft = _status_norm(checks.get("file_type"))
    if ft == "passed":
        rows.append(_check_row("File type", f"Valid {ext_label}", "pass", "check_circle"))
    elif ft == "failed":
        rows.append(_check_row("File type", "Unsupported format", "fail", "cancel"))
    else:
        rows.append(_check_row_html("File type", "Checking...", "warn", "schedule", spinning=processing))

    # File size
    fs = _status_norm(checks.get("file_size"))
    if fs == "passed":
        rows.append(_check_row("File size", "Within limit", "pass", "check_circle"))
    elif fs == "failed":
        rows.append(_check_row("File size", "Exceeds limit", "fail", "cancel"))
    else:
        rows.append(_check_row_html("File size", "Checking...", "warn", "schedule", spinning=processing))

    # File content
    fc = _status_norm(checks.get("file_content"))
    if fc == "passed":
        rows.append(_check_row("File content", "Readable", "pass", "check_circle"))
    elif fc == "failed":
        rows.append(_check_row("File content", "Unreadable or empty", "fail", "cancel"))
    else:
        label = "Scanning..." if processing else "Pending"
        rows.append(_check_row_html("File content", label, "warn", "schedule", spinning=processing))

    # Required columns
    rc = _status_norm(checks.get("required_columns"))
    if rc == "passed":
        rows.append(_check_row("Required columns", "All present", "pass", "check_circle"))
    elif rc == "failed":
        rows.append(_check_row("Required columns", "Failed", "fail", "cancel"))
    elif rc == "skipped":
        rows.append(_check_row("Required columns", "Not applicable", "skip", "remove_circle"))
    else:
        label = "Pending" if processing else "Pending"
        rows.append(_check_row_html("Required columns", label, "warn" if processing else "skip", "schedule", spinning=False))

    dq = _status_norm(checks.get("data_quality"))
    if dq == "passed":
        rows.append(_check_row("Data quality", "No problems found", "pass", "check_circle"))
    elif dq == "failed":
        rows.append(_check_row("Data quality", "Problems found", "fail", "cancel"))
    elif dq == "skipped":
        rows.append(_check_row("Data quality", "Not applicable", "skip", "remove_circle"))
    else:
        rows.append(_check_row("Data quality", "-", "skip", "remove_circle"))

    return rows


def _processing_time_label(value: Any) -> str:
    try:
        milliseconds = float(value)
    except (TypeError, ValueError):
        return "-"
    if milliseconds < 0:
        return "-"
    if milliseconds < 1000:
        return f"{int(milliseconds)} ms"
    return f"{milliseconds / 1000:.1f} s"


def _file_summary_html(report: dict[str, Any]) -> str:
    summary = report.get("summary") or {}
    if not isinstance(summary, dict):
        summary = {}
    rows = summary.get("rows")
    columns = summary.get("columns")
    size = format_size_compact(summary.get("size_bytes", report.get("size_bytes")))
    processed = _processing_time_label(summary.get("processing_ms"))
    stats = [
        ("Rows", "-" if rows is None else rows),
        ("Columns", "-" if columns is None else columns),
        ("Size", size),
        ("Processed in", processed),
    ]
    stat_html = "".join(
        f'<article class="fs-stat-card"><h3 class="fs-stat-label">{esc(label)}</h3>'
        f'<p class="fs-stat-value">{esc(value)}</p></article>'
        for label, value in stats
    )
    column_names = summary.get("column_names")
    if not isinstance(column_names, (list, tuple)):
        column_names = []
    chips = "".join(
        f'<code class="fs-chip">{esc(name)}</code>' for name in column_names[:8]
    )
    columns_html = f'<div class="fs-chip-wrap">{chips}</div>' if chips else ""
    return (
        '<section class="fs-card fs-card-pad" aria-label="File summary">'
        '<h3 class="fs-section-title">File summary</h3>'
        f'<div class="fs-stats-grid">{stat_html}</div>'
        f"{columns_html}</section>"
    )


def render_report_card(report: dict[str, Any] | None, processing: bool = False, pending_filename: str | None = None) -> str:
    if report is None and not processing:
        return html_block("""
<section id="reports" class="fs-section-anchor" aria-label="Latest validation report">
  <article class="fs-report-card">
    <div class="fs-empty">
      <div class="fs-empty-title">No files processed yet</div>
      <div>Upload a file to see validation results here.</div>
    </div>
  </article>
</section>""")

    if report is None:
        report = {
            "filename": pending_filename or "Uploading...",
            "status": "Processing",
            "checks": {
                "file_type": "Pending",
                "file_size": "Pending",
                "file_content": "Pending",
                "required_columns": "Pending",
            },
            "issues": [],
        }
        processing = True

    status = status_label(report.get("status"))
    is_processing = processing or _status_norm(report.get("status")) == "processing"
    filename = display_filename(str(report.get("_display_filename") or report.get("filename", "-")))
    issues = report.get("issues", []) or []
    checks_html = "".join(_map_checks(report, processing=is_processing))

    # Right panel
    if is_processing:
        right_panel = f"""
        <div class="fs-right-col">
          <div>
            <h3 class="fs-section-title">Validation status</h3>
            <div class="fs-check-item fs-check-warn" style="align-items:flex-start; padding:16px;">
              <span class="fs-spinner fs-spinner-lg" aria-hidden="true"></span>
              <div>
                <div style="font-size:14px;line-height:20px;font-weight:600;color:var(--on-processing-container);margin-bottom:4px;">Inspecting file contents and schema</div>
                <div style="font-size:13px;line-height:20px;font-weight:400;color:var(--on-processing-container);">Checking file readability and validation rules. Results will update automatically.</div>
              </div>
            </div>
          </div>
          <div class="fs-notify-banner warn">
            <span class="material-symbols-outlined" aria-hidden="true">notifications</span>
            <span>SNS notification armed if validation fails</span>
          </div>
        </div>"""
    elif status == "Rejected":
        issue_rows = "".join(_issue_html(str(i), settings.required_columns) for i in issues)
        if not issue_rows:
            issue_rows = '<div class="fs-issue-row"><span class="material-symbols-outlined" aria-hidden="true">error</span><span>Validation failed.</span></div>'
        right_panel = f"""
        <div class="fs-right-col">
          <div>
            <h3 class="fs-section-title">Detected issues</h3>
            <div class="fs-issues-box">{issue_rows}</div>
          </div>
          <div class="fs-notify-banner">
            <span class="material-symbols-outlined fs-filled" aria-hidden="true">notifications_active</span>
            <span>SNS failure notification triggered</span>
          </div>
        </div>"""
    else:
        right_panel = """
        <div class="fs-right-col">
          <div>
            <h3 class="fs-section-title">Validation summary</h3>
            <div class="fs-valid-box">
              <span class="material-symbols-outlined fs-filled" aria-hidden="true">verified</span>
              <div>
                <p class="fs-valid-box-title">All checks passed</p>
                <p class="fs-valid-box-text">No issues detected. File structure and required checks match the configured rules.</p>
              </div>
            </div>
          </div>
          <div class="fs-notify-banner ok">
            <span class="material-symbols-outlined" aria-hidden="true">notifications_off</span>
            <span>No failure notification required</span>
          </div>
        </div>"""

    return html_block(f"""
<section id="reports" class="fs-section-anchor" aria-label="Latest validation report">
  <article class="fs-report-card">
    <header class="fs-report-header">
      <div class="fs-report-title-wrap">
        <div class="fs-report-doc-icon">
          <span class="material-symbols-outlined" aria-hidden="true">description</span>
        </div>
        <div>
          <h2 class="fs-report-title">Latest validation report</h2>
          <p class="fs-report-filename">{esc(filename)}</p>
        </div>
      </div>
      {_pill_html(status, large=True)}
    </header>
    <div class="fs-report-grid">
      <div>
        <h3 class="fs-section-title">Validation checks</h3>
        <ul class="fs-checklist">{checks_html}</ul>
      </div>
      {right_panel}
    </div>
    {_file_summary_html(report) if not is_processing else ""}
  </article>
</section>""")


def render_history_table(reports: list[dict[str, Any]], pending_uploads: list[dict[str, Any]] | None = None) -> str:
    rows: list[dict[str, Any]] = []
    seen_names: set[str] = set()

    for r in reports or []:
        name = str(r.get("filename", "-"))
        seen_names.add(name)
        rows.append({
            "filename": display_filename(name),
            "status": status_label(r.get("status")),
            "time": r.get("processed_at"),
            "size": r.get("size_bytes"),
            "ts": _parse_dt(r.get("processed_at")) or datetime.min.replace(tzinfo=timezone.utc),
        })

    for p in pending_uploads or []:
        name = str(p.get("filename", "-"))
        # If a report already exists for this base filename (same upload name), skip pending duplicate.
        if name in seen_names:
            continue
        rows.append({
            "filename": display_filename(name),
            "status": "Processing",
            "time": p.get("uploaded_at"),
            "size": p.get("size_bytes"),
            "ts": _parse_dt(p.get("uploaded_at")) or datetime.min.replace(tzinfo=timezone.utc),
        })

    rows.sort(key=lambda x: x["ts"], reverse=True)
    rows = rows[:10]

    if not rows:
        body = """
        <tr><td colspan="4" class="fs-empty" style="padding:24px;">
          <div class="fs-empty-title">No files processed yet</div>
          <div>Upload a file to get started.</div>
        </td></tr>"""
    else:
        body_parts = []
        for row in rows:
            body_parts.append(
                f"""
        <tr>
          <td><span class="fs-file-name">{esc(row['filename'])}</span></td>
          <td>{_pill_html(row['status'], large=False)}</td>
          <td class="fs-time">{esc(relative_time(row['time']))}</td>
          <td class="fs-size">{esc(format_size_compact(row['size']))}</td>
        </tr>"""
            )
        body = "".join(body_parts)

    return html_block(f"""
<section id="history" class="fs-section-anchor" aria-label="Recent processing">
  <article class="fs-card fs-card-pad" style="display:flex;flex-direction:column;gap:16px;">
    <div style="display:flex;align-items:center;justify-content:space-between;gap:16px;">
      <h2 class="fs-report-title" style="font-size:18px;">Recent processing</h2>
      <div id="fs-refresh-anchor"></div>
    </div>
    <div class="fs-table-wrap">
      <table class="fs-table">
        <thead>
          <tr>
            <th scope="col">File</th>
            <th scope="col">Status</th>
            <th scope="col">Time</th>
            <th scope="col" style="text-align:right;">Size</th>
          </tr>
        </thead>
        <tbody>{body}</tbody>
      </table>
    </div>
  </article>
</section>""")
