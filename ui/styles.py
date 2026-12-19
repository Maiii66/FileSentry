"""CSS for FileSentry Streamlit UI."""

from __future__ import annotations

from config import settings


def get_app_css() -> str:
    max_mb = f"{settings.max_file_size_mb:g}"
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Code+Pro:wght@500&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

:root {{
  --icy-bg: #F7F9FC;
  --deep-navy: #0F2A43;
  --accent-blue: #2F80ED;
  --accent-blue-soft: #EFF6FF;
  --primary: #1565D8;
  --on-primary: #FFFFFF;
  --surface: #F7F9FC;
  --on-surface: #0F2A43;
  --surface-container: #FFFFFF;
  --surface-container-low: #F1F5F9;
  --on-surface-variant: #5B6B7C;
  --outline: #CBD5E1;
  --outline-variant: #E3EAF3;
  --valid: #27AE60;
  --valid-container: #ECFDF5;
  --on-valid-container: #14532D;
  --rejected: #EB5757;
  --rejected-container: #FEF2F2;
  --on-rejected-container: #7F1D1D;
  --processing: #F2C94C;
  --processing-container: #FEFCE8;
  --on-processing-container: #713F12;
  --shadow: none;
  --radius-lg: 8px;
  --radius-md: 8px;
  --radius: 8px;
  --radius-sm: 6px;
}}

html, body, [class*="css"] {{
  font-family: 'Inter', sans-serif;
  color: var(--on-surface);
}}
.stApp {{
  background: var(--icy-bg);
}}
header[data-testid="stHeader"], footer, #MainMenu {{
  display: none !important;
}}
div.block-container {{
  max-width: 1184px;
  padding: 24px 32px 40px 32px;
}}
[data-testid="stAppViewContainer"] > .main {{
  background: var(--icy-bg);
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
  width: 240px !important;
  min-width: 240px !important;
  background: #FFFFFF;
  border-right: 1px solid var(--outline-variant);
}}
section[data-testid="stSidebar"] > div {{
  width: 240px;
  padding-top: 20px;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
  padding: 0 20px 20px 20px;
}}
.fs-sidebar-brand {{
  margin-bottom: 28px;
}}
.fs-brand-row {{
  display: flex;
  align-items: center;
  gap: 10px;
}}
.fs-brand-name {{
  font-size: 16px;
  line-height: 24px;
  font-weight: 600;
  color: var(--on-surface);
}}
.fs-sidebar-brand .material-symbols-outlined {{
  font-size: 20px;
  color: var(--on-surface);
}}
.fs-nav {{
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-bottom: 28px;
}}
.fs-nav a {{
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-left: 2px solid transparent;
  border-radius: 4px;
  text-decoration: none !important;
  font-size: 14px;
  line-height: 20px;
  font-weight: 500;
  color: var(--on-surface-variant);
  transition: background-color 120ms ease-out, color 120ms ease-out;
}}
.fs-nav a:hover {{
  background: var(--surface);
  color: var(--on-surface);
}}
.fs-nav a.active {{
  background: var(--accent-blue-soft);
  color: var(--on-surface);
  border-left-color: var(--accent-blue);
}}
.fs-nav .material-symbols-outlined {{
  font-size: 18px;
  color: inherit;
}}
.fs-nav a.active .material-symbols-outlined {{
  color: var(--accent-blue);
}}
.fs-rules {{
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 24px;
}}
.fs-rules-title {{
  margin-bottom: 4px;
  font-size: 12px;
  line-height: 16px;
  font-weight: 600;
  letter-spacing: 0.48px;
  text-transform: uppercase;
  color: var(--on-surface-variant);
}}
.fs-rules-row {{
  display: flex;
  justify-content: space-between;
  gap: 8px;
  align-items: baseline;
}}
.fs-rules-label {{
  font-size: 13px;
  line-height: 20px;
  color: var(--on-surface-variant);
}}
.fs-rules-value {{
  font-size: 13px;
  line-height: 18px;
  font-weight: 500;
  color: var(--on-surface);
}}
.fs-rules-columns {{
  border-top: 1px solid var(--outline-variant);
  padding-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}}
.fs-rules-mono {{
  font-family: 'Source Code Pro', monospace;
  font-size: 13px;
  line-height: 18px;
  color: var(--on-surface);
  overflow-wrap: anywhere;
}}
.fs-sidebar-footer {{
  margin-top: 36px;
  padding-top: 14px;
  border-top: 1px solid var(--outline-variant);
  color: var(--on-surface-variant);
  font-size: 12px;
  line-height: 16px;
}}
.fs-sr-only {{
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
}}

