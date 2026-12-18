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
  --icy-bg: #F4F8FC;
  --deep-navy: #0F2A43;
  --accent-blue: #2F80ED;
  --accent-blue-soft: #EAF2FD;
  --primary: #005CBA;
  --on-primary: #FFFFFF;
  --surface: #F4F8FC;
  --on-surface: #0F2A43;
  --surface-container: #FFFFFF;
  --surface-container-low: #E9F1FF;
  --on-surface-variant: #48607C;
  --outline: #7A93B1;
  --outline-variant: #D0E4FF;
  --valid: #27AE60;
  --valid-container: #E8F8EF;
  --on-valid-container: #005228;
  --rejected: #EB5757;
  --rejected-container: #FFEDEB;
  --on-rejected-container: #8E101C;
  --processing: #F2C94C;
  --processing-container: #FFEFCD;
  --on-processing-container: #584400;
  --shadow: 0 4px 20px -2px rgba(15, 42, 67, 0.05);
  --radius-lg: 16px;
  --radius-md: 12px;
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
  max-width: 1460px;
  padding: 0 32px 40px 32px;
}}
[data-testid="stAppViewContainer"] > .main {{
  background: var(--icy-bg);
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
  width: 260px !important;
  min-width: 260px !important;
  background: #FFFFFF;
  border-right: 1px solid var(--outline-variant);
}}
section[data-testid="stSidebar"] > div {{
  width: 260px;
  padding-top: 24px;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
  padding: 0 24px 24px 24px;
}}
.fs-sidebar-brand {{
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 32px;
}}
.fs-brand-row {{
  display: flex;
  align-items: center;
  gap: 8px;
}}
.fs-brand-icon {{
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: var(--accent-blue-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}
.fs-brand-name {{
  font-size: 18px;
  line-height: 26px;
  font-weight: 600;
  letter-spacing: -0.2px;
  color: var(--on-surface);
}}
.fs-brand-tagline {{
  padding-left: 44px;
  font-size: 12px;
  line-height: 16px;
  letter-spacing: 0.2px;
  color: var(--on-surface-variant);
}}
.fs-nav {{
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 24px;
}}
.fs-nav a {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 8px;
  text-decoration: none !important;
  font-size: 14px;
  line-height: 20px;
  font-weight: 600;
  color: var(--on-surface-variant);
  transition: background-color 150ms ease-out, color 150ms ease-out;
}}
.fs-nav a:hover {{
  background: var(--surface);
  color: var(--on-surface);
}}
.fs-nav a.active {{
  background: var(--accent-blue-soft);
  color: var(--primary);
}}
.fs-nav .material-symbols-outlined {{
  font-size: 18px;
  color: inherit;
}}
.fs-nav a.active .material-symbols-outlined {{
  color: var(--accent-blue);
}}
.fs-rules-box {{
  background: var(--surface);
  border: 1px solid var(--outline-variant);
  border-radius: 12px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 8px;
}}
.fs-rules-title {{
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  line-height: 16px;
  font-weight: 600;
  letter-spacing: 0.2px;
  color: var(--on-surface);
}}
.fs-rules-title .material-symbols-outlined {{
  color: var(--accent-blue);
  font-size: 18px;
}}
.fs-rules-row {{
  display: flex;
  justify-content: space-between;
  gap: 8px;
  align-items: center;
}}
.fs-rules-label {{
  font-size: 13px;
  line-height: 20px;
  color: var(--on-surface-variant);
}}
.fs-rules-value {{
  font-size: 12px;
  line-height: 16px;
  font-weight: 600;
  color: var(--on-surface);
}}
.fs-rules-divider {{
  border-top: 1px solid var(--outline-variant);
  padding-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.fs-chip-wrap {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}}
.fs-chip {{
  padding: 2px 8px;
  border-radius: 6px;
  background: #FFFFFF;
  border: 1px solid var(--outline-variant);
  font-family: 'Source Code Pro', monospace;
  font-size: 13px;
  line-height: 18px;
  font-weight: 500;
  color: var(--on-surface);
}}

/* Main layout */
.fs-main {{
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding-top: 32px;
}}
.fs-page-header {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}}
.fs-page-title {{
  font-size: 24px;
  line-height: 32px;
  font-weight: 700;
  letter-spacing: -0.3px;
  color: var(--on-surface);
  margin: 0;
}}
.fs-page-subtitle {{
  font-size: 14px;
  line-height: 22px;
  color: var(--on-surface-variant);
  margin: 4px 0 0 0;
}}

/* Cards */
.fs-card {{
  background: var(--surface-container);
  border: 1px solid var(--outline-variant);
  border-radius: 16px;
  box-shadow: var(--shadow);
}}
.fs-card-pad {{
  padding: 24px;
}}

/* Stat cards */
.fs-stats-grid {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 24px;
  margin-top: 24px;
}}
.fs-stat-card {{
  background: var(--surface-container);
  border: 1px solid var(--outline-variant);
  border-radius: 16px;
  box-shadow: var(--shadow);
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 16px;
  min-height: 132px;
}}
.fs-stat-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}}
.fs-stat-label {{
  font-size: 13px;
  line-height: 20px;
  font-weight: 500;
  color: var(--on-surface-variant);
  margin: 0;
}}
.fs-stat-icon {{
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}}
.fs-stat-icon .material-symbols-outlined {{ font-size: 20px; }}
.fs-icon-blue {{ background: var(--accent-blue-soft); color: var(--accent-blue); }}
.fs-icon-green {{ background: var(--valid-container); color: var(--valid); }}
.fs-icon-red {{ background: var(--rejected-container); color: var(--rejected); }}
.fs-icon-amber {{ background: var(--processing-container); color: var(--on-processing-container); }}
.fs-stat-value {{
  font-size: 28px;
  line-height: 36px;
  font-weight: 700;
  letter-spacing: -0.5px;
  color: var(--on-surface);
  margin: 0;
  font-variant-numeric: tabular-nums;
}}

