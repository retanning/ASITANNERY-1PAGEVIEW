import base64
import datetime
import re
import smtplib
import urllib.parse
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ASI Tannery - 1 Page View Monitoring",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1SWR-BNKIWcPttwikJFJBcNmZAHJez_CuFXIMwz_W4_g"
SHEET_1PV = "1 Page View"
GID_1PV = "1131837077"
EXPORT_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID_1PV}"
GVIZ_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_1PV)}"

SHEET_PO_TAN = "PO TANNING"
GID_PO_TAN = "2076428437"
GVIZ_PO_TAN_URL = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}"
    f"/export?format=csv&gid={GID_PO_TAN}"
)

SHEET_PO_RET = "PO RETANNING"
GVIZ_PO_RET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_PO_RET)}"

# --- SUMBER DATA TAB TLS HASIL FINISH ---
TLS_HF_SHEET_ID = "1G9YDvp1y2ZTsYpy1kutTuJH32X-Hn0aPo_g49PmcO1w"
TLS_HF_GID = "1415415438"
EXPORT_TLS_HF_URL = (
    f"https://docs.google.com/spreadsheets/d/{TLS_HF_SHEET_ID}"
    f"/export?format=csv&gid={TLS_HF_GID}"
)

# --- SUMBER DATA MASTER TRACEABILITY PO (TABEL 1: PO RETANNING) ---
MASTER_PO_RET_SHEET_ID = "1XVpCzIJxETOCgQDylW88Cq9UtVZlfp8QRxRF5_h-GOY"
MASTER_PO_RET_GID = "397593779"
MASTER_PO_RET_SHEET = "PO RETANNING"
GVIZ_MASTER_PO_RET_URL = (
    f"https://docs.google.com/spreadsheets/d/{MASTER_PO_RET_SHEET_ID}"
    f"/export?format=csv&gid={MASTER_PO_RET_GID}"
)

# --- SUMBER DATA MASTER TRACEABILITY PO (TABEL 2: TC / WB) ---
MASTER_TCWB_SHEET_ID = "1qurw5-nVyqpOnQCfhSfSh0h6nLNBpyjQGXR-AMbbZ-0"
MASTER_TCWB_SHEET_TC = "TC"
MASTER_TCWB_SHEET_WB = "WB"
GVIZ_MASTER_TC_URL = (
    f"https://docs.google.com/spreadsheets/d/{MASTER_TCWB_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(MASTER_TCWB_SHEET_TC)}"
)
GVIZ_MASTER_WB_URL = (
    f"https://docs.google.com/spreadsheets/d/{MASTER_TCWB_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(MASTER_TCWB_SHEET_WB)}"
)

# --- SUMBER DATA MASTER TRACEABILITY PO (TABEL 3: REKAP PO TANNING) ---
MASTER_REKAP_TAN_SHEET_ID = "1ugVNpsW_cEQoqLDQOWF0WlN0iQhKnSPmfHMJnssdM8g"
MASTER_REKAP_TAN_GID = "1282292707"
MASTER_REKAP_TAN_SHEET = "REKAP PO TANNING"
EXPORT_MASTER_REKAP_TAN_URL = (
    f"https://docs.google.com/spreadsheets/d/{MASTER_REKAP_TAN_SHEET_ID}"
    f"/export?format=csv&gid={MASTER_REKAP_TAN_GID}"
)

# --- SUMBER DATA TRACEABILITY PROSES: SHAVING RETANNING ---
TRACE_SHAV_SHEET_ID = "1_AEVF0o_ANn28FVY3s9TcNNf31llUARObkn7hmmEP24"
TRACE_SHAV_GID = "192897170"
TRACE_SHAV_SHEET_NAME = "QUERY ANALYSIS"
EXPORT_TRACE_SHAV_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_SHAV_SHEET_ID}"
    f"/export?format=csv&gid={TRACE_SHAV_GID}"
)
GVIZ_TRACE_SHAV_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_SHAV_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(TRACE_SHAV_SHEET_NAME)}"
)

# --- SUMBER DATA TRACEABILITY PROSES: RETANNING & HANGING ---
TRACE_RET_SHEET_ID = "12GAm9i3e0cKmBkQAWo4BtFIdQMbCFrftQNU-nllRMec"
TRACE_RET_SHEET_NAME = "Retanning"
TRACE_RET_GID = "0"
TRACE_RET_PO_COL = ""  # Opsional: isi huruf kolom No PO (mis. "D") jika ingin mengunci pencarian ke 1 kolom
GVIZ_TRACE_RET_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_RET_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(TRACE_RET_SHEET_NAME)}"
)
EXPORT_TRACE_RET_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_RET_SHEET_ID}"
    f"/export?format=csv&gid={TRACE_RET_GID}"
)

TRACE_HANG_SHEET_NAME = "Hanging"
TRACE_HANG_PO_COL = "F"
GVIZ_TRACE_HANG_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_RET_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(TRACE_HANG_SHEET_NAME)}"
)

# --- SUMBER DATA TRACEABILITY PROSES: TC (HASIL SELEKSI TC/WB & RINCIAN PO TC/WB) ---
TRACE_TC_SELEKSI_SHEET_ID = "1QYmM5Z8TmGb0EWeubvTlp2as5CjAKt6XcXqJl3KeM4M"
TRACE_TC_SELEKSI_GID = "734488089"
TRACE_TC_SELEKSI_SHEET = "NEW"
GVIZ_TRACE_TC_SELEKSI_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_TC_SELEKSI_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(TRACE_TC_SELEKSI_SHEET)}"
)
EXPORT_TRACE_TC_SELEKSI_URL = (
    f"https://docs.google.com/spreadsheets/d/{TRACE_TC_SELEKSI_SHEET_ID}"
    f"/export?format=csv&gid={TRACE_TC_SELEKSI_GID}"
)

# Rincian PO TC/WB (Kolom C = No. PO, Kolom J = No. TC, Kolom Q = LBR, Kolom R = SF)
RINCIAN_TCWB_SHEET_ID = MASTER_TCWB_SHEET_ID
RINCIAN_TCWB_PO_COL = "C"
RINCIAN_TCWB_TC_COL = "J"
GVIZ_RINCIAN_TC_URL = (
    f"https://docs.google.com/spreadsheets/d/{RINCIAN_TCWB_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote('TC')}"
)
GVIZ_RINCIAN_WB_URL = (
    f"https://docs.google.com/spreadsheets/d/{RINCIAN_TCWB_SHEET_ID}"
    f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote('WB')}"
)

# --- MAPPING EKSPLISIT 22 DEFECT HASIL FINISH (Nama, Kolom SF, Kolom %) ---
DEFECT_COLUMN_MAP = [
    ("Akar Bulu", "AL", "AM"),
    ("Rumput", "AO", "AP"),
    ("Gembos", "AR", "AS"),
    ("Kaku", "AU", "AV"),
    ("Tebal", "AX", "AY"),
    ("TP", "BA", "BB"),
    ("Tipis", "BD", "BE"),
    ("WTO Muda", "BG", "BH"),
    ("WTO Tua", "BJ", "BK"),
    ("Belang", "BM", "BN"),
    ("Kerak", "BP", "BQ"),
    ("Chrome VI", "BS", "BT"),
    ("Luntur", "BV", "BW"),
    ("Licin", "BY", "BZ"),
    ("Cepel", "CB", "CC"),
    ("R", "CH", "CI"),
    ("RPK", "CK", "CL"),
    ("RPS", "CN", "CO"),
    ("Mangkak", "CQ", "CR"),
    ("Pot Besar", "CT", "CU"),
    ("Pot Kecil", "CW", "CX"),
    ("Beda Jenis", "CZ", "DA"),
]

# --- SPESIFIKASI 19 GRAFIK LINE CHART DI DALAM EXPANDER (3 PER BARIS) ---
HF_CHART_SPECS = [
    ("Gudang A", "Ingrade (%)", "#123458"),
    ("Gudang Re", "Gudang Re (%)", "#4E8D9C"),
    ("Gudang O", "Gudang O (%)", "#2E7D57"),
    ("Susut", "Susut (%)", "#123458"),
    ("Tipis", "Tipis (%)", "#4E8D9C"),
    ("R", "R (%)", "#2E7D57"),
    ("RPK", "RPK (%)", "#123458"),
    ("RPS", "RPS (%)", "#4E8D9C"),
    ("Belang", "Belang (%)", "#2E7D57"),
    ("Akar Bulu", "Akar Bulu (%)", "#123458"),
    ("Gembos", "Gembos (%)", "#4E8D9C"),
    ("Kaku", "Kaku (%)", "#2E7D57"),
    ("Tebal", "Tebal (%)", "#123458"),
    ("TP", "TP (%)", "#4E8D9C"),
    ("WTO Muda", "WTO Muda (%)", "#2E7D57"),
    ("WTO Tua", "WTO Tua (%)", "#123458"),
    ("Rumput", "Rumput (%)", "#4E8D9C"),
    ("Mangkak", "Mangkak (%)", "#2E7D57"),
    ("Beda Jenis", "Beda Jenis (%)", "#123458"),
]

T2_PO_PALETTE = [
    {"accent": "#123458", "bg": "#EEF3F8", "badge_bg": "#123458", "badge_fg": "#EDF7BD", "dot": "#85C79A"},
    {"accent": "#4E8D9C", "bg": "#EFF7F8", "badge_bg": "#4E8D9C", "badge_fg": "#FFFFFF", "dot": "#EDF7BD"},
    {"accent": "#2E7D57", "bg": "#EFF8F3", "badge_bg": "#2E7D57", "badge_fg": "#FFFFFF", "dot": "#EDF7BD"},
    {"accent": "#C97A1A", "bg": "#FDF5EA", "badge_bg": "#C97A1A", "badge_fg": "#FFFFFF", "dot": "#FFF2D6"},
    {"accent": "#8B3A62", "bg": "#F9EFF4", "badge_bg": "#8B3A62", "badge_fg": "#FFFFFF", "dot": "#F8D6E6"},
    {"accent": "#4F6D7A", "bg": "#F1F5F7", "badge_bg": "#4F6D7A", "badge_fg": "#FFFFFF", "dot": "#DCE6EC"},
]
# --- PALET WARNA BUBBLE SHAVING RETANNING ---
SHAV_BUBBLE_PALETTE = [
    {"bg": "#E8F4F8", "bd": "#4E8D9C", "fg": "#123458", "pill": "#4E8D9C"},
    {"bg": "#EEF7F1", "bd": "#5FA87D", "fg": "#1B4D2E", "pill": "#2E7D57"},
    {"bg": "#FDF3E7", "bd": "#E09A48", "fg": "#7C350B", "pill": "#C97A1A"},
    {"bg": "#F7ECF2", "bd": "#BA6B94", "fg": "#6D2148", "pill": "#8B3A62"},
    {"bg": "#EEF2FA", "bd": "#5C7BB8", "fg": "#1F3561", "pill": "#3B5998"},
    {"bg": "#F6F8E8", "bd": "#9DB052", "fg": "#3E4A10", "pill": "#7A8B2E"},
    {"bg": "#FCEEEB", "bd": "#DC7A68", "fg": "#7A2316", "pill": "#C04A36"},
    {"bg": "#EEF6F6", "bd": "#49A09D", "fg": "#154B4A", "pill": "#2B7A78"},
    {"bg": "#F3EFFA", "bd": "#8C72B8", "fg": "#3D2663", "pill": "#6A4C93"},
    {"bg": "#FEF6E6", "bd": "#D8AD48", "fg": "#6E4F05", "pill": "#B8860B"},
    {"bg": "#EAF2F6", "bd": "#6A8FA6", "fg": "#1D3B4C", "pill": "#4F6D7A"},
    {"bg": "#FBEFF4", "bd": "#D4759A", "fg": "#6E1D3F", "pill": "#B03A6B"},
]


def find_local_image(filename: str) -> Path | None:
    for candidate in (Path(__file__).parent / filename, Path(filename)):
        if candidate.exists():
            return candidate
    return None


@st.cache_data(show_spinner=False)
def get_mascot_image_info(filename: str = "Maskot_Tannery.png") -> tuple[str, str | None]:
    img_path = find_local_image(filename)
    if img_path:
        return f"data:image/png;base64,{base64.b64encode(img_path.read_bytes()).decode()}", str(img_path)
    return "", None


@st.cache_data(show_spinner=False)
def get_banner_image_url(filename: str = "Banner_1.jpeg") -> str:
    img_path = find_local_image(filename)
    if img_path:
        return f"data:image/jpeg;base64,{base64.b64encode(img_path.read_bytes()).decode()}"
    return ""


CHROME_REFRESH_ICON_URL = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23E8EAED'>"
    "<path d='M17.65 6.35A7.958 7.958 0 0 0 12 4c-4.42 0-7.99 3.58-7.99 8"
    "s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0 1 12 18"
    "c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z'/>"
    "</svg>"
)

MASCOT_IMG_URL, MASCOT_IMG_PATH = get_mascot_image_info("Maskot_Tannery.png")
BANNER_IMG_URL = get_banner_image_url("Banner_1.jpeg")
MASCOT_BTN_BG_CSS = (
    f"background-image: url('{MASCOT_IMG_URL}') !important;"
    if MASCOT_IMG_URL
    else "background: linear-gradient(135deg, #4A1414 0%, #C94E4E 100%) !important;"
)