/* Main layout */
.fs-main {{
  max-width: 1120px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding-top: 8px;
}}
.fs-page-header {{
  display: flex;
  flex-direction: column;
  gap: 2px;
}}
.fs-page-title {{
  font-size: 24px;
  line-height: 32px;
  font-weight: 600;
  letter-spacing: -0.4px;
  color: var(--on-surface);
  margin: 0;
}}
.fs-page-subtitle {{
  font-size: 13px;
  line-height: 18px;
  color: var(--on-surface-variant);
  margin: 4px 0 0 0;
}}
.fs-last-updated {{
  color: var(--on-surface-variant);
  font-size: 13px;
  line-height: 18px;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  text-align: right;
  padding-top: 8px;
}}

/* Cards */
.fs-card {{
  background: var(--surface-container);
  border: 1px solid var(--outline-variant);
  border-radius: 8px;
}}
.fs-card-pad {{
  padding: 24px;
}}

/* Stat cards */
.fs-stats-grid {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0;
  margin-top: 0;
  background: var(--surface-container);
  border: 1px solid var(--outline-variant);
  border-radius: 8px;
  overflow: hidden;
}}
.fs-stat-item {{
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}}
.fs-stat-item + .fs-stat-item {{
  border-left: 1px solid var(--outline-variant);
}}
.fs-stat-label {{
  font-size: 12px;
  line-height: 16px;
  font-weight: 500;
  letter-spacing: 0.48px;
  text-transform: uppercase;
  color: var(--on-surface-variant);
  margin: 0;
}}
.fs-stat-value {{
  font-size: 32px;
  line-height: 40px;
  font-weight: 600;
  letter-spacing: -0.6px;
  color: var(--on-surface);
  margin: 0;
  font-variant-numeric: tabular-nums;
}}
.fs-stat-caption {{
  margin: 0;
  color: var(--on-surface-variant);
  font-size: 12px;
  line-height: 16px;
  font-variant-numeric: tabular-nums;
}}