/* Upload area */
.fs-upload-wrap .fs-upload-hint {{
  margin: -8px 0 12px 0;
  text-align: center;
  color: var(--on-surface-variant);
  font-size: 13px;
}}
[data-testid="stFileUploader"] {{
  background: #FFFFFF;
  border: 2px dashed var(--accent-blue);
  border-radius: 16px;
  padding: 24px 24px 8px 24px;
  box-shadow: 0 4px 20px -2px rgba(15,42,67,0.04);
}}
[data-testid="stFileUploader"]:hover {{
  background: rgba(234, 242, 253, 0.4);
}}
[data-testid="stFileUploader"] > label {{
  display: none !important;
}}
[data-testid="stFileUploader"] section {{
  padding: 8px 0 0 0;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {{
  background: transparent;
  padding: 0;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div > span {{
  display: none !important;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div::before {{
  content: "Drag and drop or Browse";
  display: block;
  font-size: 18px;
  line-height: 26px;
  font-weight: 600;
  letter-spacing: -0.2px;
  color: var(--on-surface);
  margin-bottom: 4px;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] > div::after {{
  content: "CSV, JSON or TXT · Up to {max_mb} MB";
  display: block;
  font-size: 13px;
  line-height: 20px;
  color: var(--on-surface-variant);
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] {{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]::before {{
  content: "cloud_upload";
  font-family: 'Material Symbols Outlined';
  font-size: 34px;
  line-height: 1;
  color: var(--accent-blue);
  background: var(--accent-blue-soft);
  width: 56px;
  height: 56px;
  border-radius: 9999px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 4px auto 8px auto;
}}
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {{
  background: var(--primary);
  color: #FFFFFF;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  padding: 0.55rem 1.2rem;
}}
[data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"]:hover {{
  background: var(--accent-blue);
  color: #FFFFFF;
}}
[data-testid="stFileUploader"] small {{
  display: none !important;
}}

/* Buttons */
.stButton > button {{
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-family: 'Inter', sans-serif !important;
  transition: all 150ms ease-out !important;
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