# --- STYLING UTAMA ---
st.markdown(
    f"""
    <style>
    .block-container {{ padding: 0.9rem 1rem 1.5rem 1rem; max-width: 100%; }}
    [data-testid="stHorizontalBlock"] {{ gap: 0.6rem !important; }}

    /* SIDEBAR GELAP MODERN */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0D2540 0%, #123458 55%, #0F2B49 100%) !important;
        border-right: 1px solid rgba(133, 199, 154, 0.25) !important;
        box-shadow: 2px 0 12px rgba(13, 37, 64, 0.22) !important;
    }}
    section[data-testid="stSidebar"] > div:first-child {{ padding: 1.35rem 1rem 0 1rem; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{ display: flex !important; flex-direction: column !important; height: 100dvh !important; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{ flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; padding-bottom: 14px !important; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"],
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.2rem !important; }}

    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stSidebarHeader"] button,
    section[data-testid="stSidebar"] button[aria-label*="Collapse"],
    section[data-testid="stSidebar"] button[aria-label*="Hide"],
    section[data-testid="stSidebar"] button[aria-label*="Close"] {{ color: #FFFFFF !important; }}
    [data-testid="stSidebarCollapseButton"] button svg,
    [data-testid="stSidebarHeader"] button svg,
    [data-testid="stSidebarCollapseButton"] button span,
    [data-testid="stSidebarHeader"] button span,
    section[data-testid="stSidebar"] button[aria-label*="Collapse"] svg,
    section[data-testid="stSidebar"] button[aria-label*="Hide"] svg,
    section[data-testid="stSidebar"] button[aria-label*="Close"] svg {{ color: #FFFFFF !important; fill: #FFFFFF !important; stroke: #FFFFFF !important; }}

    .sb-brand-wrap {{ padding: 0 0 12px 0; margin: 0 0 12px 0; border-bottom: 1px solid rgba(237, 247, 189, 0.20); }}
    .sb-header-title {{ font-size: 18px; font-weight: 800; color: #EDF7BD; letter-spacing: 0.4px; margin: 0; line-height: 1.2; }}
    .sb-header-sub {{ font-size: 11px; font-weight: 500; color: #85C79A; margin-top: 4px; letter-spacing: 0.25px; }}
    .sb-nav-label {{ display: block; font-size: 10px; font-weight: 700; color: rgba(237, 247, 189, 0.58); text-transform: uppercase; letter-spacing: 1px; line-height: 1.4; margin: 0 0 10px 2px !important; padding: 0 !important; }}

    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
        background: transparent !important; color: rgba(255, 255, 255, 0.86) !important;
        border: none !important; border-bottom: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 0 !important; box-shadow: none !important; font-weight: 600 !important; font-size: 13.5px !important;
        padding: 0.62rem 0.65rem !important; min-height: 40px !important; margin: 2px 0 !important;
        display: flex !important; align-items: center !important; justify-content: flex-start !important; text-align: left !important; width: 100% !important; transition: all 0.2s ease !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] > div,
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] p {{ display: flex !important; justify-content: flex-start !important; align-items: center !important; text-align: left !important; width: 100% !important; margin: 0 !important; color: inherit !important; }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{ color: #EDF7BD !important; border-bottom-color: #85C79A !important; padding-left: 0.9rem !important; }}

    .sb-active-card {{ border-left: 3.5px solid #85C79A; border-bottom: 1.5px solid rgba(133, 199, 154, 0.45); background: rgba(78, 141, 156, 0.22); padding: 0.62rem 0.65rem; min-height: 40px; margin: 4px 0; border-radius: 0 6px 0 0; display: flex; justify-content: flex-start; align-items: center; text-align: left; }}
    .sb-active-text {{ font-size: 13.5px; font-weight: 800; color: #EDF7BD; text-align: left; }}

    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:has([data-testid="stHorizontalBlock"]) {{ margin-top: auto !important; width: 100% !important; }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {{ border-top: 1px solid rgba(237, 247, 189, 0.20) !important; padding: 12px 2px 6px 2px !important; display: flex !important; align-items: center !important; gap: 0.45rem !important; background: transparent !important; }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="column"] {{ display: flex !important; flex-direction: column !important; justify-content: center !important; padding: 0 !important; margin: 0 !important; }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child,
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child {{ align-items: flex-end !important; }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] div.stElementContainer,
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] div.stButton {{ display: flex !important; align-items: center !important; margin: 0 !important; padding: 0 !important; }}
    .sb-footer-box {{ padding: 0 !important; margin: 0 !important; font-size: 11.5px; color: rgba(237, 247, 189, 0.88); line-height: 1.35; display: flex; flex-direction: column; justify-content: center; }}
    .sb-footer-sub {{ display: block; font-size: 10px; color: #85C79A; font-weight: 500; margin-top: 1px; }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
        background: transparent url("{CHROME_REFRESH_ICON_URL}") center/20px 20px no-repeat !important;
        border: none !important; box-shadow: none !important; border-radius: 50% !important;
        width: 32px !important; height: 32px !important; min-height: 32px !important; min-width: 32px !important;
        padding: 0 !important; margin: 0 !important; display: inline-flex !important; align-items: center !important; justify-content: center !important;
        color: transparent !important; transition: transform 0.35s ease, background-color 0.2s ease !important;
    }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover,
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:hover {{ background-color: rgba(255, 255, 255, 0.14) !important; transform: rotate(180deg); }}

    /* Banner Overview & Divider */
    .overview-banner-box {{ width: 100%; margin-bottom: 10px; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 6px rgba(74,20,20,0.14); line-height: 0; }}
    .overview-banner-box img {{ width: 100%; height: 180px; display: block; object-fit: cover; object-position: 50% 22%; }}
    .sc-row-divider {{ height: 1px; width: 100%; border: none; background: linear-gradient(90deg, transparent 0%, #B8C2CC 15%, #B8C2CC 85%, transparent 100%); box-shadow: 0 2px 5px rgba(74,20,20,0.16); margin: 8px 0 14px 0; }}

    /* Top Summary Strip */
    .ov-summary-grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; height: 100%; align-items: stretch; }}
    .ov-sum-card {{ background: #FFFFFF; border-radius: 9px; padding: 8px 10px; text-align: center; display: flex; flex-direction: column; justify-content: center; min-height: 70px; font-family: 'Segoe UI', Arial, sans-serif; }}
    .ov-sum-lbl {{ font-size: 9.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.35px; line-height: 1.15; }}
    .ov-sum-val {{ font-size: 16px; font-weight: 900; margin-top: 4px; font-variant-numeric: tabular-nums; line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .ov-sum-po {{ border: 1.5px solid #111111; border-top: 3.5px solid #111111; color: #111111; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.32); }}
    .ov-sum-sqft {{ border: 1.5px solid #111111; border-top: 3.5px solid #111111; color: #111111; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.32); }}
    .ov-sum-minor {{ border: 1.5px solid #C9A21A; border-top: 3.5px solid #C9A21A; color: #6E5200; background: linear-gradient(180deg, #FFFDF2 0%, #FCF3C7 100%); box-shadow: 0 4px 12px rgba(201, 162, 26, 0.38); }}
    .ov-sum-major {{ border: 1.5px solid #D97724; border-top: 3.5px solid #D97724; color: #7C350B; background: linear-gradient(180deg, #FFF7F0 0%, #FDE0C4 100%); box-shadow: 0 4px 12px rgba(217, 119, 36, 0.38); }}
    .ov-sum-critical {{ border: 1.5px solid #C93B3B; border-top: 3.5px solid #C93B3B; color: #7A1C1C; background: linear-gradient(180deg, #FFF5F5 0%, #FAD4D4 100%); box-shadow: 0 4px 12px rgba(201, 59, 59, 0.38); }}

    /* EXPANDER GRAFIK */
    div[data-testid="stExpander"] {{
        border: 1.5px solid #4E8D9C !important; border-radius: 12px !important;
        background: #FFFFFF !important; box-shadow: 0 2px 8px rgba(18, 52, 88, 0.06) !important; overflow: hidden !important;
    }}
    div[data-testid="stExpander"] details > summary {{
        background: #FFFFFF !important; color: #123458 !important; padding: 11px 16px !important;
        border-radius: 10px !important; font-weight: 800 !important; font-size: 13px !important;
        transition: background-color 0.2s ease, color 0.2s ease !important;
    }}
    div[data-testid="stExpander"] details > summary:hover {{ background: #EEF5F7 !important; color: #123458 !important; }}
    div[data-testid="stExpander"] details[open] > summary {{ background: #F4F9FA !important; border-bottom: 1px solid #D5E4E8 !important; border-radius: 10px 10px 0 0 !important; }}
    div[data-testid="stExpander"] details > summary svg {{ width: 20px !important; height: 20px !important; color: #4E8D9C !important; fill: #4E8D9C !important; stroke: #4E8D9C !important; transition: transform 0.22s ease !important; }}
    div[data-testid="stExpander"] details > summary:hover svg {{ color: #123458 !important; fill: #123458 !important; }}
    div[data-testid="stExpanderDetails"] {{ padding: 12px 14px 10px 14px !important; background: #FFFFFF !important; }}

    /* TOMBOL PILL RAPAT */
    div.st-key-hf_status_bar [data-testid="stHorizontalBlock"] {{ display: flex !important; align-items: center !important; gap: 0.28rem !important; flex-wrap: nowrap !important; }}
    div.st-key-hf_status_bar [data-testid="stColumn"] {{ width: auto !important; flex: 0 0 auto !important; min-width: fit-content !important; }}
    div.st-key-hf_status_bar [data-testid="stColumn"]:last-child {{ margin-left: auto !important; flex: 1 1 auto !important; display: flex !important; justify-content: flex-end !important; }}
    div[class*="st-key-btn_tls_"] button {{ border-radius: 999px !important; padding: 0 11px !important; min-height: 24px !important; height: 24px !important; font-size: 10.6px !important; font-weight: 800 !important; letter-spacing: 0.2px !important; line-height: 1 !important; border: 1.5px solid transparent !important; transition: all 0.16s ease !important; width: auto !important; }}
    div[class*="st-key-btn_tls_"] button p {{ font-size: 10.6px !important; font-weight: 800 !important; margin: 0 !important; line-height: 1 !important; }}
    div[class*="st-key-btn_tls_hijau_off"] button {{ background: #E6F4EC !important; border-color: #9AD0B0 !important; color: #1E6B40 !important; }}
    div[class*="st-key-btn_tls_hijau_off"] button p {{ color: #1E6B40 !important; }}
    div[class*="st-key-btn_tls_hijau_on"] button {{ background: #2E8B57 !important; border-color: #1E6B40 !important; color: #FFFFFF !important; box-shadow: 0 2px 7px rgba(46, 139, 87, 0.45) !important; }}
    div[class*="st-key-btn_tls_hijau_on"] button p {{ color: #FFFFFF !important; }}
    div[class*="st-key-btn_tls_orange_off"] button {{ background: #FFF0E0 !important; border-color: #F0BE8A !important; color: #A8530A !important; }}
    div[class*="st-key-btn_tls_orange_off"] button p {{ color: #A8530A !important; }}
    div[class*="st-key-btn_tls_orange_on"] button {{ background: #D97724 !important; border-color: #B35A0F !important; color: #FFFFFF !important; box-shadow: 0 2px 7px rgba(217, 119, 36, 0.45) !important; }}
    div[class*="st-key-btn_tls_orange_on"] button p {{ color: #FFFFFF !important; }}
    div[class*="st-key-btn_tls_merah_off"] button {{ background: #FDE8E8 !important; border-color: #E8A6A6 !important; color: #A62626 !important; }}
    div[class*="st-key-btn_tls_merah_off"] button p {{ color: #A62626 !important; }}
    div[class*="st-key-btn_tls_merah_on"] button {{ background: #C93B3B !important; border-color: #9E2626 !important; color: #FFFFFF !important; box-shadow: 0 2px 7px rgba(201, 59, 59, 0.45) !important; }}
    div[class*="st-key-btn_tls_merah_on"] button p {{ color: #FFFFFF !important; }}

    /* BADGE DEFECT >= 5%, DOWNGRADE & UPGRADE */
    .hf-defect-alert-wrap {{ display: flex; flex-wrap: wrap; justify-content: flex-end; align-items: center; gap: 5px; }}
    .hf-defect-pill {{ display: inline-flex; align-items: center; height: 24px; padding: 0 10px; border-radius: 999px; background: #7A1C1C; color: #FFFFFF; font-size: 10.3px; font-weight: 800; white-space: nowrap; cursor: default; user-select: none; letter-spacing: 0.2px; box-shadow: 0 1px 4px rgba(122, 28, 28, 0.28); }}
    .hf-downgrade-pill {{ background: #123458 !important; color: #EDF7BD !important; box-shadow: 0 1px 4px rgba(18, 52, 88, 0.28) !important; }}
    .hf-upgrade-pill {{ background: #2E7D57 !important; color: #FFFFFF !important; box-shadow: 0 1px 4px rgba(46, 125, 87, 0.28) !important; }}

    /* Header & Badge Avg untuk 19 Line Chart */
    .hf-chart-hdr {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; background: #F4F8FA; border: 1px solid #D5E1E8; border-left: 4px solid #123458; border-radius: 7px; padding: 6px 10px; margin-bottom: 6px; font-family: 'Segoe UI', Arial, sans-serif; }}
    .hf-chart-title {{ font-size: 12px; font-weight: 800; color: #123458; letter-spacing: 0.25px; }}
    .hf-chart-badge {{ display: inline-flex; align-items: center; gap: 4px; font-size: 11px; font-weight: 900; padding: 2.5px 9px; border-radius: 999px; color: #FFFFFF; font-variant-numeric: tabular-nums; white-space: nowrap; }}

    /* Indikator Kotak Kecil Membulat untuk Kolom TLS */
    .tls-sq {{ display: inline-block; width: 18px; height: 18px; border-radius: 5px; vertical-align: middle; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.12); }}
    .tls-sq-green {{ background: #2E8B57; }}
    .tls-sq-orange {{ background: #D97724; }}
    .tls-sq-red {{ background: #C93B3B; }}

    /* Mini Scorecard Strip di atas Tabel 1 (Traceability PO) */
    .trace-kpi-grid {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 8px; margin: 8px 0 12px 0; font-family: 'Segoe UI', Arial, sans-serif; }}
    .trace-kpi-card {{ background: #FFFFFF; border: 1.5px solid #4E8D9C; border-top: 4px solid #123458; border-radius: 8px; padding: 9px 10px; text-align: center; display: flex; flex-direction: column; justify-content: center; min-height: 60px; box-shadow: 0 2px 6px rgba(18, 52, 88, 0.10); }}
    .trace-kpi-lbl {{ font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.35px; color: #123458; margin-bottom: 3px; line-height: 1.15; }}
    .trace-kpi-val {{ font-size: 15.5px; font-weight: 900; color: #123458; font-variant-numeric: tabular-nums; line-height: 1.2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .trace-kpi-hijau {{ background: linear-gradient(180deg, #F3FBF6 0%, #D9F2E1 100%); border-color: #85C79A; border-top-color: #2E8B57; }}
    .trace-kpi-hijau .trace-kpi-lbl, .trace-kpi-hijau .trace-kpi-val {{ color: #1B4D2E; }}
    .trace-kpi-orange {{ background: linear-gradient(180deg, #FFF8F0 0%, #FDE3C7 100%); border-color: #EBB682; border-top-color: #D97724; }}
    .trace-kpi-orange .trace-kpi-lbl, .trace-kpi-orange .trace-kpi-val {{ color: #7C350B; }}
    .trace-kpi-merah {{ background: linear-gradient(180deg, #FFF5F5 0%, #FAD4D4 100%); border-color: #E5A0A0; border-top-color: #C93B3B; }}
    .trace-kpi-merah .trace-kpi-lbl, .trace-kpi-merah .trace-kpi-val {{ color: #7A1C1C; }}
    .trace-kpi-susut {{ background: linear-gradient(180deg, #FDFEF6 0%, #EDF7BD 100%); border-color: #85C79A; border-top-color: #123458; }}
    @media (max-width: 900px) {{ .trace-kpi-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}

    /* Scorecard Persentase & Sqft Defect (22 Defect) */
    .defect-kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(128px, 1fr)); gap: 8px; margin: 8px 0 14px 0; font-family: 'Segoe UI', Arial, sans-serif; }}
    .defect-kpi-card {{ background: #FFFFFF; border: 1.5px solid #DCE2E6; border-top: 3.5px solid #4E8D9C; border-radius: 8px; padding: 9px 8px 8px 8px; text-align: center; display: flex; flex-direction: column; justify-content: center; min-height: 76px; box-shadow: 0 2px 5px rgba(18, 52, 88, 0.08); }}
    .defect-kpi-lbl {{ font-size: 9.8px; font-weight: 800; color: #123458; line-height: 1.2; margin-bottom: 4px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
    .defect-kpi-pct {{ font-size: 18px; font-weight: 900; color: #123458; font-variant-numeric: tabular-nums; line-height: 1.15; }}
    .defect-kpi-sf {{ font-size: 10px; font-weight: 600; color: #5C6B73; margin-top: 3px; font-variant-numeric: tabular-nums; }}
    .defect-kpi-alert {{ background: linear-gradient(180deg, #FFF7F7 0%, #FBE4E4 100%); border-color: #E6A8A8; border-top-color: #C95B5B; }}
    .defect-kpi-alert .defect-kpi-lbl {{ color: #8A2C2C; }}
    .defect-kpi-alert .defect-kpi-pct {{ color: #A63232; }}
    .defect-kpi-alert .defect-kpi-sf {{ color: #9B5252; }}

    /* =====================================================================
       ROUTING SCORECARD TERPISAH (TC -> SHAVING RETANNING -> RETANNING -> HANGING)
       ===================================================================== */
    .route-po-list {{
        display: flex;
        flex-direction: column;
        gap: 14px;
        margin: 6px 0 18px 0;
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    .route-po-group {{
        background: #F9FCFD;
        border: 1px solid #D5E4EA;
        border-radius: 12px;
        padding: 10px 12px 12px 12px;
        box-shadow: 0 2px 8px rgba(18, 52, 88, 0.05);
    }}
    .route-po-hdr {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 10px;
        padding-bottom: 6px;
        border-bottom: 1px solid #DCE8EC;
    }}
    .route-po-hdr-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .route-po-pill {{
        background: #123458;
        color: #EDF7BD;
        font-size: 11px;
        font-weight: 900;
        padding: 2.5px 10px;
        border-radius: 999px;
        letter-spacing: 0.3px;
        white-space: nowrap;
    }}
    .route-po-sub {{ font-size: 11px; font-weight: 700; color: #4E6882; }}
    .route-legend {{ display: flex; align-items: center; gap: 10px; font-size: 9.5px; font-weight: 700; color: #5C6F7E; }}
    .route-leg-item {{ display: inline-flex; align-items: center; gap: 4px; }}
    .route-leg-line-on {{ width: 16px; height: 3px; background: #4E8D9C; border-radius: 2px; display: inline-block; }}
    .route-leg-line-off {{ width: 16px; height: 0; border-top: 2px dashed #A0B2BE; display: inline-block; }}

    .route-row {{
        display: flex;
        flex-wrap: wrap;
        align-items: flex-start;
        gap: 8px 0;
    }}
    .route-stage-card {{
        flex: 1 1 220px;
        max-width: 340px;
        min-width: 205px;
        background: #FFFFFF;
        border: 1.5px solid #D1DFE7;
        border-top: 4px solid #123458;
        border-radius: 10px;
        padding: 9px 10px;
        box-shadow: 0 3px 10px rgba(18, 52, 88, 0.08);
        display: flex;
        flex-direction: column;
        gap: 7px;
    }}
    .route-card-tc {{ border-top-color: #85C79A; border-color: #CDE6D5; }}
    .route-card-shav {{ border-top-color: #C97A1A; border-color: #EED4B1; }}
    .route-card-ret {{ border-top-color: #123458; }}
    .route-card-hang {{ border-top-color: #4E8D9C; border-color: #C4DFDA; }}

    .route-card-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        padding-bottom: 5px;
        border-bottom: 1.5px solid #E5EEF2;
    }}
    .route-stage-badge {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        font-size: 9.8px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.35px;
        padding: 2.5px 8px;
        border-radius: 5px;
    }}
    .route-badge-tc {{ background: #EDF7BD; color: #123458; border: 1px solid #85C79A; }}
    .route-badge-shav {{ background: #FFF2E0; color: #8A4B08; border: 1px solid #E5B87B; }}
    .route-badge-ret {{ background: #123458; color: #EDF7BD; }}
    .route-badge-hang {{ background: #4E8D9C; color: #FFFFFF; }}
    .route-cnt-chip {{
        font-size: 9.5px;
        font-weight: 800;
        color: #4E6882;
        background: #EEF4F7;
        padding: 1.5px 7px;
        border-radius: 999px;
        white-space: nowrap;
    }}

    .route-tc-wrap {{
        max-height: 175px;
        overflow-y: auto;
        border: 1px solid #D7E8B6;
        border-radius: 6px;
        background: #FFFFFF;
    }}
    .route-shav-wrap {{
        max-height: 175px;
        overflow-y: auto;
        border: 1px solid #EED4B1;
        border-radius: 6px;
        background: #FFFFFF;
    }}
    table.route-tc-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 10px;
        line-height: 1.25;
        font-variant-numeric: tabular-nums;
    }}
    table.route-tc-table thead th {{
        position: sticky;
        top: 0;
        z-index: 1;
        background: #EDF7BD;
        color: #123458;
        font-weight: 800;
        font-size: 8.8px;
        text-transform: uppercase;
        padding: 4px 5px;
        border-bottom: 1.5px solid #85C79A;
        text-align: center;
        white-space: nowrap;
    }}
    table.route-shav-table thead th {{
        background: #FFF2E0;
        color: #7C350B;
        border-bottom: 1.5px solid #E5B87B;
    }}
    table.route-tc-table tbody td {{
        padding: 4px 5px;
        border-bottom: 1px solid #EDF3E4;
        color: #123458;
        font-weight: 700;
        text-align: center;
        white-space: nowrap;
    }}
    table.route-shav-table tbody td {{
        border-bottom: 1px solid #F7EBDA;
        color: #4A2807;
    }}
    table.route-tc-table tbody td:first-child {{
        text-align: left;
        font-weight: 800;
    }}
    table.route-tc-table tbody tr:nth-child(even) td {{
        background: #F9FCF4;
    }}
    table.route-shav-table tbody tr:nth-child(even) td {{
        background: #FFFAF3;
    }}
    .route-susut-pill {{
        display: inline-block;
        background: #EDF7BD;
        border: 1px solid #85C79A;
        color: #123458;
        padding: 1px 6px;
        border-radius: 999px;
        font-size: 9.5px;
        font-weight: 800;
    }}
    .route-shav-pill {{
        display: inline-block;
        background: #FFF2E0;
        border: 1px solid #E5B87B;
        color: #7C350B;
        padding: 1px 6px;
        border-radius: 999px;
        font-size: 9.5px;
        font-weight: 800;
    }}
    /* BUBBLE WARNA-WARNI SHAVING RETANNING */
    .route-shav-box {{
        background: #FFFDF9;
        border: 1px solid #EED8BC;
        border-left: 3px solid #C97A1A;
        border-radius: 7px;
        overflow: hidden;
        display: flex;
        flex-direction: column;
    }}
    .route-shav-sub {{
        background: linear-gradient(90deg, #FDF1DF 0%, #FFF8EE 100%);
        border-bottom: 1px solid #EED8BC;
        padding: 4px 8px;
        font-size: 9px;
        font-weight: 800;
        color: #8A4B08;
        text-transform: uppercase;
        letter-spacing: 0.35px;
        display: flex;
        align-items: center;
    }}
    .route-shav-bubble {{
        display: inline-flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 5px 11px;
        border-radius: 999px;
        border: 1.5px solid #4E8D9C;
        box-shadow: 0 2px 5px rgba(18, 52, 88, 0.08);
        line-height: 1.2;
        transition: transform 0.15s ease;
    }}
    .route-shav-bubble:hover {{
        transform: translateY(-1px);
    }}
    .route-shav-b-top {{
        display: flex;
        align-items: center;
        gap: 5px;
        white-space: nowrap;
    }}
    .route-shav-b-lbl {{
        font-size: 9.8px;
        font-weight: 800;
    }}
    .route-shav-b-pct {{
        font-size: 9.2px;
        font-weight: 900;
        color: #FFFFFF;
        padding: 1px 6px;
        border-radius: 999px;
        font-variant-numeric: tabular-nums;
    }}
    .route-shav-b-val {{
        font-size: 8.8px;
        font-weight: 700;
        opacity: 0.85;
        margin-top: 1px;
        font-variant-numeric: tabular-nums;
    }}

/* SUB-BOX DEFECT / CATATAN SHAVING (AO:AQ & AT:AU) */
    .route-shav-def-box {{
        background: #FFFDF9;
        border: 1px solid #EED8BC;
        border-left: 3px solid #C04A36;
        border-radius: 7px;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        margin-top: 2px;
    }}
    /* SUB-BOX DEFECT / CATATAN SHAVING (AO:AQ & AT:AU) */
    details.route-shav-def-box {{
        background: #FFFDF9;
        border: 1px solid #EED8BC;
        border-left: 3px solid #C04A36;
        border-radius: 7px;
        overflow: hidden;
        margin-top: 2px;
    }}
    details.route-shav-def-box > summary.route-shav-def-sub {{
        list-style: none;
        cursor: pointer;
        user-select: none;
        background: linear-gradient(90deg, #FBEAE6 0%, #FFF5F3 100%);
        padding: 5px 8px;
        font-size: 9px;
        font-weight: 800;
        color: #8A2C1D;
        text-transform: uppercase;
        letter-spacing: 0.35px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}
    details.route-shav-def-box > summary.route-shav-def-sub::-webkit-details-marker {{
        display: none;
    }}
    details.route-shav-def-box[open] > summary.route-shav-def-sub {{
        border-bottom: 1px solid #EBC6BE;
    }}
    .route-shav-def-arrow {{
        display: inline-block;
        transition: transform 0.18s ease;
        font-size: 11px;
        line-height: 1;
    }}
    details.route-shav-def-box[open] .route-shav-def-arrow {{
        transform: rotate(180deg);
    }}
    .route-shav-def-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 5px;
        padding: 7px;
    }}
    .route-shav-def-item {{
        background: #FFFFFF;
        border: 1px solid rgba(0, 0, 0, 0.28);
        border-radius: 6px;
        padding: 5px 6px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        line-height: 1.25;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }}
    .route-shav-def-lbl {{
        font-size: 8.6px;
        font-weight: 800;
        color: #4A2807;
        margin-bottom: 2px;
    }}
    .route-shav-def-mid {{
        display: flex;
        align-items: center;
        gap: 4px;
        font-variant-numeric: tabular-nums;
    }}
    .route-shav-def-val {{
        font-size: 9.8px;
        font-weight: 900;
        color: #123458;
    }}
    .route-shav-def-pct {{
        font-size: 8.8px;
        font-weight: 800;
        color: #FFFFFF;
        background: #C04A36;
        padding: 1px 5px;
        border-radius: 999px;
    }}
    }}
    .route-shav-def-item {{
        background: #FFFFFF;
        border: 1px solid #EED8BC;
        border-radius: 6px;
        padding: 4px 6px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        line-height: 1.2;
    }}
    .route-shav-def-lbl {{
        font-size: 8.6px;
        font-weight: 800;
        color: #4A2807;
        margin-bottom: 2px;
    }}
    .route-shav-def-mid {{
        display: flex;
        align-items: center;
        gap: 4px;
        font-variant-numeric: tabular-nums;
    }}
    .route-shav-def-val {{
        font-size: 9.8px;
        font-weight: 900;
        color: #123458;
    }}
    .route-shav-def-pct {{
        font-size: 8.8px;
        font-weight: 800;
        color: #FFFFFF;
        background: #C04A36;
        padding: 1px 5px;
        border-radius: 999px;
    }}
    /* Garis Routing / Panah Penghubung Antar Kartu */
    .route-connector {{
        flex: 0 0 28px;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 0 2px;
    }}
    .route-conn-line {{
        position: relative;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #123458 0%, #4E8D9C 100%);
        border-radius: 2px;
    }}
    .route-conn-line::before {{
        content: "";
        position: absolute;
        left: -3px;
        top: 50%;
        transform: translateY(-50%);
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #123458;
    }}
    .route-conn-line::after {{
        content: "";
        position: absolute;
        right: -2px;
        top: 50%;
        transform: translateY(-50%);
        border-top: 5.5px solid transparent;
        border-bottom: 5.5px solid transparent;
        border-left: 8px solid #4E8D9C;
    }}
    .route-conn-line.is-empty {{
        background: none;
        height: 0;
        border-top: 2.5px dashed #A0B2BE;
    }}
    .route-conn-line.is-empty::before {{ background: #A0B2BE; }}
    .route-conn-line.is-empty::after {{ border-left-color: #A0B2BE; }}

    @media (max-width: 720px) {{
        .route-row {{ flex-direction: column; }}
        .route-stage-card {{ max-width: 100%; flex: 1 1 auto; }}
        .route-connector {{ flex: 0 0 26px; transform: rotate(90deg); }}
    }}

    .route-batch-box {{
        background: #F6F9FC;
        border: 1px solid #DDE7F0;
        border-left: 3px solid #123458;
        border-radius: 6px;
        padding: 6px 7px;
        display: flex;
        flex-direction: column;
        gap: 5px;
    }}
    .route-batch-hang {{
        background: #F4FAF8;
        border-color: #CEE4DF;
        border-left-color: #85C79A;
    }}
    .route-batch-idx {{
        font-size: 8.8px;
        font-weight: 800;
        text-transform: uppercase;
        color: #4E8D9C;
        letter-spacing: 0.3px;
    }}
    .route-mgrid-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4.5px; }}
    .route-mgrid-3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4.5px; }}
    .route-mbox {{
        background: #FFFFFF;
        border: 1px solid #DCE5EE;
        border-radius: 5px;
        padding: 4px 5px;
        text-align: center;
    }}
    .route-mbox-wide {{ grid-column: 1 / -1; background: #EDF3F9; border-color: #C3D3E3; }}
    .route-mbox-hang {{ border-color: #CDE3DE; }}
    .route-mbox-lead {{
        grid-column: 1 / -1;
        background: linear-gradient(90deg, #EDF7BD 0%, #DFF2E6 100%);
        border: 1.5px solid #85C79A;
    }}
    .route-mlbl {{
        font-size: 8px;
        font-weight: 800;
        text-transform: uppercase;
        color: #4E6882;
        letter-spacing: 0.2px;
        margin-bottom: 1px;
        line-height: 1.15;
    }}
    .route-mlbl-hang {{ color: #2D6E6E; }}
    .route-mval {{
        font-size: 11px;
        font-weight: 900;
        color: #123458;
        font-variant-numeric: tabular-nums;
        word-break: break-word;
        line-height: 1.2;
    }}
    .route-mval-hang {{ color: #16484A; }}
    .route-mval-lead {{ color: #123458; font-size: 12px; }}
    .route-empty-pane {{
        border: 1px dashed #B8C9D4;
        border-radius: 6px;
        padding: 16px 8px;
        text-align: center;
        color: #607687;
        font-size: 10.5px;
        font-weight: 700;
        margin: auto 0;
        background: rgba(255, 255, 255, 0.7);
    }}

    /* Scorecard TLS */
    .sc-tls-card {{ border-radius: 10px; padding: 12px 14px 10px 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1.5px solid #DCE2E6; border-top-width: 4px; margin: 6px 0 10px 0; font-family: 'Segoe UI', Arial, sans-serif; }}
    .sc-tls-card.lvl-critical {{ background: linear-gradient(145deg, #FFF 0%, #FFF2F2 55%, #F8D0D0 100%); border-color: #E5A0A0; border-top-color: #C93B3B; color: #7A1C1C; }}
    .sc-tls-card.lvl-critical .sc-tls-badge {{ background: #C93B3B; color: #FFF; }}
    .sc-tls-card.lvl-critical .sc-tls-header {{ border-bottom-color: rgba(201,59,59,0.22); }}
    .sc-tls-card.lvl-critical .sc-tls-metric-box, .sc-tls-card.lvl-critical .sc-tls-pill {{ background: rgba(255,255,255,0.72); border: 1px solid rgba(201,59,59,0.16); }}
    .sc-tls-card.lvl-major {{ background: linear-gradient(145deg, #FFF 0%, #FFF6EE 55%, #FBD9B8 100%); border-color: #EBB682; border-top-color: #D97724; color: #7C350B; }}
    .sc-tls-card.lvl-major .sc-tls-badge {{ background: #D97724; color: #FFF; }}
    .sc-tls-card.lvl-major .sc-tls-header {{ border-bottom-color: rgba(217,119,36,0.22); }}
    .sc-tls-card.lvl-major .sc-tls-metric-box, .sc-tls-card.lvl-major .sc-tls-pill {{ background: rgba(255,255,255,0.72); border: 1px solid rgba(217,119,36,0.16); }}
    .sc-tls-card.lvl-minor {{ background: linear-gradient(145deg, #FFF 0%, #FFFDF0 55%, #F9ECAD 100%); border-color: #E5CE6E; border-top-color: #C9A21A; color: #5C4600; }}
    .sc-tls-card.lvl-minor .sc-tls-badge {{ background: #C9A21A; color: #FFF; }}
    .sc-tls-card.lvl-minor .sc-tls-header {{ border-bottom-color: rgba(201,162,26,0.24); }}
    .sc-tls-card.lvl-minor .sc-tls-metric-box, .sc-tls-card.lvl-minor .sc-tls-pill {{ background: rgba(255,255,255,0.75); border: 1px solid rgba(201,162,26,0.18); }}
    .sc-tls-card.lvl-safe {{ background: linear-gradient(145deg, #FFF 0%, #F1FAF4 55%, #C9E8D3 100%); border-color: #93C9A5; border-top-color: #2E8B57; color: #1B4D2E; }}
    .sc-tls-card.lvl-safe .sc-tls-badge {{ background: #2E8B57; color: #FFF; }}
    .sc-tls-card.lvl-safe .sc-tls-header {{ border-bottom-color: rgba(46,139,87,0.22); }}
    .sc-tls-card.lvl-safe .sc-tls-metric-box, .sc-tls-card.lvl-safe .sc-tls-pill {{ background: rgba(255,255,255,0.75); border: 1px solid rgba(46,139,87,0.16); }}
    .sc-tls-header {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; border-bottom: 1.5px solid rgba(0,0,0,0.12); padding-bottom: 6px; margin-bottom: 10px; }}
    .sc-tls-title {{ font-size: 12px; font-weight: 900; text-transform: uppercase; letter-spacing: 0.3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .sc-tls-badge {{ font-size: 8.8px; font-weight: 800; padding: 2.5px 7px; border-radius: 12px; text-transform: uppercase; white-space: nowrap; flex-shrink: 0; }}
    .sc-tls-metrics {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; text-align: center; margin-bottom: 10px; }}
    .sc-tls-metric-box {{ border-radius: 7px; padding: 7px 6px; }}
    .sc-tls-metric-lbl {{ font-size: 10px; font-weight: 700; text-transform: uppercase; opacity: 0.85; }}
    .sc-tls-metric-val {{ font-size: 18px; font-weight: 900; margin-top: 2px; font-variant-numeric: tabular-nums; }}
    .sc-tls-divider {{ font-size: 10px; font-weight: 800; text-transform: uppercase; opacity: 0.85; margin-bottom: 5px; text-align: center; }}
    .sc-tls-counts {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; text-align: center; }}
    .sc-tls-pill {{ border-radius: 6px; padding: 5px 4px; font-size: 10px; font-weight: 700; line-height: 1.25; }}
    .sc-tls-pill b {{ display: block; font-size: 15px; font-weight: 900; }}

    details.sc-tls-details {{ margin-top: 8px; border-top: 1px dashed rgba(0,0,0,0.16); padding-top: 6px; }}
    details.sc-tls-details summary {{ list-style: none; cursor: pointer; display: flex; align-items: center; justify-content: flex-end; gap: 4px; font-size: 10px; font-weight: 700; opacity: 0.9; user-select: none; padding: 2px; }}
    details.sc-tls-details summary::-webkit-details-marker {{ display: none; }}
    details.sc-tls-details summary:hover {{ text-decoration: underline; }}
    details.sc-tls-details .sc-tls-arrow {{ display: inline-block; transition: transform 0.2s ease; }}
    details.sc-tls-details[open] .sc-tls-arrow {{ transform: rotate(180deg); }}
    .sc-tls-inline-wrap {{ margin-top: 6px; max-height: 220px; overflow: auto; background: rgba(255,255,255,0.88); border: 1px solid rgba(0,0,0,0.12); border-radius: 6px; padding: 4px; }}
    table.tls-inline-table {{ width: 100%; border-collapse: collapse; font-size: 9.8px; line-height: 1.25; }}
    table.tls-inline-table th {{ background: #4A1414; color: #F8FCAC; padding: 4px; border: 1px solid #4A1414; text-align: center; font-weight: 800; white-space: nowrap; }}
    table.tls-inline-table td {{ padding: 4px; border: 1px solid #DCE2E6; text-align: center; color: #2B1111; }}
    .sc-tls-safe-note {{ font-size: 10px; font-weight: 700; text-align: center; color: #1B4D2E; padding: 6px 4px; }}
    .badge-tls-critical {{ background: #C93B3B; color: #FFF; font-weight: 800; padding: 2px 7px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}
    .badge-tls-major {{ background: #D97724; color: #FFF; font-weight: 800; padding: 2px 7px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}
    .badge-tls-minor {{ background: #F4D03F; color: #3E2723; font-weight: 800; padding: 2px 7px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}
    .badge-tls-green {{ background: #2E8B57; color: #FFF; font-weight: 800; padding: 2px 8px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}
    .badge-tls-orange {{ background: #D97724; color: #FFF; font-weight: 800; padding: 2px 8px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}
    .badge-tls-red {{ background: #C93B3B; color: #FFF; font-weight: 800; padding: 2px 8px; border-radius: 8px; font-size: 9.5px; white-space: nowrap; display: inline-block; }}

    /* Tabel TLS & Traceability + Freeze HANYA Kolom No PO */
    .hist-table-wrap {{ width: 100%; max-height: 620px; overflow: auto; -webkit-overflow-scrolling: touch; border: 1.5px solid #123458; border-radius: 8px; background: #FFFFFF; box-shadow: 0 2px 8px rgba(18, 52, 88, 0.12); }}
    .hist-table-wrap-10 {{ width: 100%; max-height: 335px; overflow: auto; -webkit-overflow-scrolling: touch; border: 1.5px solid #123458; border-radius: 8px; background: #FFFFFF; box-shadow: 0 2px 8px rgba(18, 52, 88, 0.12); }}
    table.hist-tls-table {{ width: max-content; min-width: 100%; border-collapse: separate; border-spacing: 0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 11.5px; line-height: 1.3; }}
    table.hist-tls-table thead th {{ position: sticky; top: 0; z-index: 3; background: #123458; color: #EDF7BD; font-weight: 800; padding: 8px 9px; border-right: 1px solid #1F4975; border-bottom: 1.5px solid #1F4975; text-align: center; white-space: nowrap; text-transform: uppercase; font-size: 10.5px; letter-spacing: 0.25px; }}
    table.hist-tls-table tbody td {{ padding: 5px 8px; border-right: 1px solid #DCE2E6; border-bottom: 1px solid #DCE2E6; color: #1F2933; vertical-align: middle; background: #FFFFFF; }}
    table.hist-tls-table tbody tr:nth-child(even) td {{ background: #F7FAFC; }}
    table.hist-tls-table tbody tr:hover td {{ background: #EDF7BD; }}
    table.hist-tls-compact {{ font-size: 10.6px; line-height: 1.22; }}
    table.hist-tls-compact thead th {{ padding: 6px 7px; font-size: 9.8px; }}
    table.hist-tls-compact tbody td {{ padding: 4px 6px; }}

    table.hist-tls-table th.hist-sticky-1,
    table.hist-tls-table td.hist-sticky-1 {{
        position: sticky; left: 0; width: 118px; min-width: 118px; max-width: 118px;
        z-index: 2; white-space: nowrap; text-align: center; font-weight: 700;
        box-shadow: 3px 0 6px -2px rgba(18, 52, 88, 0.22);
    }}
    table.hist-tls-table thead th.hist-sticky-1 {{ z-index: 5; background: #123458; }}
    table.hist-tls-table th.hf-col-warna,
    table.hist-tls-table td.hf-col-warna {{ min-width: 215px; max-width: 255px; text-align: left; }}
    .hf-col-tight {{ white-space: nowrap; text-align: center; width: 1%; padding-left: 7px !important; padding-right: 7px !important; }}
    .hf-num-center {{ white-space: nowrap; text-align: center; font-variant-numeric: tabular-nums; font-weight: 600; }}
    .hist-nowrap {{ white-space: nowrap; text-align: center; }}
    .hist-num {{ white-space: nowrap; text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }}
    .hist-left {{ text-align: left; min-width: 135px; }}

    .trace-section-title {{ font-size: 12.5px; font-weight: 800; color: #123458; border-left: 4px solid #4E8D9C; padding: 4px 10px; margin: 10px 0 6px 0; background: linear-gradient(90deg, rgba(237,247,189,0.6) 0%, transparent 100%); border-radius: 0 6px 6px 0; }}
    .trace-empty-banner {{ background: #F7FAFC; border: 1px dashed #9FB3C8; color: #486581; font-weight: 700; font-size: 12px; padding: 10px 14px; border-radius: 8px; text-align: center; }}

    .t2-chip-panel {{ background: linear-gradient(135deg, #FFFFFF 0%, #F4F9F9 100%); border: 1.5px solid #4E8D9C; border-radius: 8px; padding: 8px 10px; min-height: 54px; max-height: 220px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; box-shadow: 0 2px 6px rgba(18, 52, 88, 0.08); }}
    .t2-group {{ border-left: 4px solid #123458; border-radius: 0 7px 7px 0; padding: 6px 8px; display: flex; flex-direction: column; gap: 5px; }}
    .t2-group-hdr {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
    .t2-group-badge {{ display: inline-flex; align-items: center; gap: 5px; font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5px; font-weight: 800; padding: 2px 9px; border-radius: 5px; letter-spacing: 0.25px; white-space: nowrap; }}
    .t2-group-cnt {{ font-size: 9.8px; font-weight: 700; color: #486581; white-space: nowrap; }}
    .t2-group-chips {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .t2-chip {{ display: inline-flex; align-items: center; gap: 5px; background: #FFFFFF; color: #123458; font-family: 'Segoe UI', Arial, sans-serif; font-size: 11px; font-weight: 800; padding: 3.5px 10px; border-radius: 999px; border: 1.5px solid #4E8D9C; box-shadow: 0 1px 3px rgba(18, 52, 88, 0.12); letter-spacing: 0.2px; white-space: nowrap; }}
    .t2-chip-dot {{ width: 7px; height: 7px; border-radius: 50%; background: #85C79A; display: inline-block; flex-shrink: 0; }}
    .t2-chip-empty {{ color: #486581; font-size: 12px; font-weight: 700; width: 100%; text-align: center; padding: 8px 0; }}

    .t4-tls-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 10px; margin-top: 6px; font-family: 'Segoe UI', Arial, sans-serif; }}
    .t4-tls-card {{ background: #FFFFFF; border: 1.5px solid #DCE2E6; border-left: 5px solid #4E8D9C; border-radius: 10px; padding: 11px 13px; box-shadow: 0 2px 8px rgba(18, 52, 88, 0.08); display: flex; flex-direction: column; gap: 7px; transition: transform 0.15s ease, box-shadow 0.15s ease; }}
    .t4-tls-card:hover {{ transform: translateY(-2px); box-shadow: 0 5px 14px rgba(18, 52, 88, 0.14); }}
    .t4-card-critical {{ border-left-color: #C93B3B; border-color: #E5A0A0; background: linear-gradient(145deg, #FFFFFF 0%, #FFF5F5 100%); }}
    .t4-card-major {{ border-left-color: #D97724; border-color: #EBB682; background: linear-gradient(145deg, #FFFFFF 0%, #FFF8F0 100%); }}
    .t4-card-minor {{ border-left-color: #C9A21A; border-color: #E5CE6E; background: linear-gradient(145deg, #FFFFFF 0%, #FFFDF2 100%); }}
    .t4-card-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .t4-source-tag {{ font-size: 9.8px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.35px; padding: 2.5px 8px; border-radius: 999px; white-space: nowrap; }}
    .t4-src-ret {{ background: #123458; color: #EDF7BD; }}
    .t4-src-tan {{ background: #4E8D9C; color: #FFFFFF; }}
    .t4-card-section {{ font-size: 13px; font-weight: 900; color: #123458; line-height: 1.25; }}
    .t4-card-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 10.8px; color: #486581; font-weight: 700; }}
    .t4-po-pill {{ background: #EDF7BD; color: #123458; border: 1px solid #85C79A; padding: 1.5px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 800; }}
    .t4-card-remark {{ background: rgba(255, 255, 255, 0.85); border: 1px solid rgba(18, 52, 88, 0.12); border-radius: 7px; padding: 7px 9px; font-size: 11.4px; color: #1F2933; line-height: 1.38; word-break: break-word; }}
    .t4-remark-lbl {{ display: block; font-size: 9.3px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.4px; color: #4E8D9C; margin-bottom: 2px; }}
    .t4-empty-card {{ background: linear-gradient(135deg, #F3FBF6 0%, #FFFFFF 100%); border: 1.5px dashed #85C79A; border-radius: 10px; padding: 14px 16px; text-align: center; color: #1B4D2E; font-size: 12px; font-weight: 700; font-family: 'Segoe UI', Arial, sans-serif; }}

    /* Floating Mascot Chatbot */
    @keyframes mascot-float {{ 0% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} 100% {{ transform: translateY(0); }} }}
    div[data-testid="stPopover"] {{ position: fixed !important; bottom: 65px !important; right: 24px !important; z-index: 9999 !important; width: auto !important; }}
    div[data-testid="stPopover"] > button,
    div[data-testid="stPopover"] > div > button,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"] {{
        {MASCOT_BTN_BG_CSS}
        background-size: contain !important; background-repeat: no-repeat !important; background-position: center !important;
        background-color: transparent !important; border: none !important; box-shadow: none !important;
        width: 85px !important; height: 85px !important; min-width: 85px !important; min-height: 85px !important;
        padding: 0 !important; cursor: pointer !important; position: relative !important; overflow: visible !important;
        filter: drop-shadow(0 6px 12px rgba(74,20,20,0.35)) !important; animation: mascot-float 3s ease-in-out infinite;
    }}
    div[data-testid="stPopover"] > button *,
    div[data-testid="stPopover"] > div > button *,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"] * {{ display: none !important; }}
    div[data-testid="stPopover"] > button::before,
    div[data-testid="stPopover"] > div > button::before,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"]::before {{
        content: "Chat Dombing!"; position: absolute; top: -22px; left: 50%; transform: translateX(-50%);
        background: #4A1414; color: #F8FCAC; font-size: 11px; font-weight: 800; padding: 3px 9px;
        border-radius: 12px; white-space: nowrap; border: 1.5px solid #C94E4E; box-shadow: 0 3px 8px rgba(0,0,0,0.2);
    }}
    div[data-testid="stPopover"] > button:hover,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"]:hover {{ animation: none; transform: scale(1.1) translateY(-4px); }}
    div[data-testid="stPopoverBody"] {{ width: 310px !important; max-width: 92vw !important; border-radius: 12px !important; border: 1.5px solid #4A1414 !important; }}
    .cb-header {{ display: flex; align-items: center; gap: 10px; background: linear-gradient(90deg, #4A1414 0%, #C94E4E 100%); color: #F8FCAC; padding: 8px 12px; border-radius: 8px; font-weight: 800; font-size: 13px; margin-bottom: 8px; }}
    .cb-header-img {{ width: 40px; height: 40px; border-radius: 50%; background: #F8FCAC; border: 2px solid #B7DABB; padding: 2px; object-fit: contain; }}
    .cb-header small {{ display: block; color: #FFF; font-weight: 500; font-size: 10.5px; opacity: 0.9; }}

    /* Banner & Scorecard 1 Page View */
    .dash-banner {{ background: linear-gradient(90deg, #4A1414 0%, #6E2121 65%, #C94E4E 100%); color: #F8FCAC; padding: 10px 16px; border-radius: 8px; border-bottom: 4px solid #B7DABB; margin-bottom: 12px; }}
    .dash-banner-title {{ font-size: 16px; font-weight: 800; margin: 0; }}
    .dash-banner-sub {{ font-size: 11px; color: #FFF; opacity: 0.9; margin-top: 2px; }}
    .sc-main-box {{ background: linear-gradient(135deg, #4A1414 0%, #631C1C 100%); border: 1.5px solid #4A1414; border-left: 6px solid #C94E4E; border-radius: 8px; padding: 10px 14px; text-align: center; }}
    .sc-main-title {{ font-size: 11px; color: #F8FCAC; font-weight: 800; text-transform: uppercase; }}
    .sc-main-val {{ font-size: 22px; color: #FFF; font-weight: 900; margin-top: 2px; font-variant-numeric: tabular-nums; }}
    .sc-main-sub {{ font-size: 10.5px; color: #B7DABB; font-weight: 600; margin-top: 1px; }}
    .sc-stage-box {{ background: #FFF; border: 1.5px solid #4A1414; border-top: 4px solid #4A1414; border-radius: 7px; padding: 7px 10px; margin-bottom: 6px; text-align: center; }}
    .sc-stage-title {{ font-size: 10.5px; color: #C94E4E; font-weight: 900; text-transform: uppercase; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .sc-stage-sqft {{ font-size: 16px; color: #4A1414; font-weight: 900; margin-top: 2px; font-variant-numeric: tabular-nums; }}
    .sc-stage-lot {{ display: inline-block; background: #B7DABB; color: #4A1414; font-size: 10.5px; font-weight: 800; padding: 1px 8px; border-radius: 10px; margin-top: 3px; }}
    .sc-stage-sub {{ font-size: 9.5px; color: #5C3A3A; margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}

    .stage-wrapper {{ width: 100%; overflow: hidden; margin-bottom: 14px; border-radius: 7px; border: 1.5px solid #4A1414; background: #FFF; }}
    table.wip-table {{ width: 100%; table-layout: fixed; border-collapse: collapse; font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.8px; line-height: 1.2; }}
    table.wip-table th, table.wip-table td {{ border: 1px solid #4A1414; padding: 2.5px 3px; overflow: hidden; text-overflow: ellipsis; vertical-align: middle; text-align: center !important; }}
    .hdr-tls {{ background: #C94E4E; color: #FFF; font-weight: 800; font-size: 9px; }}
    .hdr-stage {{ background: #4A1414; color: #F8FCAC; font-weight: 800; font-size: 10.5px; padding: 4px !important; }}
    .hdr-col {{ background: #F8FCAC; color: #4A1414; font-weight: 800; font-size: 9.2px; }}
    .sub-row {{ background: #B7DABB; font-weight: 800; color: #4A1414; }}
    table.wip-table tbody tr:nth-child(even) {{ background: #FDFDF6; }}
    table.wip-table tbody tr:hover {{ background: #F8FCAC; }}
    .tls-minor {{ background: #F4D03F !important; color: #F4D03F !important; }}
    .tls-major {{ background: #E67E22 !important; color: #E67E22 !important; }}
    .tls-critical {{ background: #C94E4E !important; color: #C94E4E !important; }}
    .tls-ok {{ background: #B7DABB !important; color: #B7DABB !important; }}
    .tls-blank {{ background: #FFF !important; color: #FFF !important; }}
    .cell-num {{ font-variant-numeric: tabular-nums; font-weight: 600; color: #4A1414; white-space: nowrap; }}
    .cell-center {{ color: #2B1111; white-space: nowrap; }}
    .cell-wrap {{ color: #2B1111; white-space: normal; word-break: break-word; font-size: 9.2px; }}
    hr {{ border: none; border-top: 2px solid #B7DABB; margin: 0.45rem 0 0.75rem 0; }}

    .stApp div[data-testid="stTabs"] div[data-baseweb="tab-list"], .stApp .stTabs div[role="tablist"] {{ background: linear-gradient(180deg, #424242 0%, #2C2C2C 100%) !important; padding: 6px 10px 0 10px !important; border-radius: 6px !important; gap: 6px !important; }}
    .stApp div[data-testid="stTabs"] [role="tab"], .stApp .stTabs button[data-baseweb="tab"] {{ background: transparent !important; color: #FFF !important; padding: 10px 28px !important; border: none !important; border-radius: 7px 7px 0 0 !important; min-height: 40px !important; }}
    .stApp div[data-testid="stTabs"] [role="tab"] p, .stApp .stTabs button[data-baseweb="tab"] p {{ color: #FFF !important; font-weight: 700 !important; font-size: 13.5px !important; margin: 0 !important; }}
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"], .stApp .stTabs button[data-baseweb="tab"][aria-selected="true"] {{ background: #FFF !important; }}
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p, .stApp .stTabs button[data-baseweb="tab"][aria-selected="true"] p {{ color: #8B1A1A !important; font-weight: 800 !important; }}
    .stApp div[data-baseweb="tab-highlight"], .stApp div[data-baseweb="tab-border"] {{ display: none !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- NAVIGASI SIDEBAR ---
if "active_page" not in st.session_state or st.session_state["active_page"] not in {"Overview WIP", "1 Page View"}:
    st.session_state["active_page"] = "Overview WIP"

PAGES = [
    ("Overview WIP", "Overview WIP"),
    ("1 Page View", "1 Page View"),
]

with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand-wrap">
            <div class="sb-header-title">ASI TANNERY</div>
            <div class="sb-header-sub">WIP &amp; Inventory Monitoring</div>
        </div>
        <div class="sb-nav-label">Menu Navigasi</div>
        """,
        unsafe_allow_html=True,
    )
    for page_key, page_label in PAGES:
        if st.session_state["active_page"] == page_key:
            st.markdown(
                f'<div class="sb-active-card"><span class="sb-active-text">{page_label}</span></div>',
                unsafe_allow_html=True,
            )
        elif st.button(page_label, key=f"nav_{page_key}", type="secondary", use_container_width=True):
            st.session_state["active_page"] = page_key
            st.rerun()

    sb_col_info, sb_col_btn = st.columns([4.2, 1.0], vertical_alignment="center")
    with sb_col_info:
        st.markdown(
            '<div class="sb-footer-box"><b>ASI Tannery WIP Data</b>'
            '<span class="sb-footer-sub">Real-time Google Sheets</span></div>',
            unsafe_allow_html=True,
        )
    with sb_col_btn:
        if st.button(" ", key="btn_refresh_icon", help="Refresh Semua Data", type="primary"):
            st.cache_data.clear()
            st.rerun()