/* Upload area */
.fs-upload-wrap .fs-upload-hint {{
  margin: 4px 0 8px 0;
  color: var(--on-surface-variant);
  font-size: 13px;
  line-height: 18px;
}}
[data-testid="stFileUploader"] {{
  background: #FFFFFF;
  border: 1px dashed var(--outline);
  border-radius: 8px;
  padding: 16px 20px;
  box-shadow: none;
}}
[data-testid="stFileUploader"]:hover {{
  border-color: var(--accent-blue);
  background: #FFFFFF;
}}
[data-testid="stFileUploader"] > label {{
  display: none !important;
}}
[data-testid="stFileUploader"] section {{
  padding: 0;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {{
  background: transparent;
  padding: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div > span {{
  display: none !important;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div::before {{
  content: "Drop a file here or browse";
  display: block;
  font-size: 16px;
  line-height: 24px;
  font-weight: 600;
  color: var(--on-surface);
  margin-bottom: 2px;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div::after {{
  content: "CSV, JSON or TXT, up to {max_mb} MB";
  display: block;
  font-size: 13px;
  line-height: 18px;
  color: var(--on-surface-variant);
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] {{
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  text-align: left;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]::before {{
  content: "cloud_upload";
  font-family: 'Material Symbols Outlined';
  font-size: 24px;
  line-height: 1;
  color: var(--on-surface-variant);
  width: 32px;
  margin-right: 12px;
}}
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {{
  background: #FFFFFF;
  color: var(--on-surface);
  border: 1px solid var(--outline-variant);
  border-radius: 6px;
  font-weight: 500;
  padding: 0.35rem 0.75rem;
}}
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"]:hover {{
  background: var(--surface-container-low);
  color: var(--on-surface);
}}
[data-testid="stFileUploader"] small {{
  display: none !important;
}}

/* Buttons */
.stButton > button {{
  border-radius: 6px !important;
  font-weight: 500 !important;
  font-family: 'Inter', sans-serif !important;
  transition: all 120ms ease-out !important;
}}
.stButton > button[kind="primary"] {{
  background: var(--primary) !important;
  color: #FFFFFF !important;
  border: 1px solid var(--primary) !important;
}}
.stButton > button[kind="primary"]:hover {{
  background: var(--accent-blue) !important;
  border-color: var(--accent-blue) !important;
}}
.stButton > button[kind="secondary"] {{
  background: #FFFFFF !important;
  color: var(--on-surface) !important;
  border: 1px solid var(--outline-variant) !important;
}}
.stButton > button[kind="secondary"]:hover {{
  background: var(--surface-container-low) !important;
}}

/* Report card */
.fs-report-card {{
  background: var(--surface-container);
  border: 1px solid var(--outline-variant);
  border-radius: 16px;
  box-shadow: var(--shadow);
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}}
.fs-report-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--outline-variant);
}}
.fs-report-title-wrap {{
  display: flex;
  align-items: center;
  gap: 16px;
}}
.fs-report-doc-icon {{
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--outline-variant);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}
.fs-report-doc-icon .material-symbols-outlined {{
  color: var(--accent-blue);
  font-size: 20px;
}}
.fs-report-title {{
  font-size: 18px;
  line-height: 26px;
  font-weight: 600;
  letter-spacing: -0.2px;
  color: var(--on-surface);
  margin: 0;
}}
.fs-report-filename {{
  font-family: 'Source Code Pro', monospace;
  font-size: 13px;
  line-height: 18px;
  font-weight: 500;
  color: var(--on-surface-variant);
  margin: 2px 0 0 0;
  word-break: break-all;
}}
.fs-pill {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 16px;
  border-radius: 9999px;
  font-size: 14px;
  line-height: 20px;
  font-weight: 600;
  white-space: nowrap;
}}
.fs-pill .material-symbols-outlined {{ font-size: 18px; }}
.fs-pill-valid {{
  background: var(--valid-container);
  color: var(--on-valid-container);
  border: 1px solid rgba(39,174,96,0.3);
}}
.fs-pill-valid .material-symbols-outlined {{ color: var(--valid); }}
.fs-pill-rejected {{
  background: var(--rejected-container);
  color: var(--on-rejected-container);
  border: 1px solid rgba(235,87,87,0.3);
}}
.fs-pill-rejected .material-symbols-outlined {{ color: var(--rejected); }}
.fs-pill-processing {{
  background: var(--processing-container);
  color: var(--on-processing-container);
  border: 1px solid rgba(242,201,76,0.5);
}}
.fs-report-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
}}
.fs-section-title {{
  font-size: 15px;
  line-height: 22px;
  font-weight: 600;
  color: var(--on-surface);
  margin: 0 0 8px 0;
}}
.fs-checklist {{
  display: flex;
  flex-direction: column;
  gap: 8px;
  list-style: none;
  padding: 0;
  margin: 0;
  width: 100%;
}}
.fs-check-item {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--outline-variant);
  font-size: 14px;
  line-height: 22px;
  color: var(--on-surface);
  width: 100%;
  box-sizing: border-box;
}}
.fs-check-item .material-symbols-outlined {{ font-size: 20px; flex-shrink: 0; }}
.fs-check-text {{
  white-space: nowrap;
}}
.fs-check-pass .material-symbols-outlined {{ color: var(--valid); }}
.fs-check-fail {{
  background: var(--rejected-container);
  border-color: rgba(235,87,87,0.3);
  color: var(--on-rejected-container);
  font-weight: 600;
}}
.fs-check-fail .material-symbols-outlined {{ color: var(--rejected); }}
.fs-check-warn {{
  background: rgba(255,239,205,0.5);
  border-color: rgba(242,201,76,0.5);
  color: var(--on-processing-container);
  font-weight: 600;
}}
.fs-check-skip .material-symbols-outlined {{ color: var(--outline); }}
.fs-issues-box {{
  border-radius: 12px;
  background: rgba(255,237,235,0.6);
  border: 1px solid rgba(235,87,87,0.3);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.fs-issue-row {{
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 14px;
  line-height: 22px;
  color: var(--on-rejected-container);
}}
.fs-issue-row .material-symbols-outlined {{
  color: var(--rejected);
  font-size: 18px;
  margin-top: 2px;
}}
.fs-issue-row code, .fs-check-item code {{
  font-family: 'Source Code Pro', monospace;
  font-size: 13px;
  background: rgba(255,255,255,0.6);
  padding: 0 4px;
  border-radius: 4px;
}}
.fs-valid-box {{
  border-radius: 12px;
  background: rgba(232,248,239,0.6);
  border: 1px solid rgba(39,174,96,0.3);
  padding: 16px;
  display: flex;
  align-items: flex-start;
  gap: 12px;
}}
.fs-valid-box .material-symbols-outlined {{
  color: var(--valid);
  font-size: 24px;
  flex-shrink: 0;
}}
.fs-valid-box-title {{
  font-size: 14px;
  line-height: 20px;
  font-weight: 600;
  color: var(--on-valid-container);
  margin: 0 0 4px 0;
}}
.fs-valid-box-text {{
  font-size: 13px;
  line-height: 20px;
  color: var(--on-valid-container);
  margin: 0;
}}
.fs-notify-banner {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--outline-variant);
  font-size: 13px;
  line-height: 20px;
  color: var(--on-surface-variant);
}}
.fs-notify-banner .material-symbols-outlined {{ font-size: 18px; color: var(--accent-blue); }}
.fs-notify-banner.warn .material-symbols-outlined {{ color: var(--accent-blue); }}
.fs-notify-banner.ok .material-symbols-outlined {{ color: var(--valid); }}
.fs-right-col {{
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 16px;
}}

/* Table */
.fs-table-wrap {{
  width: 100%;
  overflow-x: auto;
}}
.fs-table {{
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}}
.fs-table th {{
  padding: 12px 16px;
  font-size: 12px;
  line-height: 16px;
  font-weight: 600;
  letter-spacing: 0.2px;
  color: var(--on-surface-variant);
  border-bottom: 1px solid var(--outline-variant);
}}
.fs-table td {{
  padding: 14px 16px;
  border-bottom: 1px solid var(--outline-variant);
  vertical-align: middle;
}}
.fs-table tbody tr:hover {{
  background: rgba(244,248,252,0.6);
}}
.fs-file-name {{
  font-family: 'Source Code Pro', monospace;
  font-size: 13px;
  line-height: 18px;
  font-weight: 500;
  color: var(--on-surface);
}}
.fs-time, .fs-size {{
  font-size: 13px;
  line-height: 20px;
  color: var(--on-surface-variant);
  font-variant-numeric: tabular-nums;
}}
.fs-size {{ text-align: right; }}
.fs-status-pill {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 9999px;
  font-size: 12px;
  line-height: 16px;
  font-weight: 600;
  letter-spacing: 0.2px;
}}
.fs-dot {{
  width: 8px;
  height: 8px;
  border-radius: 9999px;
  flex-shrink: 0;
}}
.fs-status-valid {{ background: var(--valid-container); color: var(--on-valid-container); border: 1px solid rgba(39,174,96,0.3); }}
.fs-status-valid .fs-dot {{ background: var(--valid); }}
.fs-status-rejected {{ background: var(--rejected-container); color: var(--on-rejected-container); border: 1px solid rgba(235,87,87,0.3); }}
.fs-status-rejected .fs-dot {{ background: var(--rejected); }}
.fs-status-processing {{ background: var(--processing-container); color: var(--on-processing-container); border: 1px solid rgba(242,201,76,0.5); }}
.fs-status-processing .fs-dot {{ background: var(--processing); }}

/* Spinner */
@keyframes fs-spin {{
  from {{ transform: rotate(0deg); }}
  to {{ transform: rotate(360deg); }}
}}
.fs-spinner {{
  width: 16px;
  height: 16px;
  border-radius: 9999px;
  border: 2px solid var(--processing);
  border-top-color: var(--on-processing-container);
  animation: fs-spin 0.9s linear infinite;
  display: inline-block;
  flex-shrink: 0;
}}
.fs-spinner-lg {{
  width: 24px;
  height: 24px;
  margin-top: 2px;
}}

/* Empty / misc */
.fs-empty {{
  padding: 28px 24px;
  text-align: center;
  color: var(--on-surface-variant);
  font-size: 14px;
  line-height: 22px;
}}
.fs-empty-title {{
  font-size: 16px;
  font-weight: 600;
  color: var(--on-surface);
  margin-bottom: 6px;
}}
.fs-section-anchor {{ scroll-margin-top: 16px; }}
#reports.fs-section-anchor,
#history.fs-section-anchor {{
  margin-top: 24px;
}}
.fs-muted {{ color: var(--on-surface-variant); }}
.material-symbols-outlined {{
  font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
  vertical-align: middle;
  line-height: 1;
}}
.fs-filled {{
  font-variation-settings: 'FILL' 1, 'wght' 400, 'GRAD' 0, 'opsz' 24;
}}

/* Responsive */
@media (max-width: 1100px) {{
  .fs-stats-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .fs-report-grid {{ grid-template-columns: 1fr; }}
}}
@media (max-width: 700px) {{
  .fs-stats-grid {{ grid-template-columns: 1fr; }}
  div.block-container {{ padding: 0 16px 24px 16px; }}
}}
</style>
"""