selected_page = st.session_state["active_page"]


# --- HELPER UMUM ---
def parse_num(val) -> float:
    if pd.isna(val):
        return 0.0
    s = str(val).strip()
    if not s or s.startswith("#"):
        return 0.0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) == 2 else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse_int_id(val) -> int:
    if pd.isna(val):
        return 0
    s = str(val).strip()
    if not s or s.startswith("#"):
        return 0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
        try:
            return int(round(float(s)))
        except ValueError:
            return 0
    if "." in s:
        parts = s.split(".")
        if len(parts) == 2 and len(parts[1]) in (1, 2):
            try:
                return int(round(float(s)))
            except ValueError:
                return 0
        s = s.replace(".", "")
        try:
            return int(round(float(s)))
        except ValueError:
            return 0
    if "," in s:
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) in (1, 2):
            try:
                return int(round(float(s.replace(",", "."))))
            except ValueError:
                return 0
        s = s.replace(",", "")
        try:
            return int(round(float(s)))
        except ValueError:
            return 0
    try:
        return int(round(float(s)))
    except ValueError:
        return 0


def parse_pct_value(val: str) -> float:
    s = str(val).strip()
    if not s or s.lower() == "nan" or s.startswith("#") or s == "-":
        return 0.0
    is_pct_sign = "%" in s
    s_clean = s.replace("%", "").strip()
    num = parse_num(s_clean)
    if not is_pct_sign and 0 < abs(num) <= 1:
        num *= 100.0
    return num


def parse_pct_optional(val: str) -> float | None:
    if pd.isna(val):
        return None
    s = str(val).strip()
    if not s or s.lower() == "nan" or s.startswith("#") or s == "-":
        return None
    is_pct_sign = "%" in s
    s_clean = s.replace("%", "").strip()
    if not s_clean:
        return None
    if "," in s_clean and "." in s_clean:
        s_clean = s_clean.replace(".", "").replace(",", ".") if s_clean.rfind(",") > s_clean.rfind(".") else s_clean.replace(",", "")
    elif "," in s_clean:
        s_clean = s_clean.replace(",", ".") if len(s_clean.split(",")[-1]) in (1, 2) else s_clean.replace(",", "")
    try:
        num = float(s_clean)
    except ValueError:
        return None
    if not is_pct_sign and 0 < abs(num) <= 1:
        num *= 100.0
    return num


def parse_datetime_pair(date_str: str, time_str: str) -> tuple[datetime.datetime | None, bool]:
    d_s = str(date_str).strip()
    t_s = str(time_str).strip()
    if not d_s or d_s == "-" or d_s.lower() == "nan":
        return None, False

    parsed_date = None
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d", "%d/%m/%y", "%d-%m-%y"):
        try:
            parsed_date = datetime.datetime.strptime(d_s, fmt).date()
            break
        except ValueError:
            continue
    if parsed_date is None:
        ts = pd.to_datetime(d_s, dayfirst=True, errors="coerce")
        if pd.isna(ts):
            return None, False
        parsed_date = ts.date()

    has_time = False
    parsed_time = datetime.time(0, 0)
    if t_s and t_s != "-" and t_s.lower() != "nan":
        t_clean = t_s.replace(".", ":")
        for tfmt in ("%H:%M:%S", "%H:%M", "%I:%M %p", "%I:%M:%S %p"):
            try:
                parsed_time = datetime.datetime.strptime(t_clean, tfmt).time()
                has_time = True
                break
            except ValueError:
                continue

    return datetime.datetime.combine(parsed_date, parsed_time), has_time


def calc_lead_time_decimal(tgl_mulai: str, jam_mulai: str, tgl_selesai: str, jam_selesai: str) -> str:
    dt_start, has_t1 = parse_datetime_pair(tgl_mulai, jam_mulai)
    dt_end, has_t2 = parse_datetime_pair(tgl_selesai, jam_selesai)
    if dt_start is None or dt_end is None:
        return "-"
    if has_t1 and has_t2:
        diff_days = (dt_end - dt_start).total_seconds() / 86400.0
    else:
        diff_days = float((dt_end.date() - dt_start.date()).days)
    if diff_days < 0:
        return "-"
    return f"{diff_days:,.2f} hari".replace(",", "X").replace(".", ",").replace("X", ".")


def format_sqft(val: float) -> str:
    return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_int(val: float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


def format_pct_num(val: float) -> str:
    return f"{val:,.2f}%".replace(",", "X").replace(".", ",").replace("X", ".")


def avg_pct_display(values) -> str:
    nums = [n for v in values if (n := parse_pct_optional(v)) is not None]
    if not nums:
        return "-"
    return format_pct_num(sum(nums) / len(nums))


def col_to_idx_0(col_letter: str) -> int:
    idx = 0
    for ch in col_letter.strip().upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def norm_exact(val) -> str:
    return str(val).strip().lower()


def norm_po_key(val) -> str:
    return re.sub(r"[\s]+", "", str(val).strip()).lower()


def split_po_tokens(raw_val: str) -> list[str]:
    s = str(raw_val).strip()
    if not s or s == "-":
        return []
    return [p.strip() for p in re.split(r"[\r\n,;]+", s) if p.strip() and p.strip() != "-"]


def is_checked(val: str) -> bool:
    return str(val).strip().upper() in {"TRUE", "1", "YA", "YES", "✓", "☑"}


def find_col_ci(df: pd.DataFrame, candidates: set) -> str | None:
    if df.empty:
        return None
    for col in df.columns:
        if str(col).strip().lower() in candidates:
            return col
    return None


def get_unique_opts_ci(df: pd.DataFrame, candidates: set) -> list:
    if df.empty:
        return ["Semua"]
    vals = {}
    for col in df.columns:
        if str(col).strip().lower() in candidates:
            for v in df[col].fillna("").astype(str).str.strip().unique():
                if v and v.lower() != "nan":
                    vals.setdefault(v.lower(), v)
    return ["Semua"] + sorted(vals.values(), key=lambda x: x.lower())


def apply_exact_filters(df: pd.DataFrame, filter_pairs: list[tuple[list[str] | str, set]]) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    for val, cands in filter_pairs:
        selected = [val] if isinstance(val, str) else list(val)
        selected = [v for v in selected if v and v != "Semua"]
        if not selected:
            continue
        col = find_col_ci(out, cands)
        if col is None:
            return out.iloc[0:0]
        targets = {norm_exact(v) for v in selected}
        out = out[out[col].fillna("").astype(str).str.strip().str.lower().isin(targets)]
    return out


RET_TLS_COLUMN_SPECS = [
    ("ret_shav_tan_tls", "TLS SHAVING TANNING PO A", "ET"),
    ("ret_shav_tan_rem", "REMARK", "EU"),
    ("ret_depickle_tls", "TLS DEPICKLE PO A", "EV"),
    ("ret_depickle_rem", "REMARK", "EW"),
    ("ret_tanning_tls", "TLS TANNING PO A", "EX"),
    ("ret_tanning_rem", "REMARK", "EY"),
    ("ret_shav_ret_tls", "TLS SHAVING RETANNING", "EZ"),
    ("ret_shav_ret_rem", "REMARK", "FA"),
    ("ret_retan_tls", "TLS RETANNING", "FB"),
    ("ret_retan_rem", "REMARK", "FC"),
    ("ret_finish_tls", "TLS FINISHING", "FD"),
    ("ret_finish_rem", "REMARK", "FE"),
]

RET_TLS_PAIRS = [
    ("ret_shav_tan_tls", "ret_shav_tan_rem", "Shaving Tanning PO A"),
    ("ret_depickle_tls", "ret_depickle_rem", "Depickle PO A"),
    ("ret_tanning_tls", "ret_tanning_rem", "Tanning PO A"),
    ("ret_shav_ret_tls", "ret_shav_ret_rem", "Shaving Retanning"),
    ("ret_retan_tls", "ret_retan_rem", "Retanning"),
    ("ret_finish_tls", "ret_finish_rem", "Finishing"),
]


def detect_tls_level(text: str) -> str | None:
    up = str(text).strip().upper()
    if not up or up.startswith("#"):
        return None
    if "CRITICAL" in up:
        return "Critical"
    if "MAJOR" in up:
        return "Major"
    if "MINOR" in up:
        return "Minor"
    return None


@st.cache_data(ttl=10800, show_spinner=False)
def load_historis_tls_data() -> tuple[pd.DataFrame, list[str]]:
    errors: list[str] = []
    raw_tan = pd.DataFrame()
    raw_ret = pd.DataFrame()

    def safe_cell(df: pd.DataFrame, r: int, c: int) -> str:
        if not df.empty and r < df.shape[0] and c < df.shape[1]:
            val = str(df.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    try:
        raw_tan = pd.read_csv(GVIZ_PO_TAN_URL, header=None, dtype=str).fillna("")
    except Exception as e:
        errors.append(f"Gagal membaca sheet `{SHEET_PO_TAN}`: {e}")

    try:
        raw_ret = pd.read_csv(GVIZ_PO_RET_URL, header=None, dtype=str).fillna("")
    except Exception as e:
        errors.append(f"Gagal membaca sheet `{SHEET_PO_RET}`: {e}")

    ret_keys = [k for k, _, _ in RET_TLS_COLUMN_SPECS]
    base_keys = ["No PO", "Warna", "Origin", "Grade", "Posisi", "TLS Tanning", "Remark"]
    all_keys = base_keys + ret_keys

    rows: list[dict] = []
    if not raw_tan.empty:
        c_po, c_warna, c_ori, c_grd = map(col_to_idx_0, ("D", "E", "F", "H"))
        c_pos, c_tls, c_rem = map(col_to_idx_0, ("K", "M", "N"))
        for r in range(14, raw_tan.shape[0]):
            no_po = safe_cell(raw_tan, r, c_po)
            if not no_po:
                continue
            rec = {
                "No PO": no_po, "Warna": safe_cell(raw_tan, r, c_warna),
                "Origin": safe_cell(raw_tan, r, c_ori), "Grade": safe_cell(raw_tan, r, c_grd),
                "Posisi": safe_cell(raw_tan, r, c_pos), "TLS Tanning": safe_cell(raw_tan, r, c_tls),
                "Remark": safe_cell(raw_tan, r, c_rem),
            }
            for rk in ret_keys:
                rec[rk] = ""
            rows.append(rec)

    if not raw_ret.empty:
        c_po, c_warna, c_ori, c_grd, c_pos = map(col_to_idx_0, ("D", "E", "F", "H", "L"))
        for r in range(14, raw_ret.shape[0]):
            no_po = safe_cell(raw_ret, r, c_po)
            if not no_po:
                continue
            rec = {
                "No PO": no_po, "Warna": safe_cell(raw_ret, r, c_warna),
                "Origin": safe_cell(raw_ret, r, c_ori), "Grade": safe_cell(raw_ret, r, c_grd),
                "Posisi": safe_cell(raw_ret, r, c_pos), "TLS Tanning": "", "Remark": "",
            }
            for rk, _, col_letter in RET_TLS_COLUMN_SPECS:
                rec[rk] = safe_cell(raw_ret, r, col_to_idx_0(col_letter))
            rows.append(rec)

    if not rows:
        return pd.DataFrame(columns=all_keys), errors
    return pd.DataFrame(rows, columns=all_keys), errors


def collect_tabel_4_tls_items(hist_df: pd.DataFrame, ret_pks: list[str], tan_pks: list[str]) -> list[dict]:
    if hist_df.empty:
        return []
    ret_targets = {norm_po_key(k) for k in ret_pks if str(k).strip() and str(k).strip() != "-"}
    tan_targets = {norm_po_key(k) for k in tan_pks if str(k).strip() and str(k).strip() != "-"}
    items: list[dict] = []
    seen = set()
    po_series = hist_df["No PO"].fillna("").astype(str).map(norm_po_key)

    if ret_targets:
        for _, row in hist_df[po_series.isin(ret_targets)].iterrows():
            no_po = str(row.get("No PO", "")).strip()
            posisi = str(row.get("Posisi", "")).strip()
            for tls_col, rem_col, section_lbl in RET_TLS_PAIRS:
                tls_val = str(row.get(tls_col, "")).strip()
                rem_val = str(row.get(rem_col, "")).strip()
                tls_lv = detect_tls_level(tls_val)
                if tls_lv is None and not rem_val:
                    continue
                sig = ("RET", norm_exact(no_po), section_lbl, tls_lv or tls_val, rem_val)
                if sig in seen:
                    continue
                seen.add(sig)
                items.append({
                    "source": "PO Retanning", "source_cls": "t4-src-ret", "no_po": no_po,
                    "section": f"TLS {section_lbl}", "level": tls_lv or (tls_val if tls_val else "-"),
                    "remark": rem_val if rem_val else "-", "posisi": posisi,
                })

    if tan_targets:
        for _, row in hist_df[po_series.isin(tan_targets)].iterrows():
            no_po = str(row.get("No PO", "")).strip()
            posisi = str(row.get("Posisi", "")).strip()
            tls_val = str(row.get("TLS Tanning", "")).strip()
            rem_val = str(row.get("Remark", "")).strip()
            tls_lv = detect_tls_level(tls_val)
            if tls_lv is None and not rem_val:
                continue
            sig = ("TAN", norm_exact(no_po), "TLS Tanning", tls_lv or tls_val, rem_val)
            if sig in seen:
                continue
            seen.add(sig)
            items.append({
                "source": "PO Tanning", "source_cls": "t4-src-tan", "no_po": no_po,
                "section": "TLS Tanning", "level": tls_lv or (tls_val if tls_val else "-"),
                "remark": rem_val if rem_val else "-", "posisi": posisi,
            })

    pri_map = {"critical": 1, "major": 2, "minor": 3}
    items.sort(key=lambda x: (pri_map.get(str(x["level"]).lower(), 4), x["source"], x["no_po"], x["section"]))
    return items


def render_tabel_4_tls_cards_html(items: list[dict]) -> str:
    if not items:
        return '<div class="t4-empty-card">Tidak ada catatan TLS maupun Remark pada PO Retanning (Tabel 1) maupun PO Tanning (Tabel 3).</div>'
    cards_html = ""
    for it in items:
        lv_low = str(it["level"]).strip().lower()
        if lv_low == "critical":
            card_cls, badge_html = "t4-card-critical", '<span class="badge-tls-critical">Critical</span>'
        elif lv_low == "major":
            card_cls, badge_html = "t4-card-major", '<span class="badge-tls-major">Major</span>'
        elif lv_low == "minor":
            card_cls, badge_html = "t4-card-minor", '<span class="badge-tls-minor">Minor</span>'
        else:
            card_cls, badge_html = "", f'<span class="t4-po-pill">{it["level"]}</span>'
        pos_html = f'<span>• {it["posisi"]}</span>' if it["posisi"] else ""
        cards_html += (
            f'<div class="t4-tls-card {card_cls}">'
            f'<div class="t4-card-top"><span class="t4-source-tag {it["source_cls"]}">{it["source"]}</span>{badge_html}</div>'
            f'<div class="t4-card-section">{it["section"]}</div>'
            f'<div class="t4-card-meta"><span class="t4-po-pill">{it["no_po"]}</span>{pos_html}</div>'
            f'<div class="t4-card-remark"><span class="t4-remark-lbl">Remark</span>{it["remark"]}</div>'
            f'</div>'
        )
    return f'<div class="t4-tls-grid">{cards_html}</div>'


# ==============================================================================
# PARSER TAB TLS HASIL FINISH
# ==============================================================================
@st.cache_data(ttl=3600, show_spinner=False)
def load_tls_hasil_finish_data() -> tuple[pd.DataFrame, str | None]:
    defect_names = [lbl for lbl, _, _ in DEFECT_COLUMN_MAP]
    cols = [
        "No PO", "Warna", "Origin", "Jenis", "Grade Finish",
        "Thickness", "Size", "Grade Pickle", "Lembar", "Sqft",
        "TLS_Hijau", "TLS_Orange", "TLS_Merah", "TLS Label",
        "Wajar_1", "Wajar_2", "Tidak_Wajar", "Kewajaran Label",
        "Gudang A", "Gudang Re", "Gudang O", "Susut",
        "Downgrade SF", "Downgrade Pct", "Upgrade SF", "Upgrade Pct",
    ] + defect_names
    try:
        raw = pd.read_csv(EXPORT_TLS_HF_URL, header=None, dtype=str).fillna("")
    except Exception as e:
        return pd.DataFrame(columns=cols), f"Gagal membaca spreadsheet TLS Hasil Finish: {e}"

    def safe_cell(r: int, c: int) -> str:
        if r < raw.shape[0] and c < raw.shape[1]:
            val = str(raw.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    c_po, c_gp, c_jns, c_ori, c_wrn, c_gf = map(col_to_idx_0, ("B", "D", "E", "F", "G", "H"))
    c_thk, c_siz, c_lbr, c_sf = map(col_to_idx_0, ("I", "J", "K", "L"))
    c_p, c_q, c_r, c_o, c_u, c_aj, c_cf = map(col_to_idx_0, ("P", "Q", "R", "O", "U", "AJ", "CF"))
    c_dc, c_dd, c_dr, c_ds = map(col_to_idx_0, ("DC", "DD", "DR", "DS"))
    c_dz, c_ea, c_eb = map(col_to_idx_0, ("DZ", "EA", "EB"))
    defect_pct_indices = [(lbl, col_to_idx_0(pct_col)) for lbl, _, pct_col in DEFECT_COLUMN_MAP]

    rows: list[dict] = []
    for r in range(9, raw.shape[0]):
        no_po = safe_cell(r, c_po)
        if not no_po:
            continue
        p_on, q_on, r_on = is_checked(safe_cell(r, c_p)), is_checked(safe_cell(r, c_q)), is_checked(safe_cell(r, c_r))
        tls_labels = [lbl for on, lbl in ((p_on, "Hijau"), (q_on, "Orange"), (r_on, "Merah")) if on]
        w1_on, w2_on, tw_on = is_checked(safe_cell(r, c_dz)), is_checked(safe_cell(r, c_ea)), is_checked(safe_cell(r, c_eb))
        kewajaran_labels = [lbl for on, lbl in ((w1_on, "Wajar 1"), (w2_on, "Wajar 2"), (tw_on, "Tidak Wajar")) if on]

        rec = {
            "No PO": no_po, "Warna": safe_cell(r, c_wrn), "Origin": safe_cell(r, c_ori),
            "Jenis": safe_cell(r, c_jns), "Grade Finish": safe_cell(r, c_gf),
            "Thickness": safe_cell(r, c_thk), "Size": safe_cell(r, c_siz),
            "Grade Pickle": safe_cell(r, c_gp), "Lembar": safe_cell(r, c_lbr), "Sqft": safe_cell(r, c_sf),
            "TLS_Hijau": p_on, "TLS_Orange": q_on, "TLS_Merah": r_on,
            "TLS Label": ", ".join(tls_labels) if tls_labels else "Kosong",
            "Wajar_1": w1_on, "Wajar_2": w2_on, "Tidak_Wajar": tw_on,
            "Kewajaran Label": ", ".join(kewajaran_labels) if kewajaran_labels else "-",
            "Gudang A": safe_cell(r, c_u), "Gudang Re": safe_cell(r, c_aj),
            "Gudang O": safe_cell(r, c_cf), "Susut": safe_cell(r, c_o),
            "Downgrade SF": safe_cell(r, c_dc), "Downgrade Pct": safe_cell(r, c_dd),
            "Upgrade SF": safe_cell(r, c_dr), "Upgrade Pct": safe_cell(r, c_ds),
        }
        for d_lbl, d_idx in defect_pct_indices:
            rec[d_lbl] = safe_cell(r, d_idx)
        rows.append(rec)

    if not rows:
        return pd.DataFrame(columns=cols), None
    return pd.DataFrame(rows, columns=cols), None


def render_tls_hf_badge_html(p_on: bool, q_on: bool, r_on: bool) -> str:
    badges = []
    if p_on:
        badges.append('<span class="tls-sq tls-sq-green" title="Hijau"></span>')
    if q_on:
        badges.append('<span class="tls-sq tls-sq-orange" title="Orange"></span>')
    if r_on:
        badges.append('<span class="tls-sq tls-sq-red" title="Merah"></span>')
    return " ".join(badges) if badges else "-"


def render_kewajaran_badge_html(w1_on: bool, w2_on: bool, tw_on: bool) -> str:
    badges = []
    if w1_on:
        badges.append('<span class="badge-tls-green">Wajar 1</span>')
    if w2_on:
        badges.append('<span class="badge-tls-orange">Wajar 2</span>')
    if tw_on:
        badges.append('<span class="badge-tls-red">Tidak Wajar</span>')
    return " ".join(badges) if badges else "-"


def render_tls_hasil_finish_table_html(df: pd.DataFrame) -> str:
    if df.empty:
        return '<div class="sc-tls-safe-note" style="padding:18px;font-size:12px;">Tidak ada data yang sesuai dengan filter.</div>'
    headers = [
        ("No PO", "hist-sticky-1"), ("Warna", "hf-col-warna"), ("Origin", "hf-col-tight"),
        ("Jenis", ""), ("Grade Finish", "hf-col-tight"), ("Thickness", ""),
        ("Size", ""), ("Grade Pickle", "hf-col-tight"), ("Lembar", ""),
        ("Sqft", ""), ("TLS", "hf-col-tight"), ("Kewajaran", ""),
    ]
    thead_html = "".join(f"<th class='{cls}'>{lbl}</th>" if cls else f"<th>{lbl}</th>" for lbl, cls in headers)
    body_rows = ""
    for _, row in df.iterrows():
        lbr_raw = str(row["Lembar"]).strip()
        sqft_raw = str(row["Sqft"]).strip()
        body_rows += (
            "<tr>"
            f"<td class='hist-sticky-1'>{row['No PO']}</td>"
            f"<td class='hf-col-warna'>{row['Warna']}</td>"
            f"<td class='hf-col-tight'>{row['Origin']}</td>"
            f"<td class='hist-nowrap'>{row['Jenis']}</td>"
            f"<td class='hf-col-tight'>{row['Grade Finish']}</td>"
            f"<td class='hist-nowrap'>{row['Thickness']}</td>"
            f"<td class='hist-nowrap'>{row['Size']}</td>"
            f"<td class='hf-col-tight'>{row['Grade Pickle']}</td>"
            f"<td class='hf-num-center'>{format_int(parse_int_id(lbr_raw)) if lbr_raw else ''}</td>"
            f"<td class='hf-num-center'>{format_sqft(parse_num(sqft_raw)) if sqft_raw else ''}</td>"
            f"<td class='hf-col-tight'>{render_tls_hf_badge_html(bool(row['TLS_Hijau']), bool(row['TLS_Orange']), bool(row['TLS_Merah']))}</td>"
            f"<td class='hist-nowrap'>{render_kewajaran_badge_html(bool(row['Wajar_1']), bool(row['Wajar_2']), bool(row['Tidak_Wajar']))}</td>"
            "</tr>"
        )
    return f'<div class="hist-table-wrap-10"><table class="hist-tls-table"><thead><tr>{thead_html}</tr></thead><tbody>{body_rows}</tbody></table></div>'


def render_gudang_line_chart(df: pd.DataFrame, value_col: str, title: str, line_color: str) -> None:
    points = []
    if not df.empty:
        for idx, (_, row) in enumerate(df.iterrows()):
            val = parse_pct_optional(row.get(value_col, ""))
            if val is not None:
                points.append({
                    "No PO": str(row.get("No PO", "")).strip(),
                    "Warna": str(row.get("Warna", "")).strip(),
                    "Origin": str(row.get("Origin", "")).strip(),
                    "Nilai": round(val, 2),
                    "Label": format_pct_num(val),
                    "_order": idx,
                })
    if not points:
        st.markdown(
            f'<div class="hf-chart-hdr" style="border-left-color:{line_color};">'
            f'<span class="hf-chart-title">{title}</span>'
            f'<span class="hf-chart-badge" style="background:{line_color};">Avg: -</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="trace-empty-banner" style="padding:18px 10px;">Tidak ada data persen</div>', unsafe_allow_html=True)
        return

    chart_df = pd.DataFrame(points)
    avg_val = float(chart_df["Nilai"].mean())
    avg_disp = format_pct_num(avg_val)
    po_order = chart_df.sort_values("_order")["No PO"].tolist()
    st.markdown(
        f'<div class="hf-chart-hdr" style="border-left-color:{line_color};">'
        f'<span class="hf-chart-title">{title}</span>'
        f'<span class="hf-chart-badge" style="background:{line_color};">Avg: {avg_disp}</span></div>',
        unsafe_allow_html=True,
    )
    base = alt.Chart(chart_df).encode(
        x=alt.X("No PO:N", sort=po_order, title=None, axis=alt.Axis(labels=True, labelAngle=-45, labelFontSize=8.5, ticks=True, labelOverlap=False)),
        y=alt.Y("Nilai:Q", title=None, scale=alt.Scale(zero=False), axis=alt.Axis(format=".1f", labelFontSize=9.5)),
    )
    line_layer = base.mark_line(color=line_color, strokeWidth=2.2, point=alt.OverlayMarkDef(color=line_color, size=34)).encode(
        tooltip=[alt.Tooltip("No PO:N", title="No PO"), alt.Tooltip("Warna:N", title="Warna"), alt.Tooltip("Origin:N", title="Origin"), alt.Tooltip("Label:N", title=title)]
    )
    avg_rule = alt.Chart(pd.DataFrame([{"avg": avg_val, "avg_label": avg_disp}])).mark_rule(color="#C93B3B", strokeDash=[5, 4], strokeWidth=1.6).encode(
        y="avg:Q", tooltip=[alt.Tooltip("avg_label:N", title=f"Rata-rata {title}")]
    )
    text_layer = base.mark_text(align="center", baseline="bottom", dy=-7, fontSize=8.5, fontWeight="bold", color="#123458").encode(text="Label:N")
    st.altair_chart(alt.layer(line_layer, avg_rule, text_layer).properties(height=230).configure_view(stroke="#DCE2E6", strokeWidth=1).configure_axis(gridColor="#EAEFF2"), use_container_width=True)


def render_trace_scorecards_html(hf_df: pd.DataFrame, selected_pos: list[str]) -> str:
    targets = {norm_po_key(p) for p in selected_pos if str(p).strip()}
    matched = hf_df[hf_df["No PO"].fillna("").astype(str).map(norm_po_key).isin(targets)] if (not hf_df.empty and targets) else pd.DataFrame()
    if matched.empty:
        return '<div class="trace-kpi-grid"><div class="trace-kpi-card"><div class="trace-kpi-lbl">Status TLS</div><div class="trace-kpi-val">-</div></div><div class="trace-kpi-card"><div class="trace-kpi-lbl">Kewajaran</div><div class="trace-kpi-val">-</div></div><div class="trace-kpi-card"><div class="trace-kpi-lbl">Gudang A</div><div class="trace-kpi-val">-</div></div><div class="trace-kpi-card"><div class="trace-kpi-lbl">Gudang Re</div><div class="trace-kpi-val">-</div></div><div class="trace-kpi-card"><div class="trace-kpi-lbl">Gudang O</div><div class="trace-kpi-val">-</div></div><div class="trace-kpi-card trace-kpi-susut"><div class="trace-kpi-lbl">%Susut</div><div class="trace-kpi-val">-</div></div></div>'

    if len(targets) > 1:
        tls_text, tls_card_cls, kw_text, kw_card_cls = "-", "", "-", ""
    else:
        p_on, q_on, r_on = bool(matched["TLS_Hijau"].any()), bool(matched["TLS_Orange"].any()), bool(matched["TLS_Merah"].any())
        tls_list = [lbl for on, lbl in ((r_on, "Merah"), (q_on, "Orange"), (p_on, "Hijau")) if on]
        tls_text = ", ".join(tls_list) if tls_list else "-"
        tls_card_cls = "trace-kpi-merah" if r_on else ("trace-kpi-orange" if q_on else ("trace-kpi-hijau" if p_on else ""))
        w1_on, w2_on, tw_on = bool(matched["Wajar_1"].any()), bool(matched["Wajar_2"].any()), bool(matched["Tidak_Wajar"].any())
        kw_list = [lbl for on, lbl in ((w1_on, "Wajar 1"), (w2_on, "Wajar 2"), (tw_on, "Tidak Wajar")) if on]
        kw_text = ", ".join(kw_list) if kw_list else "-"
        kw_card_cls = "trace-kpi-merah" if tw_on else ("trace-kpi-orange" if w2_on else ("trace-kpi-hijau" if w1_on else ""))

    is_multi = len(targets) > 1
    return (
        '<div class="trace-kpi-grid">'
        f'<div class="trace-kpi-card {tls_card_cls}"><div class="trace-kpi-lbl">Status TLS</div><div class="trace-kpi-val" title="{tls_text}">{tls_text}</div></div>'
        f'<div class="trace-kpi-card {kw_card_cls}"><div class="trace-kpi-lbl">Kewajaran</div><div class="trace-kpi-val" title="{kw_text}">{kw_text}</div></div>'
        f'<div class="trace-kpi-card"><div class="trace-kpi-lbl">{"Gudang A (Avg)" if is_multi else "Gudang A"}</div><div class="trace-kpi-val">{avg_pct_display(matched["Gudang A"])}</div></div>'
        f'<div class="trace-kpi-card"><div class="trace-kpi-lbl">{"Gudang Re (Avg)" if is_multi else "Gudang Re"}</div><div class="trace-kpi-val">{avg_pct_display(matched["Gudang Re"])}</div></div>'
        f'<div class="trace-kpi-card"><div class="trace-kpi-lbl">{"Gudang O (Avg)" if is_multi else "Gudang O"}</div><div class="trace-kpi-val">{avg_pct_display(matched["Gudang O"])}</div></div>'
        f'<div class="trace-kpi-card trace-kpi-susut"><div class="trace-kpi-lbl">{"%Susut (Avg)" if is_multi else "%Susut"}</div><div class="trace-kpi-val">{avg_pct_display(matched["Susut"])}</div></div>'
        '</div>'
    )


def load_tls_defect_metrics(selected_pos: list[str]) -> tuple[list[dict], str | None]:
    try:
        raw = load_csv_raw_cached(EXPORT_TLS_HF_URL)
    except Exception as e:
        return [], f"Gagal membaca data defect dari sheet TLS: {e}"
    target_set = {norm_po_key(p) for p in selected_pos if str(p).strip()}
    if raw.empty or not target_set:
        return [], None

    def safe_cell(r: int, c: int) -> str:
        if r < raw.shape[0] and c < raw.shape[1]:
            val = str(raw.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    c_po = col_to_idx_0("B")
    matched_rows = [r for r in range(9, raw.shape[0]) if norm_po_key(safe_cell(r, c_po)) in target_set]
    if not matched_rows:
        return [], None

    items = []
    for label, sf_col_letter, pct_col_letter in DEFECT_COLUMN_MAP:
        c_sf, c_pct = col_to_idx_0(sf_col_letter), col_to_idx_0(pct_col_letter)
        sf_total = sum(parse_num(safe_cell(r, c_sf)) for r in matched_rows)
        pct_vals = [p for r in matched_rows if (p := parse_pct_optional(safe_cell(r, c_pct))) is not None]
        pct_avg = sum(pct_vals) / len(pct_vals) if pct_vals else 0.0
        items.append({"label": label, "sf": sf_total, "pct_disp": format_pct_num(pct_avg) if pct_vals else "0,00%", "pct_num": pct_avg})
    return items, None


def render_defect_scorecards_html(items: list[dict]) -> str:
    if not items:
        return '<div class="trace-empty-banner">Data analisa defect tidak ditemukan untuk No PO yang dipilih.</div>'
    cards_html = "".join(
        f'<div class="defect-kpi-card {"defect-kpi-alert" if it["pct_num"] > 5.0 else ""}">'
        f'<div class="defect-kpi-lbl" title="{it["label"]}">{it["label"]}</div>'
        f'<div class="defect-kpi-pct">{it["pct_disp"]}</div>'
        f'<div class="defect-kpi-sf">{format_sqft(it["sf"])} SF</div></div>'
        for it in items
    )
    return f'<div class="defect-kpi-grid">{cards_html}</div>'


# ==============================================================================
# ON-DEMAND MASTER DATA LOOKUP
# ==============================================================================
@st.cache_data(ttl=10800, show_spinner=False)
def load_csv_raw_cached(url: str) -> pd.DataFrame:
    return pd.read_csv(url, header=None, dtype=str).fillna("")


def fetch_csv_raw_safe(url: str) -> pd.DataFrame:
    df = load_csv_raw_cached(url)
    if df.empty:
        load_csv_raw_cached.clear()
        df = pd.read_csv(url, header=None, dtype=str).fillna("")
    return df


def render_simple_trace_table_html(headers: list[str], rows: list[list[str]], max_height: int = 260, compact: bool = False) -> str:
    if not rows:
        return '<div class="trace-empty-banner">-</div>'
    th_html = "".join(f"<th>{h}</th>" for h in headers)
    tr_html = "".join("<tr>" + "".join(f"<td class='hist-nowrap'>{val if str(val).strip() else '-'}</td>" for val in r) + "</tr>" for r in rows)
    return f'<div class="hist-table-wrap" style="max-height:{max_height}px;"><table class="{"hist-tls-table hist-tls-compact" if compact else "hist-tls-table"}"><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>'


def render_tabel_2_chips_html(t2_rows: list[list[str]]) -> str:
    grouped: dict[str, list[str]] = {}
    seen_per_po: dict[str, set[str]] = {}
    for row in t2_rows:
        if len(row) < 2:
            continue
        po_ret, po_tan = str(row[0]).strip(), str(row[1]).strip()
        if not po_ret or not po_tan or po_tan == "-":
            continue
        grouped.setdefault(po_ret, [])
        seen_per_po.setdefault(po_ret, set())
        tk = norm_po_key(po_tan)
        if tk not in seen_per_po[po_ret]:
            seen_per_po[po_ret].add(tk)
            grouped[po_ret].append(po_tan)
    if not grouped:
        return '<div class="t2-chip-panel"><div class="t2-chip-empty">-</div></div>'
    groups_html = ""
    for idx, (po_ret, tan_list) in enumerate(grouped.items()):
        pal = T2_PO_PALETTE[idx % len(T2_PO_PALETTE)]
        chips_html = "".join(f'<span class="t2-chip" style="border-color:{pal["accent"]}; color:{pal["accent"]};"><span class="t2-chip-dot" style="background:{pal["accent"]};"></span>{val}</span>' for val in tan_list)
        groups_html += (
            f'<div class="t2-group" style="border-left-color:{pal["accent"]}; background:{pal["bg"]};">'
            f'<div class="t2-group-hdr"><span class="t2-group-badge" style="background:{pal["badge_bg"]}; color:{pal["badge_fg"]};"><span class="t2-chip-dot" style="background:{pal["dot"]};"></span>{po_ret}</span>'
            f'<span class="t2-group-cnt">{len(tan_list)} asal</span></div><div class="t2-group-chips">{chips_html}</div></div>'
        )
    return f'<div class="t2-chip-panel">{groups_html}</div>'


def lookup_tabel_1_po_retanning(selected_pos: list[str]) -> tuple[list[list[str]], str | None]:
    target_set = {norm_po_key(p) for p in selected_pos if str(p).strip()}
    if not target_set:
        return [], None
    try:
        raw = fetch_csv_raw_safe(GVIZ_MASTER_PO_RET_URL)
    except Exception as e:
        return [], f"Gagal membaca Master PO Retanning (`{MASTER_PO_RET_SHEET}`): {e}"
    c_f, c_i, c_j, c_l, c_m, c_n, c_p, c_q, c_s = map(col_to_idx_0, ("F", "I", "J", "L", "M", "N", "P", "Q", "S"))
    safe = lambda r, c: str(raw.iat[r, c]).strip() if (r < raw.shape[0] and c < raw.shape[1]) else ""
    rows = []
    for r in range(1, raw.shape[0]):
        pk_val = safe(r, c_f)
        if norm_po_key(pk_val) in target_set:
            lbr_raw, sf_raw = safe(r, c_l), safe(r, c_m)
            rows.append([pk_val, safe(r, c_i), safe(r, c_j), safe(r, c_n), safe(r, c_s), safe(r, c_p), safe(r, c_q), format_int(parse_int_id(lbr_raw)) if lbr_raw else "", format_sqft(parse_num(sf_raw)) if sf_raw else ""])
    return rows, None


def lookup_tabel_2_tc_wb(primary_keys: list[str]) -> tuple[list[list[str]], str, str | None]:
    clean_keys, seen_pk = [], set()
    for pk in primary_keys:
        p = str(pk).strip()
        if p and norm_po_key(p) not in seen_pk:
            seen_pk.add(norm_po_key(p))
            clean_keys.append(p)
    if not clean_keys:
        return [], "-", None
    tc_targets = {norm_po_key(p) for p in clean_keys if p[0].upper() == "C"}
    wb_targets = {norm_po_key(p) for p in clean_keys if p[0].upper() == "B"}
    sheets_used, errors, rows, seen_pair = [], [], [], set()

    def scan_sheet(url: str, sheet_name: str, targets: set[str]):
        if not targets:
            return
        sheets_used.append(sheet_name)
        try:
            raw = fetch_csv_raw_safe(url)
        except Exception as e:
            errors.append(f"Gagal membaca sheet `{sheet_name}`: {e}")
            return
        c_c, c_j = col_to_idx_0("C"), col_to_idx_0("J")
        for r in range(0, raw.shape[0]):
            if r >= raw.shape[0] or c_c >= raw.shape[1]:
                continue
            pk_val = str(raw.iat[r, c_c]).strip()
            pk_norm = norm_po_key(pk_val)
            if pk_norm in targets:
                raw_hasil = str(raw.iat[r, c_j]).strip() if c_j < raw.shape[1] else ""
                for tok in split_po_tokens(raw_hasil):
                    pair_key = (pk_norm, norm_po_key(tok))
                    if pair_key not in seen_pair:
                        seen_pair.add(pair_key)
                        rows.append([pk_val, tok])

    scan_sheet(GVIZ_MASTER_TC_URL, MASTER_TCWB_SHEET_TC, tc_targets)
    scan_sheet(GVIZ_MASTER_WB_URL, MASTER_TCWB_SHEET_WB, wb_targets)
    return rows, (" + ".join(sheets_used) if sheets_used else "-"), (" | ".join(errors) if errors else None)


def lookup_tabel_3_rekap_po_tanning(primary_keys: list[str]) -> tuple[list[list[str]], str | None]:
    clean_keys, seen = [], set()
    for k in primary_keys:
        for tok in split_po_tokens(str(k)):
            if norm_po_key(tok) not in seen:
                seen.add(norm_po_key(tok))
                clean_keys.append(tok)
    if not clean_keys:
        return [], None
    try:
        raw = fetch_csv_raw_safe(EXPORT_MASTER_REKAP_TAN_URL)
    except Exception as e:
        return [], f"Gagal membaca sheet `{MASTER_REKAP_TAN_SHEET}`: {e}"
    target_set = {norm_po_key(k) for k in clean_keys}
    c_g, c_m, c_n, c_p, c_q, c_r, c_s, c_t = map(col_to_idx_0, ("G", "M", "N", "P", "Q", "R", "S", "T"))
    safe = lambda r, c: str(raw.iat[r, c]).strip() if (r < raw.shape[0] and c < raw.shape[1]) else ""
    rows = []
    for r in range(1, raw.shape[0]):
        pk_val = safe(r, c_g)
        if norm_po_key(pk_val) in target_set:
            lbr_raw, sf_raw = safe(r, c_s), safe(r, c_t)
            rows.append([pk_val, safe(r, c_n), safe(r, c_m), safe(r, c_r), safe(r, c_p), safe(r, c_q), format_int(parse_int_id(lbr_raw)) if lbr_raw else "", format_sqft(parse_num(sf_raw)) if sf_raw else ""])
    return rows, None


# ==============================================================================
# TRACEABILITY PROSES: TC (OPSIONAL) -> SHAVING RETANNING -> RETANNING -> HANGING
# ==============================================================================
def lookup_traceability_shaving_retanning(selected_pos: list[str]) -> tuple[dict[str, dict], str | None]:
    """
    Mengambil data dari sheet QUERY ANALYSIS:
    - Primary Key: Nomor PO di Kolom E
    - Size Sebelum Shaving: Kolom Z:AN (Header Row 37 / index 36, Data Row 40+)
    - Catatan/Defect Shaving: Kolom AO, AP, AQ, AT, AU (Header Row 6 / index 5, Data Row 40+)
    - Perhitungan %: Nilai kolom / Total(Z:AN) * 100%
    """
    target_map: dict[str, str] = {}
    for p in selected_pos:
        p_clean = str(p).strip()
        if p_clean and p_clean != "-":
            target_map.setdefault(norm_po_key(p_clean), p_clean)
    if not target_map:
        return {}, None

    raw = pd.DataFrame()
    last_err = None
    for url in (EXPORT_TRACE_SHAV_URL, GVIZ_TRACE_SHAV_URL):
        try:
            df_try = fetch_csv_raw_safe(url)
            if not df_try.empty:
                raw = df_try
                break
        except Exception as e:
            last_err = e

    if raw.empty:
        return {}, f"Gagal membaca sheet `{TRACE_SHAV_SHEET_NAME}` ({TRACE_SHAV_SHEET_ID}): {last_err}"

    def safe(r: int, c: int) -> str:
        if r < raw.shape[0] and c < raw.shape[1]:
            val = str(raw.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    c_po = col_to_idx_0("E")
    c_start = col_to_idx_0("Z")
    c_end = col_to_idx_0("AN")
    hdr_row = 36      # Row 37 (1-based)
    extra_hdr_row = 5 # Row 6 (1-based)
    data_start = 39   # Row 40 (1-based)

    headers = []
    for c in range(c_start, c_end + 1):
        h = safe(hdr_row, c)
        headers.append(h if h else f"Col {c - c_start + 1}")

    extra_specs = [
        ("AO", "Ampang/Gembos"),
        ("AP", "Tipis Bahan Baku"),
        ("AQ", "Rontok setelah Seset"),
        ("AT", "Buffing Shaving"),
        ("AU", "Tipis Shaving"),
    ]
    extra_cols = []
    for col_letter, fallback_lbl in extra_specs:
        c_idx = col_to_idx_0(col_letter)
        h_lbl = safe(extra_hdr_row, c_idx) or fallback_lbl
        extra_cols.append((c_idx, h_lbl))

    target_keys = set(target_map.keys())
    sums_by_po: dict[str, list[float]] = {}
    extra_sums_by_po: dict[str, list[float]] = {}
    po_labels: dict[str, str] = {}
    row_counts: dict[str, int] = {}

    for r in range(data_start, raw.shape[0]):
        cell_po = safe(r, c_po)
        if not cell_po:
            continue
        matched_po = None
        matched_key = None
        for tok in split_po_tokens(cell_po) or [cell_po]:
            nk = norm_po_key(tok)
            if nk in target_keys:
                matched_po = target_map[nk]
                matched_key = nk
                break
        if not matched_key:
            continue

        if matched_key not in sums_by_po:
            sums_by_po[matched_key] = [0.0] * len(headers)
            extra_sums_by_po[matched_key] = [0.0] * len(extra_cols)
            po_labels[matched_key] = matched_po or cell_po
            row_counts[matched_key] = 0

        row_counts[matched_key] += 1
        for i, c in enumerate(range(c_start, c_end + 1)):
            sums_by_po[matched_key][i] += parse_num(safe(r, c))
        for j, (c_idx, _) in enumerate(extra_cols):
            extra_sums_by_po[matched_key][j] += parse_num(safe(r, c_idx))

    result: dict[str, dict] = {}
    for nk, vals in sums_by_po.items():
        total_val = sum(vals)
        items = []
        for h_lbl, v in zip(headers, vals):
            pct = (v / total_val * 100.0) if total_val > 0 else 0.0
            items.append({
                "label": h_lbl,
                "val": v,
                "val_disp": format_sqft(v) if (v % 1 != 0) else format_int(v),
                "pct": pct,
                "pct_disp": format_pct_num(pct),
            })

        extra_items = []
        for (_, h_lbl), v in zip(extra_cols, extra_sums_by_po[nk]):
            pct = (v / total_val * 100.0) if total_val > 0 else 0.0
            extra_items.append({
                "label": h_lbl,
                "val": v,
                "val_disp": format_sqft(v) if (v % 1 != 0) else format_int(v),
                "pct": pct,
                "pct_disp": format_pct_num(pct),
            })

        result[nk] = {
            "no_po": po_labels[nk],
            "total": total_val,
            "total_disp": format_sqft(total_val) if (total_val % 1 != 0) else format_int(total_val),
            "row_count": row_counts[nk],
            "items": items,
            "extra_items": extra_items,
        }

    return result, None


def lookup_traceability_tc(po_to_tcs: dict[str, list[str]]) -> tuple[dict[str, list[dict]], list[str]]:
    all_tcs: list[str] = []
    seen_tc = set()
    tc_po_list: list[tuple[str, str]] = []
    for po_norm, tc_list in po_to_tcs.items():
        po_key = norm_po_key(po_norm)
        for tc in tc_list:
            tc_clean = str(tc).strip()
            nk = norm_po_key(tc_clean)
            if tc_clean and tc_clean != "-" and nk:
                tc_po_list.append((po_key, nk))
                if nk not in seen_tc:
                    seen_tc.add(nk)
                    all_tcs.append(tc_clean)

    if not all_tcs:
        return {}, []

    errors: list[str] = []
    target_tc_keys = {norm_po_key(tc) for tc in all_tcs}

    susut_map: dict[str, str] = {}
    raw_sel = pd.DataFrame()
    last_err = None
    for url in (GVIZ_TRACE_TC_SELEKSI_URL, EXPORT_TRACE_TC_SELEKSI_URL):
        try:
            df_try = fetch_csv_raw_safe(url)
            if not df_try.empty:
                raw_sel = df_try
                break
        except Exception as e:
            last_err = e

    if raw_sel.empty:
        errors.append(f"Gagal membaca sheet `{TRACE_TC_SELEKSI_SHEET}` (HASIL SELEKSI TC/WB): {last_err}")
    else:
        c_tc_d = col_to_idx_0("D")
        c_susut_ai = col_to_idx_0("AI")
        safe_sel = lambda r, c: (
            "" if (r >= raw_sel.shape[0] or c >= raw_sel.shape[1] or str(raw_sel.iat[r, c]).strip().lower() == "nan")
            else str(raw_sel.iat[r, c]).strip()
        )
        for r in range(1, raw_sel.shape[0]):
            cell_tc = safe_sel(r, c_tc_d)
            if not cell_tc:
                continue
            nk = norm_po_key(cell_tc)
            if nk in target_tc_keys:
                raw_s = safe_sel(r, c_susut_ai)
                pct_val = parse_pct_optional(raw_s)
                if pct_val is not None:
                    susut_map[nk] = format_pct_num(pct_val)
                elif raw_s:
                    susut_map[nk] = raw_s

    rincian_map: dict[tuple[str, str], tuple[str, str]] = {}
    rincian_fallback_tc: dict[str, tuple[str, str]] = {}
    c_po_c = col_to_idx_0(RINCIAN_TCWB_PO_COL)
    c_tc_j = col_to_idx_0(RINCIAN_TCWB_TC_COL)
    c_lbr_q = col_to_idx_0("Q")
    c_sf_r = col_to_idx_0("R")

    def scan_rincian(url: str, sheet_label: str, po_keys_subset: set[str]):
        if not po_keys_subset:
            return
        try:
            raw_r = fetch_csv_raw_safe(url)
        except Exception as e:
            errors.append(f"Gagal membaca Rincian PO `{sheet_label}`: {e}")
            return
        safe_r = lambda r, c: (
            "" if (r >= raw_r.shape[0] or c >= raw_r.shape[1] or str(raw_r.iat[r, c]).strip().lower() == "nan")
            else str(raw_r.iat[r, c]).strip()
        )
        for r in range(1, raw_r.shape[0]):
            po_cell = safe_r(r, c_po_c)
            tc_cell = safe_r(r, c_tc_j)
            po_norm_r = norm_po_key(po_cell)
            if po_norm_r not in po_keys_subset and norm_po_key(tc_cell) not in target_tc_keys:
                continue
            lbr_raw = safe_r(r, c_lbr_q)
            sf_raw = safe_r(r, c_sf_r)
            lbr_disp = format_int(parse_int_id(lbr_raw)) if lbr_raw else "-"
            sf_disp = format_sqft(parse_num(sf_raw)) if sf_raw else "-"
            for tok in split_po_tokens(tc_cell) or ([tc_cell] if tc_cell else []):
                tc_nk = norm_po_key(tok)
                if tc_nk in target_tc_keys:
                    rincian_map[(po_norm_r, tc_nk)] = (lbr_disp, sf_disp)
                    rincian_fallback_tc.setdefault(tc_nk, (lbr_disp, sf_disp))

    c_pos = {po_n for po_n, _ in tc_po_list if po_n.upper().startswith("C")}
    b_pos = {po_n for po_n, _ in tc_po_list if po_n.upper().startswith("B")}
    other_pos = {po_n for po_n, _ in tc_po_list} - c_pos - b_pos

    scan_rincian(GVIZ_RINCIAN_TC_URL, "TC", c_pos | other_pos)
    scan_rincian(GVIZ_RINCIAN_WB_URL, "WB", b_pos)

    result: dict[str, list[dict]] = {}
    for po_norm, tc_list in po_to_tcs.items():
        po_key = norm_po_key(po_norm)
        items: list[dict] = []
        seen_local = set()
        for tc in tc_list:
            tc_clean = str(tc).strip()
            nk = norm_po_key(tc_clean)
            if not tc_clean or tc_clean == "-" or not nk or nk in seen_local:
                continue
            seen_local.add(nk)
            lbr_val, sf_val = rincian_map.get((po_key, nk)) or rincian_fallback_tc.get(nk, ("-", "-"))
            items.append({
                "no_tc": tc_clean,
                "susut": susut_map.get(nk, "-"),
                "lbr": lbr_val,
                "sf": sf_val,
            })
        if items:
            result[po_key] = items

    return result, errors


def lookup_traceability_retanning(selected_pos: list[str]) -> tuple[list[dict], str | None]:
    target_map: dict[str, str] = {}
    for p in selected_pos:
        p_clean = str(p).strip()
        if p_clean and p_clean != "-":
            target_map.setdefault(norm_po_key(p_clean), p_clean)
    if not target_map:
        return [], None

    raw = pd.DataFrame()
    last_err = None
    for url in (GVIZ_TRACE_RET_URL, EXPORT_TRACE_RET_URL):
        try:
            df_try = fetch_csv_raw_safe(url)
            if not df_try.empty:
                raw = df_try
                break
        except Exception as e:
            last_err = e
    if raw.empty:
        return [], f"Gagal membaca sheet `{TRACE_RET_SHEET_NAME}` ({TRACE_RET_SHEET_ID}): {last_err}"

    def safe(r: int, c: int) -> str:
        if r < raw.shape[0] and c < raw.shape[1]:
            val = str(raw.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    c_tgl_proses = col_to_idx_0("G")
    c_drum = col_to_idx_0("R")
    c_tgl_bongkar = col_to_idx_0("U")
    c_gr_sf = col_to_idx_0("V")
    c_formula = col_to_idx_0("Y")
    fixed_po_idx = col_to_idx_0(TRACE_RET_PO_COL) if TRACE_RET_PO_COL.strip() else None

    target_keys = set(target_map.keys())
    items: list[dict] = []
    seen = set()

    for r in range(1, raw.shape[0]):
        matched_po = None
        if fixed_po_idx is not None:
            cell_val = safe(r, fixed_po_idx)
            for tok in split_po_tokens(cell_val) or ([cell_val] if cell_val else []):
                nk = norm_po_key(tok)
                if nk in target_keys:
                    matched_po = tok
                    break
        else:
            for c_idx in range(min(raw.shape[1], 18)):
                cell_val = safe(r, c_idx)
                if not cell_val:
                    continue
                for tok in split_po_tokens(cell_val) or [cell_val]:
                    nk = norm_po_key(tok)
                    if nk in target_keys:
                        matched_po = tok
                        break
                if matched_po:
                    break

        if not matched_po:
            continue

        tgl_proses = safe(r, c_tgl_proses)
        gr_sf = safe(r, c_gr_sf)
        formula = safe(r, c_formula)
        drum = safe(r, c_drum)
        tgl_bongkar = safe(r, c_tgl_bongkar)

        if not any((tgl_proses, gr_sf, formula, drum, tgl_bongkar)):
            continue

        sig = (norm_po_key(matched_po), tgl_proses, gr_sf, formula, drum, tgl_bongkar)
        if sig in seen:
            continue
        seen.add(sig)

        items.append({
            "no_po": matched_po,
            "tgl_proses": tgl_proses or "-",
            "gr_sf": gr_sf or "-",
            "formula": formula or "-",
            "drum": drum or "-",
            "tgl_bongkar": tgl_bongkar or "-",
        })

    return items, None


def lookup_traceability_hanging(selected_pos: list[str]) -> tuple[list[dict], str | None]:
    target_map: dict[str, str] = {}
    for p in selected_pos:
        p_clean = str(p).strip()
        if p_clean and p_clean != "-":
            target_map.setdefault(norm_po_key(p_clean), p_clean)
    if not target_map:
        return [], None

    try:
        raw = fetch_csv_raw_safe(GVIZ_TRACE_HANG_URL)
    except Exception as e:
        return [], f"Gagal membaca sheet `{TRACE_HANG_SHEET_NAME}` ({TRACE_RET_SHEET_ID}): {e}"
    if raw.empty:
        return [], None

    def safe(r: int, c: int) -> str:
        if r < raw.shape[0] and c < raw.shape[1]:
            val = str(raw.iat[r, c]).strip()
            return "" if val.lower() == "nan" else val
        return ""

    c_po = col_to_idx_0(TRACE_HANG_PO_COL)
    c_tgl_hang = col_to_idx_0("G")
    c_jam_hang = col_to_idx_0("R")
    c_tempat = col_to_idx_0("S")
    c_rh_bongkar = col_to_idx_0("T")
    c_tgl_bongkar = col_to_idx_0("U")
    c_jam_bongkar = col_to_idx_0("V")

    target_keys = set(target_map.keys())
    items: list[dict] = []
    seen = set()

    for r in range(1, raw.shape[0]):
        cell_val = safe(r, c_po)
        if not cell_val:
            continue
        matched_po = None
        for tok in split_po_tokens(cell_val) or [cell_val]:
            if norm_po_key(tok) in target_keys:
                matched_po = tok
                break
        if not matched_po:
            continue

        tgl_hang = safe(r, c_tgl_hang)
        jam_hang = safe(r, c_jam_hang)
        tempat = safe(r, c_tempat)
        rh_bongkar = safe(r, c_rh_bongkar)
        tgl_bongkar = safe(r, c_tgl_bongkar)
        jam_bongkar = safe(r, c_jam_bongkar)

        if not any((tgl_hang, jam_hang, tempat, rh_bongkar, tgl_bongkar, jam_bongkar)):
            continue

        lead_time_auto = calc_lead_time_decimal(tgl_hang, jam_hang, tgl_bongkar, jam_bongkar)

        sig = (norm_po_key(matched_po), tgl_hang, jam_hang, tempat, rh_bongkar, tgl_bongkar, jam_bongkar)
        if sig in seen:
            continue
        seen.add(sig)

        items.append({
            "no_po": matched_po,
            "tgl_hang": tgl_hang or "-",
            "jam_hang": jam_hang or "-",
            "tempat": tempat or "-",
            "rh_bongkar": rh_bongkar or "-",
            "tgl_bongkar": tgl_bongkar or "-",
            "jam_bongkar": jam_bongkar or "-",
            "lead_time": lead_time_auto,
        })

    return items, None


def render_traceability_routing_cards_html(
    selected_pos: list[str],
    tc_by_po: dict[str, list[dict]],
    shav_by_po: dict[str, dict],
    ret_items: list[dict],
    hang_items: list[dict],
) -> str:
    if not tc_by_po and not shav_by_po and not ret_items and not hang_items:
        return (
            '<div class="trace-empty-banner">'
            'Data Proses TC, Shaving Retanning, Retanning, maupun Hanging tidak ditemukan untuk No PO yang dipilih.'
            '</div>'
        )

    grouped: dict[str, dict] = {}
    for p in selected_pos:
        p_clean = str(p).strip()
        if p_clean and p_clean != "-":
            k = norm_po_key(p_clean)
            grouped.setdefault(k, {
                "no_po": p_clean,
                "tc": tc_by_po.get(k, []),
                "shav": shav_by_po.get(k),
                "ret": [],
                "hang": [],
            })
    for it in ret_items:
        k = norm_po_key(it["no_po"])
        grouped.setdefault(k, {
            "no_po": it["no_po"],
            "tc": tc_by_po.get(k, []),
            "shav": shav_by_po.get(k),
            "ret": [],
            "hang": [],
        })
        grouped[k]["ret"].append(it)
    for it in hang_items:
        k = norm_po_key(it["no_po"])
        grouped.setdefault(k, {
            "no_po": it["no_po"],
            "tc": tc_by_po.get(k, []),
            "shav": shav_by_po.get(k),
            "ret": [],
            "hang": [],
        })
        grouped[k]["hang"].append(it)

    groups_html = ""
    for entry in grouped.values():
        t_list = entry["tc"]
        shav_info = entry["shav"]
        r_list = entry["ret"]
        h_list = entry["hang"]
        if not t_list and not shav_info and not r_list and not h_list:
            continue

        has_tc = len(t_list) > 0
        has_shav = shav_info is not None

        step_num = 1
        flow_parts = []
        tc_section_html = ""
        if has_tc:
            tc_step_str = f"{step_num:02d}"
            step_num += 1
            flow_parts.append("TC")
            tc_rows_html = ""
            for it in t_list:
                tc_rows_html += (
                    "<tr>"
                    f"<td>{it['no_tc']}</td>"
                    f"<td>{it['lbr']}</td>"
                    f"<td>{it['sf']}</td>"
                    f"<td><span class='route-susut-pill'>{it['susut']}</span></td>"
                    "</tr>"
                )
            conn_after_tc = "route-conn-line" if (has_shav or r_list) else "route-conn-line is-empty"
            tc_section_html = (
                '<div class="route-stage-card route-card-tc">'
                '<div class="route-card-top">'
                f'<span class="route-stage-badge route-badge-tc">{tc_step_str} &middot; TC</span>'
                f'<span class="route-cnt-chip">{len(t_list)} TC</span>'
                '</div>'
                '<div class="route-tc-wrap">'
                '<table class="route-tc-table">'
                '<thead><tr><th>No. TC</th><th>LBR</th><th>SF</th><th>%Susut TC</th></tr></thead>'
                f'<tbody>{tc_rows_html}</tbody>'
                '</table>'
                '</div>'
                '</div>'
                '<div class="route-connector">'
                f'<div class="{conn_after_tc}" title="Routing dari TC"></div>'
                '</div>'
            )

        # Kartu Shaving Retanning (Bubble Warna-Warni)
        shav_step_str = f"{step_num:02d}"
        step_num += 1
        flow_parts.append("Shaving Retanning")
        if has_shav:
            shav_bubbles_html = ""
            color_idx = 0
            for it in shav_info["items"]:
                if it["val"] == 0:
                    continue
                pal = SHAV_BUBBLE_PALETTE[color_idx % len(SHAV_BUBBLE_PALETTE)]
                color_idx += 1
                shav_bubbles_html += (
                    f'<div class="route-shav-bubble" style="background:{pal["bg"]}; border-color:{pal["bd"]}; color:{pal["fg"]};">'
                    f'<div class="route-shav-b-top">'
                    f'<span class="route-shav-b-lbl">{it["label"]}</span>'
                    f'<span class="route-shav-b-pct" style="background:{pal["pill"]};">{it["pct_disp"]}</span>'
                    f'</div>'
                    f'<span class="route-shav-b-val">{it["val_disp"]} Lbr</span>'
                    f'</div>'
                )
            if not shav_bubbles_html:
                shav_body = '<div class="route-empty-pane">Belum ada data Thickness Sebelum Shaving</div>'
            else:
                shav_body = (
                    '<div class="route-shav-box">'
                    '<div class="route-shav-sub">Thickness Sebelum Shaving</div>'
                    f'<div class="route-shav-bubbles">{shav_bubbles_html}</div>'
                    '</div>'
                )

            extra_items = shav_info.get("extra_items", [])
            extra_cards_html = ""
            for ex in extra_items:
                extra_cards_html += (
                    '<div class="route-shav-def-item">'
                    f'<span class="route-shav-def-lbl">{ex["label"]}</span>'
                    '<div class="route-shav-def-mid">'
                    f'<span class="route-shav-def-val">{ex["val_disp"]} Lbr</span>'
                    f'<span class="route-shav-def-pct">{ex["pct_disp"]}</span>'
                    '</div>'
                    '</div>'
                )
            if extra_cards_html:
                shav_body += (
                    '<details class="route-shav-def-box">'
                    '<summary class="route-shav-def-sub">'
                    '<span>Catatan / Defect Shaving</span>'
                    '<span class="route-shav-def-arrow">&#9662;</span>'
                    '</summary>'
                    f'<div class="route-shav-def-grid">{extra_cards_html}</div>'
                    '</details>'
                )
            shav_cnt_lbl = f"{shav_info['row_count']} baris"

        conn_after_shav = "route-conn-line" if r_list else "route-conn-line is-empty"
        shav_section_html = (
            '<div class="route-stage-card route-card-shav">'
            '<div class="route-card-top">'
            f'<span class="route-stage-badge route-badge-shav">{shav_step_str} &middot; Shaving Retanning</span>'
            f'<span class="route-cnt-chip">{shav_cnt_lbl}</span>'
            '</div>'
            f'{shav_body}'
            '</div>'
            '<div class="route-connector">'
            f'<div class="{conn_after_shav}" title="Routing Shaving Retanning ke Retanning"></div>'
            '</div>'
        )

        # Kartu Retanning
        ret_step_str = f"{step_num:02d}"
        step_num += 1
        flow_parts.append("Retanning")
        if r_list:
            ret_body = ""
            for i, it in enumerate(r_list, start=1):
                idx_lbl = f'<div class="route-batch-idx">Batch #{i}</div>' if len(r_list) > 1 else ""
                ret_body += (
                    '<div class="route-batch-box">'
                    f'{idx_lbl}'
                    '<div class="route-mgrid-2">'
                    f'<div class="route-mbox"><div class="route-mlbl">Tgl Proses</div><div class="route-mval">{it["tgl_proses"]}</div></div>'
                    f'<div class="route-mbox"><div class="route-mlbl">Tgl Bongkar</div><div class="route-mval">{it["tgl_bongkar"]}</div></div>'
                    f'<div class="route-mbox"><div class="route-mlbl">Drum</div><div class="route-mval">{it["drum"]}</div></div>'
                    f'<div class="route-mbox"><div class="route-mlbl">Gr/SF</div><div class="route-mval">{it["gr_sf"]}</div></div>'
                    f'<div class="route-mbox route-mbox-wide"><div class="route-mlbl">Formula</div><div class="route-mval">{it["formula"]}</div></div>'
                    '</div>'
                    '</div>'
                )
        else:
            ret_body = '<div class="route-empty-pane">Belum ada data Retanning</div>'

        # Kartu Hanging
        hang_step_str = f"{step_num:02d}"
        flow_parts.append("Hanging")
        if h_list:
            hang_body = ""
            for i, it in enumerate(h_list, start=1):
                idx_lbl = f'<div class="route-batch-idx">Batch #{i}</div>' if len(h_list) > 1 else ""
                hang_body += (
                    '<div class="route-batch-box route-batch-hang">'
                    f'{idx_lbl}'
                    '<div class="route-mgrid-3">'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">Tgl Hanging</div><div class="route-mval route-mval-hang">{it["tgl_hang"]}</div></div>'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">Jam Hanging</div><div class="route-mval route-mval-hang">{it["jam_hang"]}</div></div>'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">Tempat</div><div class="route-mval route-mval-hang">{it["tempat"]}</div></div>'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">rH Bongkar</div><div class="route-mval route-mval-hang">{it["rh_bongkar"]}</div></div>'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">Tgl Bongkar</div><div class="route-mval route-mval-hang">{it["tgl_bongkar"]}</div></div>'
                    f'<div class="route-mbox route-mbox-hang"><div class="route-mlbl route-mlbl-hang">Jam Bongkar</div><div class="route-mval route-mval-hang">{it["jam_bongkar"]}</div></div>'
                    f'<div class="route-mbox route-mbox-lead"><div class="route-mlbl route-mlbl-hang">Lead Time (Otomatis)</div><div class="route-mval route-mval-lead">{it["lead_time"]}</div></div>'
                    '</div>'
                    '</div>'
                )
        else:
            hang_body = '<div class="route-empty-pane">Belum ada data Hanging</div>'

        conn_ret_hang = "route-conn-line" if h_list else "route-conn-line is-empty"
        flow_label = " &rarr; ".join(flow_parts)

        groups_html += (
            '<div class="route-po-group">'
            '<div class="route-po-hdr">'
            '<div class="route-po-hdr-left">'
            f'<span class="route-po-pill">{entry["no_po"]}</span>'
            f'<span class="route-po-sub">Alur Proses: {flow_label}</span>'
            '</div>'
            '<div class="route-legend">'
            '<span class="route-leg-item"><span class="route-leg-line-on"></span>Terisi</span>'
            '<span class="route-leg-item"><span class="route-leg-line-off"></span>Belum ada data</span>'
            '</div>'
            '</div>'
            '<div class="route-row">'
            f'{tc_section_html}'
            f'{shav_section_html}'
            '<div class="route-stage-card route-card-ret">'
            '<div class="route-card-top">'
            f'<span class="route-stage-badge route-badge-ret">{ret_step_str} &middot; Retanning</span>'
            f'<span class="route-cnt-chip">{len(r_list)} batch</span>'
            '</div>'
            f'{ret_body}'
            '</div>'
            '<div class="route-connector">'
            f'<div class="{conn_ret_hang}" title="Routing Retanning ke Hanging"></div>'
            '</div>'
            '<div class="route-stage-card route-card-hang">'
            '<div class="route-card-top">'
            f'<span class="route-stage-badge route-badge-hang">{hang_step_str} &middot; Hanging</span>'
            f'<span class="route-cnt-chip">{len(h_list)} batch</span>'
            '</div>'
            f'{hang_body}'
            '</div>'
            '</div>'
            '</div>'
        )

    return f'<div class="route-po-list">{groups_html}</div>'


# ==============================================================================
# PARSER 1 PAGE VIEW
# ==============================================================================
HEADER_KEYWORDS = {"partai", "no. partai", "no partai", "lot", "total lot", "container", "no container", "no. container", "kontainer", "no kontainer", "no. kontainer", "bl", "artikel", "origin", "jenis", "grade", "grade finish", "sqft", "sf", "total sqft", "sq.ft", "sq ft", "spo", "lbr", "lembar", "pcs", "qty", "size", "tebal", "supplier", "tgl", "tanggal", "eta", "status", "arahan", "keterangan", "ket", "kode"}
SQFT_COLS = {"sqft", "sf", "total sqft", "sq.ft", "sq ft"}
LOT_COLS = {"total lot", "lot"}
COUNT_COLS = {"lbr", "lembar", "pcs", "qty"}
COMPACT_LABELS = {"partai": "Partai", "no. partai": "Partai", "no partai": "Partai", "container": "Container", "no container": "Container", "no. container": "Container", "kontainer": "Kontainer", "artikel": "Artikel", "origin": "Orig", "jenis": "Jns", "grade": "Grd", "grade finish": "Grd", "sqft": "Sqft", "sf": "Sqft", "sq.ft": "Sqft", "sq ft": "Sqft", "spo": "SPO", "total lot": "Lot", "lot": "Lot", "kode": "Kode", "lbr": "Lbr", "lembar": "Lbr", "pcs": "Pcs", "qty": "Qty", "size": "Size", "tebal": "Tbl", "supplier": "Supp", "tgl": "Tgl", "tanggal": "Tgl", "eta": "ETA", "status": "Status", "arahan": "Arahan", "keterangan": "Ket"}
COL_WEIGHTS = {"partai": 14.5, "no. partai": 14.5, "no partai": 14.5, "container": 16.0, "no container": 16.0, "no. container": 16.0, "kontainer": 16.0, "artikel": 26.0, "origin": 10.0, "jenis": 9.5, "grade": 8.0, "grade finish": 8.5, "sqft": 14.0, "sf": 14.0, "sq.ft": 14.0, "sq ft": 14.0, "spo": 14.5, "total lot": 8.5, "lot": 8.5, "kode": 9.0, "lbr": 9.5, "lembar": 9.5, "pcs": 9.5, "qty": 9.5, "size": 10.5, "tebal": 9.5, "supplier": 14.0, "tgl": 11.5, "tanggal": 11.5, "eta": 11.5, "status": 12.0, "arahan": 16.0, "keterangan": 15.0}


def fetch_raw_1pv_sheet() -> pd.DataFrame:
    for url in (EXPORT_1PV_URL, GVIZ_1PV_URL):
        try:
            df = pd.read_csv(url, header=None, dtype=str).fillna("")
            if (df.apply(lambda col: col.astype(str).str.strip().str.lower()) == "partai").any().any():
                return df
        except Exception:
            continue
    return pd.read_csv(EXPORT_1PV_URL, header=None, dtype=str).fillna("")


def is_table_header_row(raw: pd.DataFrame, r: int, c: int) -> tuple[bool, list, list]:
    _, n_cols = raw.shape
    first_val = str(raw.iat[r, c]).strip()
    if not first_val or first_val.lower() in {"tls", "light", "w. kirim", "wk", "week kirim"}:
        return False, [], []
    if c > 0 and str(raw.iat[r, c - 1]).strip().lower() in HEADER_KEYWORDS:
        return False, [], []
    headers, col_indices = [], []
    for offset in range(12):
        if c + offset >= n_cols:
            break
        h_val = str(raw.iat[r, c + offset]).strip()
        if not h_val:
            break
        if offset > 0 and h_val.lower() in {"tls", "light"}:
            break
        if h_val.lower() not in {"w. kirim", "wk", "week kirim"}:
            headers.append(h_val)
            col_indices.append(c + offset)
    if len(headers) < 3 or sum(1 for h in headers if h.lower() in HEADER_KEYWORDS) < 2:
        return False, [], []
    return True, headers, col_indices


def is_sheet_subtotal_row(raw: pd.DataFrame, sub_r: int, headers: list, col_indices: list) -> bool:
    if sub_r >= raw.shape[0]:
        return False
    row_vals = [str(raw.iat[sub_r, idx]).strip() for idx in col_indices]
    if not any(row_vals):
        return False
    text_col_vals, has_numeric_sub = [], False
    for h_name, val in zip(headers, row_vals):
        if h_name.lower() in {"artikel", "jenis", "grade", "grade finish", "spo"}:
            text_col_vals.append(val)
        elif val and val.replace(".", "").replace(",", "").replace("-", "").strip().isdigit():
            has_numeric_sub = True
    return has_numeric_sub and all(v == "" for v in text_col_vals)


@st.cache_data(ttl=3600)
def load_and_parse_1pv():
    raw = fetch_raw_1pv_sheet()
    n_rows, n_cols = raw.shape
    header_anchors, title_cells = [], set()
    for r in range(n_rows):
        for c in range(n_cols):
            ok, headers, col_indices = is_table_header_row(raw, r, c)
            if ok:
                header_anchors.append((r, c, headers, col_indices))
                if r > 0:
                    for offset in range(len(headers) + 1):
                        if c + offset < n_cols:
                            title_cells.add((r - 1, c + offset))
    anchor_coords = {(r, c) for r, c, _, _ in header_anchors}
    blocks = []
    for r, c, headers, col_indices in header_anchors:
        title_parts = []
        if r > 0:
            for offset in range(len(headers) + 1):
                if c + offset < n_cols:
                    val = str(raw.iat[r - 1, c + offset]).strip()
                    if val and val not in title_parts:
                        title_parts.append(val)
        stage_code = title_parts[0] if title_parts else f"Blok {len(blocks) + 1}"
        stage_name = " — ".join(title_parts[1:]) if len(title_parts) >= 2 else ""
        has_tls, tls_col_idx = False, None
        for back in (2, 1):
            if c - back >= 0:
                above_tls = str(raw.iat[r, c - back]).strip().lower()
                sub_tls = str(raw.iat[r + 1, c - back]).strip().lower() if r + 1 < n_rows else ""
                if "tls" in above_tls or "light" in above_tls or "light" in sub_tls:
                    has_tls, tls_col_idx = True, c - back
                    break
        data_start, sheet_sub_lot, sheet_sub_sqft = r + 1, None, None
        if is_sheet_subtotal_row(raw, r + 1, headers, col_indices):
            data_start = r + 2
            for i_h, h_name in enumerate(headers):
                if h_name.lower() in SQFT_COLS:
                    val_sq = str(raw.iat[r + 1, col_indices[i_h]]).strip()
                    if val_sq and not val_sq.startswith("#"):
                        sheet_sub_sqft = parse_num(val_sq)
                    break
            lot_cands = [col_indices[i_h] for i_h, h in enumerate(headers) if h.lower() in LOT_COLS] + [col_indices[0]]
            for cand_c in lot_cands:
                cand_val = str(raw.iat[r + 1, cand_c]).strip()
                if cand_val and not cand_val.startswith("#") and cand_val.replace(".", "").replace(",", "").strip().isdigit():
                    sheet_sub_lot = parse_int_id(cand_val)
                    break
        records = []
        for dr in range(data_start, n_rows):
            if (dr, c) in title_cells or (dr, c) in anchor_coords:
                break
            row_vals = [str(raw.iat[dr, idx]).strip() for idx in col_indices]
            first_cell = row_vals[0]
            if first_cell.lower() in {"partai", "container", "stock pickle", "pickle siap turun"} or re.match(r"^[A-Z]{1,4}-\d+$", first_cell, re.I):
                break
            if not any(row_vals) or any(v.startswith("#") for v in row_vals):
                continue
            row_dict = {"Light": str(raw.iat[dr, tls_col_idx]).strip() if (has_tls and tls_col_idx is not None) else ""}
            sqft_val, lot_val, qty_val = 0.0, 1.0, 0.0
            for h_name, cell_val in zip(headers, row_vals):
                row_dict[h_name] = cell_val
                h_low = h_name.lower()
                if h_low in SQFT_COLS:
                    sqft_val = parse_num(cell_val)
                elif h_low in LOT_COLS:
                    lot_val = parse_int_id(cell_val)
                elif h_low in COUNT_COLS:
                    qty_val = parse_int_id(cell_val)
            row_dict["_sqft_num"], row_dict["_lot_num"], row_dict["_qty_num"] = sqft_val, lot_val, qty_val
            records.append(row_dict)
        blocks.append({"code": stage_code, "name": stage_name, "has_tls": has_tls, "headers": headers, "df": pd.DataFrame(records).fillna(""), "row_pos": r, "col_pos": c, "sheet_sub_lot": sheet_sub_lot, "sheet_sub_sqft": sheet_sub_sqft})
    blocks.sort(key=lambda b: (b["row_pos"], b["col_pos"]))
    grouped_rows = []
    for b in blocks:
        if not grouped_rows or abs(b["row_pos"] - grouped_rows[-1][0]["row_pos"]) > 6:
            grouped_rows.append([b])
        else:
            grouped_rows[-1].append(b)
    ordered_blocks = []
    for grp in grouped_rows:
        grp.sort(key=lambda b: b["col_pos"])
        ordered_blocks.extend(grp)
    return ordered_blocks, raw


# ==============================================================================
# HALAMAN 0: OVERVIEW WIP
# ==============================================================================
def build_overview_filter_pool(raw_sheet: pd.DataFrame, blocks: list[dict]) -> pd.DataFrame:
    rows = []
    n_rows, n_cols = raw_sheet.shape
    safe_cell = lambda r, c: str(raw_sheet.iat[r, c]).strip() if (r < n_rows and c < n_cols) else ""
    for tls_col, art_col, ori_col, jns_col, sqft_col in (("K", "N", "M", "Q", "O"), ("U", "X", "W", "Z", "Y"), ("AD", "AG", "AF", "AI", "AH")):
        c_tls, c_art, c_ori, c_jns, c_sqft = map(col_to_idx_0, (tls_col, art_col, ori_col, jns_col, sqft_col))
        c_grade = next((c_s for c_s in range(max(0, c_tls), min(n_cols, max(c_art, c_ori, c_jns, c_sqft) + 4)) if safe_cell(1, c_s).lower() in {"grade", "grade finish"}), None)
        for r in range(3, min(33, n_rows)):
            art, jns, grd = safe_cell(r, c_art), safe_cell(r, c_jns), (safe_cell(r, c_grade) if c_grade is not None else "")
            if not (art.startswith("#") or jns.startswith("#") or grd.startswith("#")) and (art or jns or grd):
                rows.append({"artikel": art, "grade": grd, "jenis": jns})
    skip_keywords = ("container", "kontainer", "stock pickle", "pickle siap turun")
    for blk in blocks:
        if any(k in f"{blk['code']} {blk['name']}".strip().lower() for k in skip_keywords) or blk["df"].empty:
            continue
        df = blk["df"]
        col_art, col_grd, col_jns = find_col_ci(df, {"artikel"}), find_col_ci(df, {"grade", "grade finish"}), find_col_ci(df, {"jenis"})
        for _, row in df.iterrows():
            art = str(row.get(col_art, "")).strip() if col_art else ""
            grd = str(row.get(col_grd, "")).strip() if col_grd else ""
            jns = str(row.get(col_jns, "")).strip() if col_jns else ""
            if not (art.startswith("#") or jns.startswith("#") or grd.startswith("#")) and (art or grd or jns):
                rows.append({"artikel": art, "grade": grd, "jenis": jns})
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["artikel", "grade", "jenis"])


def unique_exact_opts_multi(series: pd.Series) -> list[str]:
    seen = {}
    for v in series.fillna("").astype(str).str.strip().unique():
        if v and v.lower() != "nan" and not v.startswith("#"):
            seen.setdefault(v.lower(), v)
    return sorted(seen.values(), key=lambda x: x.lower())


def load_tls_scorecard_summary(raw, title_col, lot_col, sqft_col, tls_col, artikel_col, origin_col, jenis_col, sqft_sum_range=False, row_start=4, row_end=33, default_title="Scorecard", sel_artikel=None, sel_grade=None, sel_jenis=None):
    sel_artikel, sel_grade, sel_jenis = sel_artikel or [], sel_grade or [], sel_jenis or []
    n_rows, n_cols = raw.shape
    safe_cell = lambda r, c: str(raw.iat[r, c]).strip() if (r < n_rows and c < n_cols) else ""
    c_title, c_lot, c_sqft, c_tls = map(col_to_idx_0, (title_col, lot_col, sqft_col, tls_col))
    c_art, c_ori, c_jns = map(col_to_idx_0, (artikel_col, origin_col, jenis_col))
    r0, r1 = row_start - 1, min(row_end, n_rows)
    c_grade = next((c_s for c_s in range(max(0, c_tls), min(n_cols, max(c_art, c_ori, c_jns, c_sqft) + 4)) if safe_cell(1, c_s).lower() in {"grade", "grade finish"}), None)
    is_filtered = bool(sel_artikel or sel_grade or sel_jenis)
    t_art, t_grd, t_jns = {norm_exact(v) for v in sel_artikel}, {norm_exact(v) for v in sel_grade}, {norm_exact(v) for v in sel_jenis}
    minor_cnt = major_cnt = critical_cnt = filtered_lot = 0
    filtered_sqft = 0.0
    problem_list = []
    for r in range(r0, r1):
        art_val, ori_val, jns_val = safe_cell(r, c_art), safe_cell(r, c_ori), safe_cell(r, c_jns)
        grd_val = safe_cell(r, c_grade) if c_grade is not None else ""
        sqft_val, lot_raw, tls_val = parse_num(safe_cell(r, c_sqft)), safe_cell(r, c_lot), safe_cell(r, c_tls)
        if not any((art_val, ori_val, jns_val, lot_raw, safe_cell(r, c_sqft), tls_val)):
            continue
        if (t_art and norm_exact(art_val) not in t_art) or (t_jns and norm_exact(jns_val) not in t_jns) or (t_grd and (c_grade is None or norm_exact(grd_val) not in t_grd)):
            continue
        if is_filtered:
            lot_num = parse_int_id(lot_raw)
            filtered_lot += lot_num if lot_num > 0 else 1
            filtered_sqft += sqft_val
        val_up = tls_val.upper()
        if "CRITICAL" in val_up:
            critical_cnt += 1
            level, badge_cls, pri = "Critical", "badge-tls-critical", 1
        elif "MAJOR" in val_up:
            major_cnt += 1
            level, badge_cls, pri = "Major", "badge-tls-major", 2
        elif "MINOR" in val_up:
            minor_cnt += 1
            level, badge_cls, pri = "Minor", "badge-tls-minor", 3
        else:
            continue
        problem_list.append({"priority": pri, "status": level, "badge_cls": badge_cls, "artikel": art_val or "-", "origin": ori_val or "-", "jenis": jns_val or "-", "sqft": sqft_val})
    total_lot = filtered_lot if is_filtered else parse_int_id(safe_cell(2, c_lot))
    total_sqft = filtered_sqft if is_filtered else (sum(parse_num(safe_cell(r, c_sqft)) for r in range(r0, r1)) if sqft_sum_range else parse_num(safe_cell(2, c_sqft)))
    problem_list.sort(key=lambda x: x["priority"])
    status_cls, status_lbl = ("lvl-critical", "Critical Problem") if critical_cnt > 0 else (("lvl-major", "Major Problem") if major_cnt > 0 else (("lvl-minor", "Minor Problem") if minor_cnt > 0 else ("lvl-safe", "Safe")))
    return {"title": safe_cell(0, c_title) or default_title, "total_lot": total_lot, "total_sqft": total_sqft, "minor": minor_cnt, "major": major_cnt, "critical": critical_cnt, "status_cls": status_cls, "status_lbl": status_lbl, "tls_label": "TLS STATUS", "show_partai": False, "headers": {"partai": "Partai", "artikel": safe_cell(1, c_art) or "Artikel", "origin": safe_cell(1, c_ori) or "Origin", "jenis": safe_cell(1, c_jns) or "Jenis", "sqft": safe_cell(1, c_sqft) or "Sqft"}, "problem_list": problem_list}


def build_tls_scorecard_from_block(block, include_partai=True, sum_sqft_rows=True, is_filtered=False, filtered_df=None):
    df = filtered_df if filtered_df is not None else block["df"]
    title = f"{block['code']} — {block['name']}" if block["name"] else block["code"]
    total_lot = block["sheet_sub_lot"] if (not is_filtered and block["sheet_sub_lot"] is not None) else ((int(round(float(df["_lot_num"].sum()))) if any(h.lower() in LOT_COLS for h in block["headers"]) else len(df)) if not df.empty else 0)
    total_sqft = (float(df["_sqft_num"].sum()) if not df.empty else 0.0) if (is_filtered or (sum_sqft_rows and not df.empty) or block["sheet_sub_sqft"] is None) else block["sheet_sub_sqft"]
    col_partai = find_col_ci(df, {"partai", "no. partai", "no partai"}) if include_partai else None
    col_art, col_ori, col_jns, col_sqft = find_col_ci(df, {"artikel"}), find_col_ci(df, {"origin"}), find_col_ci(df, {"jenis"}), find_col_ci(df, SQFT_COLS)
    minor_cnt = major_cnt = critical_cnt = 0
    problem_list = []
    if not df.empty and "Light" in df.columns:
        for _, row in df.iterrows():
            val_up = str(row.get("Light", "")).strip().upper()
            if "CRITICAL" in val_up:
                critical_cnt += 1
                level, badge_cls, pri = "Critical", "badge-tls-critical", 1
            elif "MAJOR" in val_up:
                major_cnt += 1
                level, badge_cls, pri = "Major", "badge-tls-major", 2
            elif "MINOR" in val_up:
                minor_cnt += 1
                level, badge_cls, pri = "Minor", "badge-tls-minor", 3
            else:
                continue
            sqft_row = float(row.get("_sqft_num", 0.0)) or (parse_num(row.get(col_sqft, "")) if col_sqft else 0.0)
            item = {"priority": pri, "status": level, "badge_cls": badge_cls, "artikel": str(row.get(col_art, "-")).strip() if col_art else "-", "origin": str(row.get(col_ori, "-")).strip() if col_ori else "-", "jenis": str(row.get(col_jns, "-")).strip() if col_jns else "-", "sqft": sqft_row}
            if include_partai:
                item["partai"] = str(row.get(col_partai, "-")).strip() if col_partai else "-"
            problem_list.append(item)
    problem_list.sort(key=lambda x: x["priority"])
    status_cls, status_lbl = ("lvl-critical", "Critical Problem") if critical_cnt > 0 else (("lvl-major", "Major Problem") if major_cnt > 0 else (("lvl-minor", "Minor Problem") if minor_cnt > 0 else ("lvl-safe", "Safe")))
    return {"title": title, "total_lot": total_lot, "total_sqft": total_sqft, "minor": minor_cnt, "major": major_cnt, "critical": critical_cnt, "status_cls": status_cls, "status_lbl": status_lbl, "tls_label": "TLS STATUS", "show_partai": include_partai, "headers": {"partai": col_partai or "Partai", "artikel": "Artikel", "origin": "Origin", "jenis": "Jenis", "sqft": col_sqft or "Sqft"}, "problem_list": problem_list}


def render_tls_scorecard_html(info: dict) -> str:
    items, hdr, show_partai = info.get("problem_list", []), info.get("headers", {}), info.get("show_partai", False)
    if not items:
        inline_html = '<div class="sc-tls-safe-note">Tidak ada Minor, Major, maupun Critical Problem.</div>'
    else:
        th_partai = f"<th>{hdr.get('partai', 'Partai')}</th>" if show_partai else ""
        rows_html = ""
        for it in items:
            td_partai = (
                f'<td style="white-space:nowrap;font-weight:700;">{it.get("partai", "-")}</td>'
                if show_partai
                else ""
            )
            rows_html += (
                f"<tr><td><span class='{it['badge_cls']}'>{it['status']}</span></td>"
                f"{td_partai}"
                f"<td style='text-align:left;'>{it['artikel']}</td>"
                f"<td>{it['origin']}</td>"
                f"<td>{it['jenis']}</td>"
                f"<td style='text-align:right;white-space:nowrap;'>{format_sqft(it['sqft'])}</td></tr>"
            )
        inline_html = (
            f'<table class="tls-inline-table"><thead><tr><th>TLS</th>{th_partai}'
            f'<th>{hdr.get("artikel", "Artikel")}</th><th>{hdr.get("origin", "Origin")}</th>'
            f'<th>{hdr.get("jenis", "Jenis")}</th><th>{hdr.get("sqft", "Sqft")}</th>'
            f'</tr></thead><tbody>{rows_html}</tbody></table>'
        )
    return f"""
    <div class="sc-tls-card {info['status_cls']}">
        <div class="sc-tls-header"><span class="sc-tls-title" title="{info['title']}">{info['title']}</span><span class="sc-tls-badge">{info['status_lbl']}</span></div>
        <div class="sc-tls-metrics"><div class="sc-tls-metric-box"><div class="sc-tls-metric-lbl">Total Lot</div><div class="sc-tls-metric-val">{format_int(info['total_lot'])}</div></div><div class="sc-tls-metric-box"><div class="sc-tls-metric-lbl">Total Sqft</div><div class="sc-tls-metric-val">{format_sqft(info['total_sqft'])}</div></div></div>
        <div class="sc-tls-divider">{info['tls_label']}</div>
        <div class="sc-tls-counts"><div class="sc-tls-pill">Minor<b>{info['minor']}</b></div><div class="sc-tls-pill">Major<b>{info['major']}</b></div><div class="sc-tls-pill">Critical<b>{info['critical']}</b></div></div>
        <details class="sc-tls-details"><summary><span class="sc-tls-arrow">▾</span><span>List PO Problem</span></summary><div class="sc-tls-inline-wrap">{inline_html}</div></details>
    </div>
    """


def render_page_overview_wip():
    if BANNER_IMG_URL:
        st.markdown(f'<div class="overview-banner-box"><img src="{BANNER_IMG_URL}" alt="Banner Overview WIP"></div>', unsafe_allow_html=True)

    tab_ringkasan, tab_tls_hf, tab_trace = st.tabs(["Ringkasan 1 Page", "TLS Hasil Finish", "Traceability PO"])

    with tab_ringkasan:
        try:
            blocks, raw_sheet = load_and_parse_1pv()
            pool_df = build_overview_filter_pool(raw_sheet, blocks)
            for k in ("ov_filter_artikel_ms", "ov_filter_grade_ms", "ov_filter_jenis_ms"):
                if k not in st.session_state or not isinstance(st.session_state[k], list):
                    st.session_state[k] = []
            cur_art, cur_grd, cur_jns = list(st.session_state["ov_filter_artikel_ms"]), list(st.session_state["ov_filter_grade_ms"]), list(st.session_state["ov_filter_jenis_ms"])

            def filter_pool_multi(df_in, art, grd, jns):
                out = df_in
                if art and not out.empty:
                    out = out[out["artikel"].str.strip().str.lower().isin({norm_exact(v) for v in art})]
                if grd and not out.empty:
                    out = out[out["grade"].str.strip().str.lower().isin({norm_exact(v) for v in grd})]
                if jns and not out.empty:
                    out = out[out["jenis"].str.strip().str.lower().isin({norm_exact(v) for v in jns})]
                return out

            opts_artikel = unique_exact_opts_multi(filter_pool_multi(pool_df, [], cur_grd, cur_jns)["artikel"])
            opts_grade = unique_exact_opts_multi(filter_pool_multi(pool_df, cur_art, [], cur_jns)["grade"])
            opts_jenis = unique_exact_opts_multi(filter_pool_multi(pool_df, cur_art, cur_grd, [])["jenis"])
            st.session_state["ov_filter_artikel_ms"] = [v for v in cur_art if v in opts_artikel]
            st.session_state["ov_filter_grade_ms"] = [v for v in cur_grd if v in opts_grade]
            st.session_state["ov_filter_jenis_ms"] = [v for v in cur_jns if v in opts_jenis]

            col_filter, col_kpi = st.columns([4.8, 7.2], vertical_alignment="center")
            with col_filter:
                fc1, fc2, fc3, fc4 = st.columns([1.9, 1.0, 1.0, 0.7], vertical_alignment="bottom")
                sel_artikel = fc1.multiselect("Artikel (C6)", opts_artikel, key="ov_filter_artikel_ms", placeholder="Semua Artikel")
                sel_grade = fc2.multiselect("Grade (C7)", opts_grade, key="ov_filter_grade_ms", placeholder="Semua Grade")
                sel_jenis = fc3.multiselect("Jenis (C8)", opts_jenis, key="ov_filter_jenis_ms", placeholder="Semua Jenis")
                if fc4.button("Reset", key="ov_reset_filters", use_container_width=True):
                    st.session_state["ov_filter_artikel_ms"] = []
                    st.session_state["ov_filter_grade_ms"] = []
                    st.session_state["ov_filter_jenis_ms"] = []
                    st.rerun()

            is_ov_filtered = bool(sel_artikel or sel_grade or sel_jenis)
            cards = [
                load_tls_scorecard_summary(raw_sheet, "N", "M", "O", "K", "N", "M", "Q", sqft_sum_range=True, default_title="Container", sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis),
                load_tls_scorecard_summary(raw_sheet, "X", "W", "Y", "U", "X", "W", "Z", sqft_sum_range=False, default_title="Stock Pickle", sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis),
                load_tls_scorecard_summary(raw_sheet, "AG", "AF", "AH", "AD", "AG", "AF", "AI", sqft_sum_range=False, default_title="Pickle Siap Turun", sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis),
            ]
            skip_keywords = ("container", "kontainer", "stock pickle", "pickle siap turun")
            excluded_keywords = ("wip tc", "siap turun po retanning")
            ov_filter_pairs = [(sel_artikel, {"artikel"}), (sel_grade, {"grade", "grade finish"}), (sel_jenis, {"jenis"})]
            f_seq = 1
            for blk in blocks:
                lbl_low = f"{blk['code']} {blk['name']}".strip().lower()
                if any(k in lbl_low for k in skip_keywords):
                    continue
                is_excluded = any(k in lbl_low for k in excluded_keywords)
                card = build_tls_scorecard_from_block(blk, include_partai=not is_excluded, sum_sqft_rows=not is_excluded, is_filtered=is_ov_filtered, filtered_df=apply_exact_filters(blk["df"], ov_filter_pairs))
                stage_name = blk["name"].strip()
                if "gudang" in lbl_low:
                    card["title"] = f"G-1 — {stage_name}" if stage_name else "G-1 — GUDANG"
                elif blk["code"].strip().upper().startswith("F-"):
                    card["title"] = f"F-{f_seq} — {stage_name}" if stage_name else f"F-{f_seq}"
                    f_seq += 1
                cards.append(card)

            with col_kpi:
                st.markdown(
                    f"""
                    <div class="ov-summary-grid">
                        <div class="ov-sum-card ov-sum-po"><div class="ov-sum-lbl">Total PO</div><div class="ov-sum-val">{format_int(sum(c["total_lot"] for c in cards))}</div></div>
                        <div class="ov-sum-card ov-sum-sqft"><div class="ov-sum-lbl">Total Sqft</div><div class="ov-sum-val">{format_sqft(sum(c["total_sqft"] for c in cards))}</div></div>
                        <div class="ov-sum-card ov-sum-minor"><div class="ov-sum-lbl">Total Minor</div><div class="ov-sum-val">{format_int(sum(c["minor"] for c in cards))}</div></div>
                        <div class="ov-sum-card ov-sum-major"><div class="ov-sum-lbl">Total Major</div><div class="ov-sum-val">{format_int(sum(c["major"] for c in cards))}</div></div>
                        <div class="ov-sum-card ov-sum-critical"><div class="ov-sum-lbl">Total Critical</div><div class="ov-sum-val">{format_int(sum(c["critical"] for c in cards))}</div></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            for i in range(0, len(cards), 4):
                for col, info in zip(st.columns(4), cards[i : i + 4]):
                    with col:
                        st.markdown(render_tls_scorecard_html(info), unsafe_allow_html=True)
                if i + 4 < len(cards):
                    st.markdown('<div class="sc-row-divider"></div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Gagal membaca sheet `{SHEET_1PV}`: {e}")

    hf_df, hf_err = load_tls_hasil_finish_data()

    with tab_tls_hf:
        if hf_err:
            st.error(hf_err)

        for k in ("hf_filter_po_ms", "hf_filter_warna_ms", "hf_filter_origin_ms", "hf_filter_jenis_ms", "hf_tls_active_statuses"):
            if k not in st.session_state or not isinstance(st.session_state[k], list):
                st.session_state[k] = []

        def filter_hf_subset(df_in, po_list, wrn_list, ori_list, jns_list):
            out = df_in
            if po_list and not out.empty:
                out = out[out["No PO"].str.strip().str.lower().isin({norm_exact(v) for v in po_list})]
            if wrn_list and not out.empty:
                out = out[out["Warna"].str.strip().str.lower().isin({norm_exact(v) for v in wrn_list})]
            if ori_list and not out.empty:
                out = out[out["Origin"].str.strip().str.lower().isin({norm_exact(v) for v in ori_list})]
            if jns_list and not out.empty:
                out = out[out["Jenis"].str.strip().str.lower().isin({norm_exact(v) for v in jns_list})]
            return out

        cur_po, cur_wrn = list(st.session_state["hf_filter_po_ms"]), list(st.session_state["hf_filter_warna_ms"])
        cur_ori, cur_jns = list(st.session_state["hf_filter_origin_ms"]), list(st.session_state["hf_filter_jenis_ms"])

        hf_po_opts = unique_exact_opts_multi(filter_hf_subset(hf_df, [], cur_wrn, cur_ori, cur_jns)["No PO"]) if not hf_df.empty else []
        hf_warna_opts = unique_exact_opts_multi(filter_hf_subset(hf_df, cur_po, [], cur_ori, cur_jns)["Warna"]) if not hf_df.empty else []
        hf_origin_opts = unique_exact_opts_multi(filter_hf_subset(hf_df, cur_po, cur_wrn, [], cur_jns)["Origin"]) if not hf_df.empty else []
        hf_jenis_opts = unique_exact_opts_multi(filter_hf_subset(hf_df, cur_po, cur_wrn, cur_ori, [])["Jenis"]) if not hf_df.empty else []

        st.session_state["hf_filter_po_ms"] = [v for v in cur_po if v in hf_po_opts]
        st.session_state["hf_filter_warna_ms"] = [v for v in cur_wrn if v in hf_warna_opts]
        st.session_state["hf_filter_origin_ms"] = [v for v in cur_ori if v in hf_origin_opts]
        st.session_state["hf_filter_jenis_ms"] = [v for v in cur_jns if v in hf_jenis_opts]

        hf_c1, hf_c2, hf_c3, hf_c4, hf_c5 = st.columns([1.8, 1.8, 1.3, 1.2, 0.7], vertical_alignment="bottom")
        sel_hf_po = hf_c1.multiselect("Filter No PO", hf_po_opts, key="hf_filter_po_ms", placeholder="Semua No PO")
        sel_hf_warna = hf_c2.multiselect("Filter Warna", hf_warna_opts, key="hf_filter_warna_ms", placeholder="Semua Warna")
        sel_hf_origin = hf_c3.multiselect("Filter Origin", hf_origin_opts, key="hf_filter_origin_ms", placeholder="Semua Origin")
        sel_hf_jenis = hf_c4.multiselect("Filter Jenis", hf_jenis_opts, key="hf_filter_jenis_ms", placeholder="Semua Jenis")
        if hf_c5.button("Reset", key="hf_reset_filters", use_container_width=True):
            for k in ("hf_filter_po_ms", "hf_filter_warna_ms", "hf_filter_origin_ms", "hf_filter_jenis_ms", "hf_tls_active_statuses"):
                st.session_state[k] = []
            st.rerun()

        hf_base_view = filter_hf_subset(hf_df, sel_hf_po, sel_hf_warna, sel_hf_origin, sel_hf_jenis)
        cnt_hijau = int(hf_base_view["TLS_Hijau"].sum()) if not hf_base_view.empty else 0
        cnt_orange = int(hf_base_view["TLS_Orange"].sum()) if not hf_base_view.empty else 0
        cnt_merah = int(hf_base_view["TLS_Merah"].sum()) if not hf_base_view.empty else 0

        active_statuses = list(st.session_state["hf_tls_active_statuses"])
        hf_view = hf_base_view.copy()
        if active_statuses and not hf_view.empty:
            mask = pd.Series(False, index=hf_view.index)
            if "Hijau" in active_statuses:
                mask = mask | hf_view["TLS_Hijau"]
            if "Orange" in active_statuses:
                mask = mask | hf_view["TLS_Orange"]
            if "Merah" in active_statuses:
                mask = mask | hf_view["TLS_Merah"]
            hf_view = hf_view[mask]

        def _toggle_tls_status(name: str):
            cur = list(st.session_state["hf_tls_active_statuses"])
            if name in cur:
                cur.remove(name)
            else:
                cur.append(name)
            st.session_state["hf_tls_active_statuses"] = cur
            st.rerun()

        pill_items = []
        if not hf_view.empty:
            dg_pct_vals = [n for v in hf_view["Downgrade Pct"] if (n := parse_pct_optional(v)) is not None]
            dg_pct_disp = format_pct_num(sum(dg_pct_vals) / len(dg_pct_vals)) if dg_pct_vals else "0,00%"
            pill_items.append(f'<span class="hf-defect-pill hf-downgrade-pill">Downgrade: {dg_pct_disp}</span>')

            ug_pct_vals = [n for v in hf_view["Upgrade Pct"] if (n := parse_pct_optional(v)) is not None]
            ug_pct_disp = format_pct_num(sum(ug_pct_vals) / len(ug_pct_vals)) if ug_pct_vals else "0,00%"
            pill_items.append(f'<span class="hf-defect-pill hf-upgrade-pill">Upgrade: {ug_pct_disp}</span>')

            for col_key, _chart_title, _color in HF_CHART_SPECS[3:]:
                vals = [n for v in hf_view[col_key] if (n := parse_pct_optional(v)) is not None]
                if vals:
                    avg_v = sum(vals) / len(vals)
                    if avg_v >= 5.0:
                        pill_items.append(f'<span class="hf-defect-pill">{col_key}: {format_pct_num(avg_v)}</span>')

        defect_pills_html = f'<div class="hf-defect-alert-wrap">{"".join(pill_items)}</div>' if pill_items else ""

        with st.container(key="hf_status_bar"):
            c_g, c_o, c_r, c_def = st.columns([0.7, 0.7, 0.7, 7.9], vertical_alignment="center")
            with c_g:
                k_g = "btn_tls_hijau_on" if "Hijau" in active_statuses else "btn_tls_hijau_off"
                if st.button(f"Hijau: {format_int(cnt_hijau)}", key=k_g):
                    _toggle_tls_status("Hijau")
            with c_o:
                k_o = "btn_tls_orange_on" if "Orange" in active_statuses else "btn_tls_orange_off"
                if st.button(f"Orange: {format_int(cnt_orange)}", key=k_o):
                    _toggle_tls_status("Orange")
            with c_r:
                k_r = "btn_tls_merah_on" if "Merah" in active_statuses else "btn_tls_merah_off"
                if st.button(f"Merah: {format_int(cnt_merah)}", key=k_r):
                    _toggle_tls_status("Merah")
            with c_def:
                if defect_pills_html:
                    st.markdown(defect_pills_html, unsafe_allow_html=True)

        st.markdown(render_tls_hasil_finish_table_html(hf_view), unsafe_allow_html=True)

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        with st.expander("Tren Persentase Hasil Finish & Defect (19 Grafik Line Chart)", expanded=False):
            for i in range(0, len(HF_CHART_SPECS), 3):
                for col, (col_key, chart_title, line_color) in zip(st.columns(3), HF_CHART_SPECS[i : i + 3]):
                    with col:
                        render_gudang_line_chart(hf_view, col_key, chart_title, line_color)
                if i + 3 < len(HF_CHART_SPECS):
                    st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)

    with tab_trace:
        if hf_err:
            st.error(hf_err)

        tr_col1, tr_col2 = st.columns([4.5, 5.5], vertical_alignment="bottom")
        with tr_col1:
            trace_po_opts = unique_exact_opts_multi(hf_df["No PO"]) if not hf_df.empty else []
            if "hf_trace_multi_po" not in st.session_state or not isinstance(st.session_state["hf_trace_multi_po"], list):
                st.session_state["hf_trace_multi_po"] = []
            st.session_state["hf_trace_multi_po"] = [v for v in st.session_state["hf_trace_multi_po"] if v in trace_po_opts]
            trace_pos = st.multiselect("Traceability PO (Pilih 1 atau beberapa No PO dari TLS)", trace_po_opts, key="hf_trace_multi_po", placeholder="Pilih No PO...")
        with tr_col2:
            if not trace_pos:
                st.caption("Pilih satu atau beberapa **No PO** untuk melihat ringkasan status, rata-rata defect, dan penelusuran asal PO.")
            elif len(trace_pos) > 1:
                st.caption(f"Menampilkan gabungan **{len(trace_pos)} PO**. Status TLS & Kewajaran diset **`-`**, metrik persen dihitung **Average**.")

        if trace_pos:
            po_title_str = ", ".join(trace_pos)
            st.markdown(render_trace_scorecards_html(hf_df, trace_pos), unsafe_allow_html=True)
            defect_items, defect_err = load_tls_defect_metrics(trace_pos)
            st.markdown(f'<div class="trace-section-title" style="margin-top:12px;">Analisa Defect Hasil Finish{" (Average % & Total SF)" if len(trace_pos) > 1 else ""} ({po_title_str})</div>', unsafe_allow_html=True)
            if defect_err:
                st.warning(defect_err)
            st.markdown(render_defect_scorecards_html(defect_items), unsafe_allow_html=True)

            t1_rows, t1_err = lookup_tabel_1_po_retanning(trace_pos)
            t2_rows, t2_sheet, t2_err = lookup_tabel_2_tc_wb(trace_pos)
            col_t1, col_t2 = st.columns([8.2, 3.8], vertical_alignment="top")
            with col_t1:
                st.markdown(f'<div class="trace-section-title">Tabel 1 — Info PO Retanning ({po_title_str})</div>', unsafe_allow_html=True)
                if t1_err:
                    st.warning(t1_err)
                st.markdown(render_simple_trace_table_html(["No PO", "Artikel", "Origin", "Jenis", "Grade Finish", "Thickness", "Size", "Lembar", "SF"], t1_rows, max_height=220, compact=True), unsafe_allow_html=True)
            with col_t2:
                st.markdown(f'<div class="trace-section-title">Asal PO Tanning{f" • {t2_sheet}" if t2_sheet and t2_sheet != "-" else ""}</div>', unsafe_allow_html=True)
                if t2_err:
                    st.warning(t2_err)
                st.markdown(render_tabel_2_chips_html(t2_rows), unsafe_allow_html=True)

            t3_keys = list(dict.fromkeys([row[1] for row in t2_rows if len(row) > 1 and str(row[1]).strip() not in ("", "-")]))
            st.markdown(f'<div class="trace-section-title" style="margin-top:14px;">Tabel 3 — Rekap PO Tanning ({", ".join(t3_keys) if t3_keys else "-"})</div>', unsafe_allow_html=True)
            t3_rows, t3_err = lookup_tabel_3_rekap_po_tanning(t3_keys)
            if t3_err:
                st.warning(t3_err)
            st.markdown(render_simple_trace_table_html(["No. TC", "Warna", "Origin", "Grade Pickle", "Thickness", "Size", "Lembar", "SF"], t3_rows), unsafe_allow_html=True)

            hist_df, hist_errors = load_historis_tls_data()
            for err_msg in hist_errors:
                st.warning(err_msg)
            t1_pks = list(dict.fromkeys([row[0] for row in t1_rows if row and str(row[0]).strip()])) or trace_pos
            t3_pks = list(dict.fromkeys([row[0] for row in t3_rows if row and str(row[0]).strip()])) or t3_keys
            t4_items = collect_tabel_4_tls_items(hist_df, t1_pks, t3_pks)
            st.markdown(f'<div class="trace-section-title" style="margin-top:14px;">Tabel 4 — Rekap TLS &amp; Remark (PO Retanning &amp; PO Tanning) • {len(t4_items)} temuan</div>', unsafe_allow_html=True)
            st.markdown(render_tabel_4_tls_cards_html(t4_items), unsafe_allow_html=True)

            # --- ROUTING PROSES: TC (OPSIONAL) -> SHAVING RETANNING -> RETANNING -> HANGING ---
            po_to_tcs: dict[str, list[str]] = {}
            for row in t2_rows:
                if len(row) >= 2:
                    pk_ret, no_tc = str(row[0]).strip(), str(row[1]).strip()
                    if pk_ret and no_tc and no_tc != "-":
                        po_to_tcs.setdefault(norm_po_key(pk_ret), []).append(no_tc)

            tc_by_po, tc_proc_errs = lookup_traceability_tc(po_to_tcs)
            shav_by_po, shav_proc_err = lookup_traceability_shaving_retanning(t1_pks)
            ret_proc_items, ret_proc_err = lookup_traceability_retanning(t1_pks)
            hang_proc_items, hang_proc_err = lookup_traceability_hanging(t1_pks)
            total_tc_cnt = sum(len(v) for v in tc_by_po.values())
            total_shav_cnt = sum(v["row_count"] for v in shav_by_po.values())

            title_flow = (
                "TC &rarr; Shaving Retanning &rarr; Retanning &rarr; Hanging"
                if total_tc_cnt > 0
                else "Shaving Retanning &rarr; Retanning &rarr; Hanging"
            )
            count_parts = (
                ([f"{total_tc_cnt} TC"] if total_tc_cnt > 0 else [])
                + [
                    f"{total_shav_cnt} Shaving",
                    f"{len(ret_proc_items)} Retanning",
                    f"{len(hang_proc_items)} Hanging",
                ]
            )
            st.markdown(
                f'<div class="trace-section-title" style="margin-top:14px;">'
                f'Routing Proses — {title_flow} ({po_title_str}) • '
                f'{" · ".join(count_parts)}'
                f'</div>',
                unsafe_allow_html=True,
            )
            for err_tc in tc_proc_errs:
                st.warning(err_tc)
            if shav_proc_err:
                st.warning(shav_proc_err)
            if ret_proc_err:
                st.warning(ret_proc_err)
            if hang_proc_err:
                st.warning(hang_proc_err)
            st.markdown(
                render_traceability_routing_cards_html(t1_pks, tc_by_po, shav_by_po, ret_proc_items, hang_proc_items),
                unsafe_allow_html=True,
            )


# ==============================================================================
# HALAMAN 1: 1 PAGE VIEW
# ==============================================================================
def get_col_widths(headers: list, has_tls: bool) -> list:
    raw_weights = ([4.2] if has_tls else []) + [COL_WEIGHTS.get(h.lower(), 11.5) for h in headers]
    return [round((w / sum(raw_weights)) * 100, 2) for w in raw_weights]


def get_tls_cell_html(light_val: str, first_col_val: str) -> str:
    s = light_val.strip().upper()
    if "CRITICAL" in s:
        return f'<td class="tls-critical" title="{light_val}">{light_val}</td>'
    if "MAJOR" in s:
        return f'<td class="tls-major" title="{light_val}">{light_val}</td>'
    if "MINOR" in s:
        return f'<td class="tls-minor" title="{light_val}">{light_val}</td>'
    if s or first_col_val.strip():
        return f'<td class="tls-ok" title="{light_val if s else "Normal / Ready"}">{light_val}</td>'
    return f'<td class="tls-blank">{light_val}</td>'


def render_stage_table(block: dict) -> str:
    fdf, headers, has_tls = block["fdf"], block["headers"], block["has_tls"]
    n_data_cols = len(headers)
    has_lot_col = any(h.lower() in LOT_COLS for h in headers)
    html = '<div class="stage-wrapper"><table class="wip-table"><colgroup>' + "".join(f'<col style="width:{w}%;">' for w in get_col_widths(headers, has_tls)) + "</colgroup><thead><tr>"
    if has_tls:
        html += '<th class="hdr-tls">TLS</th>'
    html += (f'<th class="hdr-stage">{block["code"]}</th><th class="hdr-stage" colspan="{max(n_data_cols-1,1)}">{block["name"]}</th>' if block["name"] else f'<th class="hdr-stage" colspan="{n_data_cols}">{block["code"]}</th>') + "</tr><tr>"
    if has_tls:
        html += '<th class="hdr-col">L</th>'
    html += "".join(f'<th class="hdr-col" title="{h}">{COMPACT_LABELS.get(h.lower(), h)}</th>' for h in headers) + '</tr><tr class="sub-row">'
    if has_tls:
        html += "<td></td>"
    count_placed = False
    for idx_h, h in enumerate(headers):
        h_low = h.lower()
        if h_low in LOT_COLS or (not has_lot_col and idx_h == 0 and not count_placed):
            html += f'<td class="cell-num">{format_int(block["partai_cnt"])}</td>'
            count_placed = True
        elif h_low in COUNT_COLS:
            html += f'<td class="cell-num">{format_int(block["qty_sum"])}</td>'
        elif h_low in SQFT_COLS:
            html += f'<td class="cell-num">{format_sqft(block["sqft_sum"])}</td>'
        else:
            html += "<td></td>"
    html += "</tr></thead><tbody>"
    if fdf.empty:
        html += f'<tr><td colspan="{n_data_cols+(1 if has_tls else 0)}" style="color:#C94E4E;font-weight:600;padding:6px;">Kosong / Tidak ada data</td></tr>'
    else:
        for _, row in fdf.iterrows():
            html += "<tr>"
            if has_tls:
                html += get_tls_cell_html(str(row.get("Light", "")), str(row.get(headers[0], "")))
            for h in headers:
                val, h_low = str(row.get(h, "")).strip(), h.lower()
                if h_low in SQFT_COLS:
                    html += f'<td class="cell-num">{format_sqft(parse_num(val))}</td>'
                elif h_low in LOT_COLS or h_low in COUNT_COLS:
                    html += f'<td class="cell-num">{format_int(parse_int_id(val)) if val else ""}</td>'
                elif h_low in {"artikel", "supplier", "arahan", "keterangan"}:
                    html += f'<td class="cell-wrap" title="{val}">{val}</td>'
                else:
                    html += f'<td class="cell-center" title="{val}">{val}</td>'
            html += "</tr>"
    return html + "</tbody></table></div>"


def render_page_1_page_view():
    try:
        blocks, raw_sheet = load_and_parse_1pv()
    except Exception as e:
        st.error(f"Gagal membaca sheet `1 Page View`: {e}")
        st.stop()
    if not blocks:
        st.warning("Struktur tabel belum terbaca dari sheet `1 Page View`.")
        st.stop()
    all_dfs = [b["df"] for b in blocks if not b["df"].empty]
    combined_df = pd.concat(all_dfs, ignore_index=True).fillna("") if all_dfs else pd.DataFrame()
    st.markdown('<div class="dash-banner"><div class="dash-banner-title">1 PAGE VIEW — WIP & STOCK MONITORING</div><div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • Scorecard & Compact Auto-Fit Tables</div></div>', unsafe_allow_html=True)

    f1, f2, f3, f4, f5, f6 = st.columns([2.2, 1.1, 1.0, 1.0, 1.3, 0.9])
    sel_artikel = f1.selectbox("Artikel (C6)", get_unique_opts_ci(combined_df, {"artikel"}))
    sel_origin = f2.selectbox("Origin", get_unique_opts_ci(combined_df, {"origin"}))
    sel_jenis = f3.selectbox("Jenis (C8)", get_unique_opts_ci(combined_df, {"jenis"}))
    sel_grade = f4.selectbox("Grade (C7)", get_unique_opts_ci(combined_df, {"grade", "grade finish"}))
    sel_spo = f5.selectbox("SPO", get_unique_opts_ci(combined_df, {"spo"}))
    cols_per_row = f6.selectbox("Kolom", [2, 3, 4], index=1)

    is_unfiltered = all(x == "Semua" for x in (sel_artikel, sel_origin, sel_jenis, sel_grade, sel_spo))
    filter_pairs = [(sel_artikel, {"artikel"}), (sel_origin, {"origin"}), (sel_jenis, {"jenis"}), (sel_grade, {"grade", "grade finish"}), (sel_spo, {"spo"})]
    filtered_blocks = []
    for b in blocks:
        fdf = apply_exact_filters(b["df"], filter_pairs)
        has_lot_col = any(h.lower() in LOT_COLS for h in b["headers"])
        partai_cnt = b["sheet_sub_lot"] if (is_unfiltered and b["sheet_sub_lot"] is not None) else (int(round(float(fdf["_lot_num"].sum()))) if (has_lot_col and not fdf.empty) else len(fdf))
        sqft_sum = b["sheet_sub_sqft"] if (is_unfiltered and b["sheet_sub_sqft"] is not None) else (float(fdf["_sqft_num"].sum()) if not fdf.empty else 0.0)
        filtered_blocks.append({**b, "fdf": fdf, "partai_cnt": partai_cnt, "sqft_sum": sqft_sum, "qty_sum": float(fdf["_qty_num"].sum()) if not fdf.empty else 0.0})

    collect_kw = lambda blks, kws: [b for b in blks if any(k in f"{b['code']} {b['name']}".lower() for k in kws)]
    def collect_range(blks, start_kws, end_kws, fb_kws):
        s_i = e_i = None
        for i, b in enumerate(blks):
            lbl = f"{b['code']} {b['name']}".lower()
            if s_i is None and any(k in lbl for k in start_kws):
                s_i = i
            if any(k in lbl for k in end_kws):
                e_i = i
        out, seen = [], set()
        if s_i is not None and e_i is not None and s_i <= e_i:
            for i in range(s_i, e_i + 1):
                seen.add(i)
                out.append(blks[i])
        for i, b in enumerate(blks):
            if i not in seen and any(k in f"{b['code']} {b['name']}".lower() for k in fb_kws):
                seen.add(i)
                out.append(b)
        return out

    k_lot_c15 = parse_int_id(raw_sheet.iat[14, 2]) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 2 else 0
    k_sqft_d15 = float(parse_num(raw_sheet.iat[14, 3])) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 3 else 0.0
    k_blks = collect_kw(filtered_blocks, ["kontainer", "container"])
    sc4 = collect_kw(filtered_blocks, ["stock pickle", "pickle siap turun"])
    sc5 = collect_range(filtered_blocks, ["stock depickle", "depickle"], ["pilling tanning"], ["depickle", "tanning proses", "pilling tanning", "t-1", "t-2", "t-3", "t-4", "t-5"])
    sc6 = collect_kw(filtered_blocks, ["wip tc", "siap turun po retanning"])
    sc7 = collect_range(filtered_blocks, ["stock retanning"], ["hanging"], ["stock retanning", "milling retanning", "retanning", "sammying", "setting", "vacuum", "hanging"])
    sc8 = [b for b in collect_range(filtered_blocks, ["milling"], ["toggle"], ["milling", "staking", "buffing", "dedusting", "toggle"]) if b["code"] not in {x["code"] for x in sc7}]
    sc9 = collect_kw(filtered_blocks, ["f-1", "f-2", "general check", "measuring"])
    sc10 = collect_kw(filtered_blocks, ["gudang"])
    stage_scorecards = [
        {"title": "Kontainer", "lot": sum(b["partai_cnt"] for b in k_blks) if (not is_unfiltered and k_blks) else k_lot_c15, "sqft": sum(b["sqft_sum"] for b in k_blks) if (not is_unfiltered and k_blks) else k_sqft_d15, "sub": "Sel C15 & D15"},
        {"title": "Pickle", "lot": sum(b["partai_cnt"] for b in sc4), "sqft": sum(b["sqft_sum"] for b in sc4), "sub": "Stock Pickle + Siap Turun"},
        {"title": "Tanning", "lot": sum(b["partai_cnt"] for b in sc5), "sqft": sum(b["sqft_sum"] for b in sc5), "sub": "Stock Depickle s/d Pilling Tanning"},
        {"title": "TC", "lot": sum(b["partai_cnt"] for b in sc6), "sqft": sum(b["sqft_sum"] for b in sc6), "sub": "WIP TC + Siap Turun PO Retanning"},
        {"title": "Retanning", "lot": sum(b["partai_cnt"] for b in sc7), "sqft": sum(b["sqft_sum"] for b in sc7), "sub": "Stock Retanning s/d Hanging"},
        {"title": "Dry Mechanic", "lot": sum(b["partai_cnt"] for b in sc8), "sqft": sum(b["sqft_sum"] for b in sc8), "sub": "Milling s/d Toggle"},
        {"title": "Finishing", "lot": sum(b["partai_cnt"] for b in sc9), "sqft": sum(b["sqft_sum"] for b in sc9), "sub": "F-1..F-7 / General Check + Measuring"},
        {"title": "Gudang", "lot": sum(b["partai_cnt"] for b in sc10), "sqft": sum(b["sqft_sum"] for b in sc10), "sub": "Gudang"},
    ]
    t1, t2 = st.columns(2)
    t1.markdown(f'<div class="sc-main-box"><div class="sc-main-title">Total Lot</div><div class="sc-main-val">{format_int(sum(i["lot"] for i in stage_scorecards))} Lot</div><div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div></div>', unsafe_allow_html=True)
    t2.markdown(f'<div class="sc-main-box" style="border-left-color:#B7DABB;"><div class="sc-main-title">Total Sqft</div><div class="sc-main-val">{format_sqft(sum(i["sqft"] for i in stage_scorecards))}</div><div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div></div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    for r_start in range(0, len(stage_scorecards), 4):
        for col, sc in zip(st.columns(4), stage_scorecards[r_start : r_start + 4]):
            col.markdown(f'<div class="sc-stage-box"><div class="sc-stage-title">{sc["title"]}</div><div class="sc-stage-sqft">{format_sqft(sc["sqft"])}</div><div class="sc-stage-lot">{format_int(sc["lot"])} Lot</div><div class="sc-stage-sub">{sc["sub"]}</div></div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    for i in range(0, len(filtered_blocks), cols_per_row):
        for col, blk in zip(st.columns(cols_per_row), filtered_blocks[i : i + cols_per_row]):
            col.markdown(render_stage_table(blk), unsafe_allow_html=True)


# ==============================================================================
# FLOATING CHATBOT: DOMBING & CHAT USER
# ==============================================================================
DEPT_EMAIL_MAP = {"Tim Retanning Huni": "retanning.ccb01@gmail.com", "Tim Retanning Putih": "retanning.ccb03@gmail.com", "Tim Retanning Warna": "retanning.ccb02@gmail.com", "Tim Tanning Huni": "tanning.ccb01@gmail.com", "Tim Tanning Kayu": "tanning.ccb02@gmail.com", "Tim Shaving": "shaving.ccb@gmail.com", "Tim Finishing": "finishing.ccb@gmail.com", "Tim Fleshing": "fleshing.ccb@gmail.com"}
MANUAL_OPTION = "Lainnya (Ketik Email Manual)"
TWO_WAY_TAB = "Chat 2 Arah"
CHAT_STEPS = [("nama", "Haloo!, Saya teman jauhnya ELON, siapa kamu ?"), ("bagian", "Kamu dari bagian mana?"), ("po_partai", "Pasti ada masalah ya? tulis nomor partai-nya dulu ya kalau tidak ada kasih strip aja"), ("keluhan", "Apa yang terjadi ?"), ("dari_siapa", "Untuk siapa ini?"), ("email_tujuan", "Mau Saya kirim ke tim mana? Bisa pilih lebih dari satu, atau ketik manual jika tidak ada di daftar yaa!")]


def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def reset_chatbot():
    st.session_state["cb_step"], st.session_state["cb_data"], st.session_state["cb_messages"] = 0, {}, [{"role": "assistant", "content": CHAT_STEPS[0][1]}]


def init_chatbot_state():
    if "cb_step" not in st.session_state:
        reset_chatbot()
    if "room_user" not in st.session_state:
        st.session_state["room_user"] = None


def get_gsheet_workbook():
    sa_info, log_sheet_id = st.secrets.get("gsheet_service_account", None), st.secrets.get("gsheet_log", {}).get("sheet_id", "")
    if not sa_info or not log_sheet_id:
        return None, "Kredensial Google Sheets belum diset di `secrets.toml`."
    import gspread
    return gspread.service_account_from_dict(dict(sa_info)).open_by_key(log_sheet_id), ""


def send_complaint_email(data: dict) -> tuple[bool, str]:
    try:
        cfg = st.secrets.get("email", None)
        if not cfg:
            return False, "Konfigurasi `[email]` belum ada di `secrets.toml`."
        recipients = list(dict.fromkeys([e.strip() for e in data.get("email_tujuan", "").split(",") if e.strip()]))
        if not recipients or any(not is_valid_email(e) for e in recipients):
            return False, "Alamat email tujuan tidak valid."
        msg = MIMEMultipart()
        msg["From"], msg["To"] = cfg["sender"], ", ".join(recipients)
        msg["Subject"] = f"[ASI Tannery] Laporan Keluhan - {data.get('po_partai','-')} ({data.get('bagian','-')})"
        msg.attach(MIMEText(f"Waktu: {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\nPelapor: {data.get('nama','-')}\nBagian: {data.get('bagian','-')}\nPO/Partai: {data.get('po_partai','-')}\nUntuk Siapa: {data.get('dari_siapa','-')}\nTujuan: {data.get('tujuan_label','-')}\nKeluhan:\n{data.get('keluhan','-')}\n", "plain", "utf-8"))
        with smtplib.SMTP_SSL(cfg.get("smtp_host", "smtp.gmail.com"), int(cfg.get("smtp_port", 465)), timeout=15) as s:
            s.login(cfg["sender"], cfg["app_password"])
            s.send_message(msg)
        return True, f"Terkirim ke {', '.join(recipients)}"
    except Exception as e:
        return False, f"Gagal kirim email: {e}"


def archive_to_gsheet(data: dict) -> tuple[bool, str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None:
            return False, err
        import gspread
        tab = st.secrets.get("gsheet_log", {}).get("tab_name", "Log Keluhan")
        try:
            ws = sh.worksheet(tab)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=tab, rows=1000, cols=8)
            ws.append_row(["Timestamp", "Nama Pelapor", "Bagian", "Nomor PO/Partai", "Keluhan", "Email Tujuan", "Status", "Untuk Siapa"])
        ws.append_row([f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}", data.get("nama", "-"), data.get("bagian", "-"), data.get("po_partai", "-"), data.get("keluhan", "-"), data.get("email_tujuan", "-"), "OPEN", data.get("dari_siapa", "-")])
        return True, f"Tersimpan di `{tab}`"
    except Exception as e:
        return False, f"Gagal arsip: {e}"


@st.cache_data(ttl=5, show_spinner=False)
def load_two_way_messages() -> tuple[list[dict], str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None:
            return [], err
        import gspread
        try:
            ws = sh.worksheet(TWO_WAY_TAB)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=TWO_WAY_TAB, rows=2000, cols=4)
            ws.append_row(["Timestamp", "Nama", "Bagian", "Pesan"])
            return [], ""
        return ws.get_all_records()[-80:], ""
    except Exception as e:
        return [], f"Gagal memuat chat: {e}"


def append_two_way_message(nama: str, bagian: str, pesan: str) -> tuple[bool, str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None:
            return False, err
        import gspread
        try:
            ws = sh.worksheet(TWO_WAY_TAB)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=TWO_WAY_TAB, rows=2000, cols=4)
            ws.append_row(["Timestamp", "Nama", "Bagian", "Pesan"])
        ws.append_row([f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}", nama, bagian, pesan])
        load_two_way_messages.clear()
        return True, ""
    except Exception as e:
        return False, f"Gagal mengirim: {e}"


@st.dialog("Dombing • Lapor Kendala")
def open_dombing_dialog():
    init_chatbot_state()
    img_html = f'<img class="cb-header-img" src="{MASCOT_IMG_URL}">' if MASCOT_IMG_URL else ""
    st.markdown(f'<div class="cb-header">{img_html}<div>Dombing<small>Teman Jauh ELON • Lapor Kendala</small></div></div>', unsafe_allow_html=True)
    with st.container(height=320, border=False):
        for msg in st.session_state["cb_messages"]:
            with st.chat_message(msg["role"], avatar=MASCOT_IMG_PATH if msg["role"] == "assistant" else None):
                st.markdown(msg["content"])
    step = st.session_state["cb_step"]
    if step < len(CHAT_STEPS):
        field_key, _ = CHAT_STEPS[step]
        if field_key == "email_tujuan":
            sel_teams = st.multiselect("Pilih Tim Tujuan", list(DEPT_EMAIL_MAP.keys()) + [MANUAL_OPTION], key="cb_multiselect_teams")
            manual_raw = st.text_input("Email Manual (pisahkan koma jika > 1)", key="cb_manual_email_input") if MANUAL_OPTION in sel_teams else ""
            if st.button("Kirim ➜", key="cb_btn_submit_email", use_container_width=True):
                emails, labels = [], []
                for t in sel_teams:
                    if t != MANUAL_OPTION:
                        em = DEPT_EMAIL_MAP[t]
                        if em not in emails:
                            emails.append(em)
                        labels.append(f"{t} ({em})")
                if MANUAL_OPTION in sel_teams:
                    for em in [e.strip() for e in manual_raw.split(",") if e.strip()]:
                        if is_valid_email(em) and em not in emails:
                            emails.append(em)
                            labels.append(em)
                if not emails:
                    st.warning("Pilih minimal 1 tujuan.")
                    return
                st.session_state["cb_data"]["email_tujuan"], st.session_state["cb_data"]["tujuan_label"] = ", ".join(emails), ", ".join(labels)
                st.session_state["cb_messages"].append({"role": "user", "content": ", ".join(labels)})
                d = st.session_state["cb_data"]
                st.session_state["cb_messages"].append({"role": "assistant", "content": f"Periksa kembali:\n- **Nama:** {d.get('nama')}\n- **Bagian:** {d.get('bagian')}\n- **PO/Partai:** {d.get('po_partai')}\n- **Keluhan:** {d.get('keluhan')}\n- **Untuk Siapa:** {d.get('dari_siapa')}\n- **Tujuan:** {d.get('tujuan_label')}"})
                st.session_state["cb_step"] = step + 1
                st.rerun(scope="fragment")
        else:
            with st.form(key=f"cb_form_{step}", clear_on_submit=True):
                txt = st.text_input("Pesan", label_visibility="collapsed", placeholder="Ketik jawaban...")
                if st.form_submit_button("Kirim ➜", use_container_width=True) and txt.strip():
                    st.session_state["cb_data"][field_key] = txt.strip()
                    st.session_state["cb_messages"].append({"role": "user", "content": txt.strip()})
                    st.session_state["cb_step"] = step + 1
                    if step + 1 < len(CHAT_STEPS):
                        st.session_state["cb_messages"].append({"role": "assistant", "content": CHAT_STEPS[step + 1][1]})
                    st.rerun(scope="fragment")
    elif step == len(CHAT_STEPS):
        c1, c2 = st.columns(2)
        if c1.button("✅ Kirim Laporan", use_container_width=True):
            d = st.session_state["cb_data"]
            _, e_msg = send_complaint_email(d)
            _, s_msg = archive_to_gsheet(d)
            st.session_state["cb_messages"].append({"role": "assistant", "content": f"**Selesai!**\n- Email: {e_msg}\n- Arsip: {s_msg}"})
            st.session_state["cb_step"] = len(CHAT_STEPS) + 1
            st.rerun(scope="fragment")
        if c2.button("🔄 Ulangi", use_container_width=True):
            reset_chatbot()
            st.rerun(scope="fragment")
    elif st.button("➕ Buat Laporan Baru", use_container_width=True):
        reset_chatbot()
        st.rerun(scope="fragment")


@st.dialog("Chat User • Tim Tannery")
def open_two_way_chat_dialog():
    init_chatbot_state()
    st.markdown('<div class="cb-header"><div style="font-size:22px;">💬</div><div>Chat User<small>Tab Google Sheets: Chat 2 Arah</small></div></div>', unsafe_allow_html=True)
    user = st.session_state.get("room_user")
    if not user:
        with st.form("tw_id_form"):
            n, b = st.text_input("Nama"), st.text_input("Bagian")
            if st.form_submit_button("Masuk ke Chat ➜", use_container_width=True) and n.strip() and b.strip():
                st.session_state["room_user"] = {"nama": n.strip(), "bagian": b.strip()}
                st.rerun(scope="fragment")
        return
    c1, c2, c3 = st.columns([2.6, 0.9, 1.3], vertical_alignment="center")
    c1.caption(f"**{user['nama']}** ({user['bagian']})")
    if c2.button("↻", key="tw_ref", use_container_width=True):
        load_two_way_messages.clear()
        st.rerun(scope="fragment")
    if c3.button("Ganti", key="tw_chg", use_container_width=True):
        st.session_state["room_user"] = None
        st.rerun(scope="fragment")
    msgs, err = load_two_way_messages()
    if err:
        st.warning(err)
    else:
        with st.container(height=290, border=True):
            for r in msgs:
                with st.chat_message("user" if str(r.get("Nama", "")).strip().lower() == user["nama"].lower() else "assistant"):
                    st.markdown(f"**{r.get('Nama','-')}** · *{r.get('Bagian','-')}*  \n{r.get('Pesan','')}")
    with st.form("tw_send_form", clear_on_submit=True):
        cm, cb = st.columns([4, 1.2])
        p, s = cm.text_input("Pesan", label_visibility="collapsed", placeholder="Ketik pesan..."), cb.form_submit_button("Kirim", use_container_width=True)
    if s and p.strip():
        ok, em = append_two_way_message(user["nama"], user["bagian"], p.strip())
        if ok:
            st.rerun(scope="fragment")
        else:
            st.error(em)


def render_floating_chatbot():
    init_chatbot_state()
    with st.popover(" ", use_container_width=False):
        st.markdown('<div class="cb-header"><div style="font-size:20px;">🐑</div><div>Pilih Menu Chat<small>Dombing Bot atau Chat User</small></div></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button("🤖 Chat Dombing", key="menu_open_dombing", use_container_width=True):
            st.session_state["open_dialog_now"] = "dombing"
            st.rerun()
        if c2.button("💬 Chat User", key="menu_open_two_way", use_container_width=True):
            st.session_state["open_dialog_now"] = "two_way"
            st.rerun()


if selected_page == "Overview WIP":
    render_page_overview_wip()
else:
    render_page_1_page_view()

render_floating_chatbot()
_target = st.session_state.pop("open_dialog_now", None)
if _target == "dombing":
    open_dombing_dialog()
elif _target == "two_way":
    open_two_way_chat_dialog()
