import base64
import datetime
import re
import smtplib
import urllib.parse
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ASI Tannery - 1 Page View & Historis PO Retanning",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1SWR-BNKIWcPttwikJFJBcNmZAHJez_CuFXIMwz_W4_g"
SHEET_1PV = "1 Page View"
GID_1PV = "1131837077"
EXPORT_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID_1PV}"
GVIZ_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_1PV)}"

SHEET_PO_RET = "PO RETANNING"
GVIZ_PO_RET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_PO_RET)}"


# --- HELPER GAMBAR LOKAL ---
def find_local_image(filename: str) -> Path | None:
    for candidate in (Path(__file__).parent / filename, Path(filename)):
        if candidate.exists():
            return candidate
    return None


@st.cache_data(show_spinner=False)
def get_refresh_icon_url(filename: str = "Refresh Symbol.png") -> str:
    img_path = find_local_image(filename)
    if img_path:
        return f"data:image/png;base64,{base64.b64encode(img_path.read_bytes()).decode()}"
    return (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
        "stroke='%23000000' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>"
        "<path d='M21 12a9 9 0 1 1-2.64-6.36L21 8'/><polyline points='21 3 21 8 16 8'/></svg>"
    )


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


REFRESH_ICON_URL = get_refresh_icon_url("Refresh Symbol.png")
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

    /* Sidebar */
    section[data-testid="stSidebar"] {{ background-color: #F4F6F8 !important; border-right: 1px solid #DCE2E6; }}
    section[data-testid="stSidebar"] > div:first-child {{ padding: 1.2rem 0.9rem 0 0.9rem; }}
    .sb-header-title {{ font-size: 19px; font-weight: 800; color: #4A1414; margin: 0 0 18px 0; line-height: 1.2; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{ display: flex !important; flex-direction: column !important; height: 100dvh !important; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{ flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; padding-bottom: 14px !important; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"],
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ flex: 1 1 auto !important; display: flex !important; flex-direction: column !important; }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.2rem !important; }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:has([data-testid="stHorizontalBlock"]) {{ margin-top: auto !important; width: 100% !important; }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {{ border-top: 1.5px solid #DCE2E6 !important; padding: 10px 0 4px 0 !important; align-items: center !important; gap: 0.45rem !important; background-color: #F4F6F8 !important; }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{ background: transparent !important; color: #3A2525 !important; border: none !important; border-bottom: 1px solid #D0D7DE !important; border-radius: 0 !important; box-shadow: none !important; font-weight: 600 !important; font-size: 13.5px !important; padding: 0.72rem 0.2rem !important; min-height: 44px !important; margin: 0 0 4px 0 !important; text-align: left !important; justify-content: flex-start !important; width: 100% !important; }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] > div,
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] p {{ text-align: left !important; width: 100% !important; margin: 0 !important; }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{ color: #C94E4E !important; border-bottom-color: #C94E4E !important; }}
    .sb-active-card {{ border-bottom: 2px solid #C94E4E; padding: 0.72rem 0.2rem; min-height: 44px; margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center; }}
    .sb-active-text {{ font-size: 13.5px; font-weight: 800; color: #4A1414; }}
    .sb-active-badge {{ background-color: #C94E4E; color: #FFF; font-size: 9.5px; font-weight: 800; padding: 2px 6px; border-radius: 4px; }}
    .sb-footer-box {{ padding: 4px 2px; font-size: 11.5px; color: #5C3A3A; }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
        background: transparent url("{REFRESH_ICON_URL}") center/18px 18px no-repeat !important;
        border: none !important; box-shadow: none !important; border-radius: 50% !important;
        width: 28px !important; height: 28px !important; min-height: 28px !important; padding: 0 !important;
        color: transparent !important; transition: transform 0.35s ease !important;
    }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover,
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:hover {{ background-color: rgba(0,0,0,0.06) !important; transform: rotate(180deg); }}

    /* Banner Overview & Divider */
    .overview-banner-box {{ width: 100%; margin-bottom: 10px; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 6px rgba(74,20,20,0.14); line-height: 0; }}
    .overview-banner-box img {{ width: 100%; height: 180px; display: block; object-fit: cover; object-position: 50% 22%; }}
    .sc-row-divider {{ height: 1px; width: 100%; border: none; background: linear-gradient(90deg, transparent 0%, #B8C2CC 15%, #B8C2CC 85%, transparent 100%); box-shadow: 0 2px 5px rgba(74,20,20,0.16); margin: 8px 0 14px 0; }}

    /* Top Summary Strip (Filter Kiri + Total KPI Kanan) */
    .ov-summary-grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; height: 100%; align-items: stretch; }}
    .ov-sum-card {{
        background: #FFFFFF;
        border-radius: 9px;
        padding: 8px 10px;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-height: 70px;
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    .ov-sum-lbl {{ font-size: 9.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.35px; line-height: 1.15; }}
    .ov-sum-val {{ font-size: 16px; font-weight: 900; margin-top: 4px; font-variant-numeric: tabular-nums; line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .ov-sum-po {{ border: 1.5px solid #111111; border-top: 3.5px solid #111111; color: #111111; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.32); }}
    .ov-sum-sqft {{ border: 1.5px solid #111111; border-top: 3.5px solid #111111; color: #111111; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.32); }}
    .ov-sum-minor {{ border: 1.5px solid #C9A21A; border-top: 3.5px solid #C9A21A; color: #6E5200; background: linear-gradient(180deg, #FFFDF2 0%, #FCF3C7 100%); box-shadow: 0 4px 12px rgba(201, 162, 26, 0.38); }}
    .ov-sum-major {{ border: 1.5px solid #D97724; border-top: 3.5px solid #D97724; color: #7C350B; background: linear-gradient(180deg, #FFF7F0 0%, #FDE0C4 100%); box-shadow: 0 4px 12px rgba(217, 119, 36, 0.38); }}
    .ov-sum-critical {{ border: 1.5px solid #C93B3B; border-top: 3.5px solid #C93B3B; color: #7A1C1C; background: linear-gradient(180deg, #FFF5F5 0%, #FAD4D4 100%); box-shadow: 0 4px 12px rgba(201, 59, 59, 0.38); }}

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

    /* Dropdown List PO Problem */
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
    .badge-tls-critical {{ background: #C93B3B; color: #FFF; font-weight: 800; padding: 1.5px 5px; border-radius: 8px; font-size: 8.8px; white-space: nowrap; }}
    .badge-tls-major {{ background: #D97724; color: #FFF; font-weight: 800; padding: 1.5px 5px; border-radius: 8px; font-size: 8.8px; white-space: nowrap; }}
    .badge-tls-minor {{ background: #F4D03F; color: #3E2723; font-weight: 800; padding: 1.5px 5px; border-radius: 8px; font-size: 8.8px; white-space: nowrap; }}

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

    /* Tabel 1 Page View */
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

    /* Tabel Historis PO Retanning */
    .hist-wrapper {{ width: 100%; max-height: 72vh; overflow: auto; border: 1.5px solid #4A1414; border-radius: 8px; background: #FFF; }}
    table.hist-table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
    table.hist-table th, table.hist-table td {{ border: 1px solid #4A1414; padding: 4px 6px; text-align: center; }}
    table.hist-table thead th {{ position: sticky; z-index: 2; }}
    table.hist-table thead tr:nth-child(1) th {{ top: 0; background: #4A1414; color: #F8FCAC; font-weight: 800; }}
    table.hist-table thead tr:nth-child(2) th {{ top: 25px; background: #F8FCAC; color: #4A1414; font-weight: 800; }}
    table.hist-table th.sticky-po, table.hist-table td.sticky-po {{ position: sticky; left: 0; z-index: 3; min-width: 135px; font-weight: 800; }}
    table.hist-table thead th.sticky-po {{ z-index: 4; background: #C94E4E !important; color: #FFF !important; }}
    table.hist-table tbody td.sticky-po {{ background: #FFFDF5; color: #4A1414; white-space: nowrap; }}
    .hist-tls-critical, .hist-tls-major, .hist-tls-problem {{ background: #C94E4E !important; color: #FFF !important; font-weight: 800; }}
    .hist-tls-minor {{ background: #F4D03F !important; color: #4A1414 !important; font-weight: 800; }}
    .hist-tls-potential {{ background: #F39C12 !important; color: #FFF !important; font-weight: 800; }}
    .hist-tls-ok {{ background: #B7DABB !important; color: #4A1414 !important; font-weight: 700; }}
    .cell-remark {{ text-align: left !important; min-width: 140px; max-width: 240px; }}
    .cell-empty {{ color: #C5B3B3; }}
    hr {{ border: none; border-top: 2px solid #B7DABB; margin: 0.45rem 0 0.75rem 0; }}

    /* Tabs Overview */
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
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview WIP"

PAGES = [
    ("Overview WIP", "Overview WIP"),
    ("1 Page View", "1 Page View"),
    ("Historis PO Retanning", "Historis PO Retanning"),
]

with st.sidebar:
    st.markdown('<div class="sb-header-title">ASI TANNERY WIP MONITORING</div>', unsafe_allow_html=True)
    for page_key, page_label in PAGES:
        if st.session_state["active_page"] == page_key:
            st.markdown(
                f'<div class="sb-active-card"><span class="sb-active-text">{page_label}</span>'
                f'<span class="sb-active-badge">AKTIF</span></div>',
                unsafe_allow_html=True,
            )
        elif st.button(page_label, key=f"nav_{page_key}", type="secondary", use_container_width=True):
            st.session_state["active_page"] = page_key
            st.rerun()

    sb_col_info, sb_col_btn = st.columns([4.2, 1.0], vertical_alignment="center")
    with sb_col_info:
        st.markdown('<div class="sb-footer-box"><b>ASI Tannery WIP Data</b></div>', unsafe_allow_html=True)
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


def format_sqft(val: float) -> str:
    return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def format_int(val: float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


def col_to_idx_0(col_letter: str) -> int:
    idx = 0
    for ch in col_letter.strip().upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def idx_to_col_letter(idx: int) -> str:
    n, chars = idx + 1, []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(65 + rem))
    return "".join(reversed(chars))


def norm_exact(val) -> str:
    return str(val).strip().lower()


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


def apply_exact_filters(df: pd.DataFrame, filter_pairs: list[tuple[str, set]]) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    for val, cands in filter_pairs:
        if val == "Semua":
            continue
        col = find_col_ci(out, cands)
        if col is None:
            return out.iloc[0:0]
        target = norm_exact(val)
        out = out[out[col].fillna("").astype(str).str.strip().str.lower() == target]
    return out


# ==============================================================================
# PARSER 1 PAGE VIEW
# ==============================================================================
HEADER_KEYWORDS = {
    "partai", "no. partai", "no partai", "lot", "total lot", "container",
    "no container", "no. container", "kontainer", "no kontainer", "no. kontainer",
    "bl", "artikel", "origin", "jenis", "grade", "grade finish", "sqft", "sf",
    "total sqft", "sq.ft", "sq ft", "spo", "lbr", "lembar", "pcs", "qty", "size", "tebal",
    "supplier", "tgl", "tanggal", "eta", "status", "arahan", "keterangan", "ket", "kode",
}
SQFT_COLS = {"sqft", "sf", "total sqft", "sq.ft", "sq ft"}
LOT_COLS = {"total lot", "lot"}
COUNT_COLS = {"lbr", "lembar", "pcs", "qty"}
COMPACT_LABELS = {
    "partai": "Partai", "no. partai": "Partai", "no partai": "Partai",
    "container": "Container", "no container": "Container", "no. container": "Container",
    "kontainer": "Kontainer", "artikel": "Artikel", "origin": "Orig", "jenis": "Jns",
    "grade": "Grd", "grade finish": "Grd", "sqft": "Sqft", "sf": "Sqft",
    "sq.ft": "Sqft", "sq ft": "Sqft", "spo": "SPO",
    "total lot": "Lot", "lot": "Lot", "kode": "Kode", "lbr": "Lbr", "lembar": "Lbr",
    "pcs": "Pcs", "qty": "Qty", "size": "Size", "tebal": "Tbl", "supplier": "Supp",
    "tgl": "Tgl", "tanggal": "Tgl", "eta": "ETA", "status": "Status", "arahan": "Arahan",
    "keterangan": "Ket",
}
COL_WEIGHTS = {
    "partai": 14.5, "no. partai": 14.5, "no partai": 14.5, "container": 16.0,
    "no container": 16.0, "no. container": 16.0, "kontainer": 16.0, "artikel": 26.0,
    "origin": 10.0, "jenis": 9.5, "grade": 8.0, "grade finish": 8.5, "sqft": 14.0,
    "sf": 14.0, "sq.ft": 14.0, "sq ft": 14.0, "spo": 14.5, "total lot": 8.5, "lot": 8.5, "kode": 9.0, "lbr": 9.5,
    "lembar": 9.5, "pcs": 9.5, "qty": 9.5, "size": 10.5, "tebal": 9.5, "supplier": 14.0,
    "tgl": 11.5, "tanggal": 11.5, "eta": 11.5, "status": 12.0, "arahan": 16.0, "keterangan": 15.0,
}


def fetch_raw_1pv_sheet() -> pd.DataFrame:
    for url in (EXPORT_1PV_URL, GVIZ_1PV_URL):
        try:
            df = pd.read_csv(url, header=None, dtype=str).fillna("")
            normalized = df.apply(lambda col: col.astype(str).str.strip().str.lower())
            if (normalized == "partai").any().any():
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


@st.cache_data(ttl=60)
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
                    sheet_sub_lot = int(round(parse_num(cand_val)))
                    break

        records = []
        for dr in range(data_start, n_rows):
            if (dr, c) in title_cells or (dr, c) in anchor_coords:
                break
            row_vals = [str(raw.iat[dr, idx]).strip() for idx in col_indices]
            first_cell = row_vals[0]
            if first_cell.lower() in {"partai", "container", "stock pickle", "pickle siap turun"}:
                break
            if re.match(r"^[A-Z]{1,4}-\d+$", first_cell, re.I):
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
                    lot_val = parse_num(cell_val)
                elif h_low in COUNT_COLS:
                    qty_val = parse_num(cell_val)
            row_dict["_sqft_num"] = sqft_val
            row_dict["_lot_num"] = lot_val
            row_dict["_qty_num"] = qty_val
            records.append(row_dict)

        blocks.append({
            "code": stage_code, "name": stage_name, "has_tls": has_tls,
            "headers": headers, "df": pd.DataFrame(records).fillna(""),
            "row_pos": r, "col_pos": c,
            "sheet_sub_lot": sheet_sub_lot, "sheet_sub_sqft": sheet_sub_sqft,
        })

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
# HALAMAN 0: OVERVIEW WIP (FILTER RAMPING KIRI + TOTAL KPI KANAN)
# ==============================================================================
def build_overview_filter_pool(raw_sheet: pd.DataFrame, blocks: list[dict]) -> pd.DataFrame:
    rows = []
    n_rows, n_cols = raw_sheet.shape

    def safe_cell(r: int, c: int) -> str:
        return str(raw_sheet.iat[r, c]).strip() if (r < n_rows and c < n_cols) else ""

    top_specs = [
        ("K", "N", "M", "Q", "O"),
        ("U", "X", "W", "Z", "Y"),
        ("AD", "AG", "AF", "AI", "AH"),
    ]
    for tls_col, art_col, ori_col, jns_col, sqft_col in top_specs:
        c_tls, c_art, c_ori, c_jns, c_sqft = map(col_to_idx_0, (tls_col, art_col, ori_col, jns_col, sqft_col))
        c_grade = None
        for c_scan in range(max(0, c_tls), min(n_cols, max(c_art, c_ori, c_jns, c_sqft) + 4)):
            if safe_cell(1, c_scan).lower() in {"grade", "grade finish"}:
                c_grade = c_scan
                break
        for r in range(3, min(33, n_rows)):
            art = safe_cell(r, c_art)
            jns = safe_cell(r, c_jns)
            grd = safe_cell(r, c_grade) if c_grade is not None else ""
            if art.startswith("#") or jns.startswith("#") or grd.startswith("#"):
                continue
            if art or jns or grd:
                rows.append({"artikel": art, "grade": grd, "jenis": jns})

    skip_keywords = ("container", "kontainer", "stock pickle", "pickle siap turun")
    for blk in blocks:
        lbl_low = f"{blk['code']} {blk['name']}".strip().lower()
        if any(k in lbl_low for k in skip_keywords):
            continue
        df = blk["df"]
        if df.empty:
            continue
        col_art = find_col_ci(df, {"artikel"})
        col_grd = find_col_ci(df, {"grade", "grade finish"})
        col_jns = find_col_ci(df, {"jenis"})
        for _, row in df.iterrows():
            art = str(row.get(col_art, "")).strip() if col_art else ""
            grd = str(row.get(col_grd, "")).strip() if col_grd else ""
            jns = str(row.get(col_jns, "")).strip() if col_jns else ""
            if art.startswith("#") or jns.startswith("#") or grd.startswith("#"):
                continue
            if art or grd or jns:
                rows.append({"artikel": art, "grade": grd, "jenis": jns})

    if not rows:
        return pd.DataFrame(columns=["artikel", "grade", "jenis"])
    return pd.DataFrame(rows)


def unique_exact_opts(series: pd.Series) -> list[str]:
    seen = {}
    for v in series.fillna("").astype(str).str.strip().unique():
        if v and v.lower() != "nan" and not v.startswith("#"):
            seen.setdefault(v.lower(), v)
    return ["Semua"] + sorted(seen.values(), key=lambda x: x.lower())


def load_tls_scorecard_summary(
    raw: pd.DataFrame,
    title_col: str, lot_col: str, sqft_col: str, tls_col: str,
    artikel_col: str, origin_col: str, jenis_col: str,
    sqft_sum_range: bool = False, row_start: int = 4, row_end: int = 33,
    default_title: str = "Scorecard",
    sel_artikel: str = "Semua", sel_grade: str = "Semua", sel_jenis: str = "Semua",
) -> dict:
    n_rows, n_cols = raw.shape

    def safe_cell(r: int, c: int) -> str:
        return str(raw.iat[r, c]).strip() if (r < n_rows and c < n_cols) else ""

    c_title, c_lot, c_sqft, c_tls = map(col_to_idx_0, (title_col, lot_col, sqft_col, tls_col))
    c_art, c_ori, c_jns = map(col_to_idx_0, (artikel_col, origin_col, jenis_col))
    r0, r1 = row_start - 1, min(row_end, n_rows)

    c_grade = None
    for c_scan in range(max(0, c_tls), min(n_cols, max(c_art, c_ori, c_jns, c_sqft) + 4)):
        if safe_cell(1, c_scan).lower() in {"grade", "grade finish"}:
            c_grade = c_scan
            break

    is_filtered = not (sel_artikel == "Semua" and sel_grade == "Semua" and sel_jenis == "Semua")
    t_art = norm_exact(sel_artikel)
    t_grd = norm_exact(sel_grade)
    t_jns = norm_exact(sel_jenis)

    minor_cnt = major_cnt = critical_cnt = 0
    filtered_lot = 0
    filtered_sqft = 0.0
    problem_list = []

    for r in range(r0, r1):
        art_val = safe_cell(r, c_art)
        ori_val = safe_cell(r, c_ori)
        jns_val = safe_cell(r, c_jns)
        grd_val = safe_cell(r, c_grade) if c_grade is not None else ""
        sqft_val = parse_num(safe_cell(r, c_sqft))
        lot_raw = safe_cell(r, c_lot)
        tls_val = safe_cell(r, c_tls)

        if not any((art_val, ori_val, jns_val, lot_raw, safe_cell(r, c_sqft), tls_val)):
            continue

        if sel_artikel != "Semua" and norm_exact(art_val) != t_art:
            continue
        if sel_jenis != "Semua" and norm_exact(jns_val) != t_jns:
            continue
        if sel_grade != "Semua":
            if c_grade is None or norm_exact(grd_val) != t_grd:
                continue

        if is_filtered:
            lot_num = parse_num(lot_raw)
            filtered_lot += int(round(lot_num)) if lot_num > 0 else 1
            filtered_sqft += sqft_val

        val_up = tls_val.upper()
        if "CRITICAL" in val_up:
            critical_cnt += 1; level, badge_cls, pri = "Critical", "badge-tls-critical", 1
        elif "MAJOR" in val_up:
            major_cnt += 1; level, badge_cls, pri = "Major", "badge-tls-major", 2
        elif "MINOR" in val_up:
            minor_cnt += 1; level, badge_cls, pri = "Minor", "badge-tls-minor", 3
        else:
            continue

        problem_list.append({
            "priority": pri, "status": level, "badge_cls": badge_cls,
            "artikel": art_val or "-", "origin": ori_val or "-",
            "jenis": jns_val or "-", "sqft": sqft_val,
        })

    if is_filtered:
        total_lot = filtered_lot
        total_sqft = filtered_sqft
    else:
        total_lot = int(round(parse_num(safe_cell(2, c_lot))))
        total_sqft = (
            sum(parse_num(safe_cell(r, c_sqft)) for r in range(r0, r1))
            if sqft_sum_range else parse_num(safe_cell(2, c_sqft))
        )

    problem_list.sort(key=lambda x: x["priority"])
    if critical_cnt > 0:
        status_cls, status_lbl = "lvl-critical", "Critical Problem"
    elif major_cnt > 0:
        status_cls, status_lbl = "lvl-major", "Major Problem"
    elif minor_cnt > 0:
        status_cls, status_lbl = "lvl-minor", "Minor Problem"
    else:
        status_cls, status_lbl = "lvl-safe", "Safe"

    return {
        "title": safe_cell(0, c_title) or default_title,
        "total_lot": total_lot, "total_sqft": total_sqft,
        "minor": minor_cnt, "major": major_cnt, "critical": critical_cnt,
        "status_cls": status_cls, "status_lbl": status_lbl,
        "tls_label": "TLS STATUS",
        "show_partai": False,
        "headers": {
            "partai": "Partai",
            "artikel": safe_cell(1, c_art) or "Artikel",
            "origin": safe_cell(1, c_ori) or "Origin",
            "jenis": safe_cell(1, c_jns) or "Jenis",
            "sqft": safe_cell(1, c_sqft) or "Sqft",
        },
        "problem_list": problem_list,
    }


def build_tls_scorecard_from_block(
    block: dict,
    include_partai: bool = True,
    sum_sqft_rows: bool = True,
    is_filtered: bool = False,
    filtered_df: pd.DataFrame | None = None,
) -> dict:
    df = filtered_df if filtered_df is not None else block["df"]
    title = f"{block['code']} — {block['name']}" if block["name"] else block["code"]

    if not is_filtered and block["sheet_sub_lot"] is not None:
        total_lot = block["sheet_sub_lot"]
    elif not df.empty:
        has_lot_col = any(h.lower() in LOT_COLS for h in block["headers"])
        total_lot = int(round(float(df["_lot_num"].sum()))) if has_lot_col else len(df)
    else:
        total_lot = 0

    if is_filtered:
        total_sqft = float(df["_sqft_num"].sum()) if not df.empty else 0.0
    elif sum_sqft_rows and not df.empty:
        total_sqft = float(df["_sqft_num"].sum())
    elif block["sheet_sub_sqft"] is not None:
        total_sqft = block["sheet_sub_sqft"]
    else:
        total_sqft = float(df["_sqft_num"].sum()) if not df.empty else 0.0

    col_partai = find_col_ci(df, {"partai", "no. partai", "no partai"}) if include_partai else None
    col_art = find_col_ci(df, {"artikel"})
    col_ori = find_col_ci(df, {"origin"})
    col_jns = find_col_ci(df, {"jenis"})
    col_sqft = find_col_ci(df, SQFT_COLS)

    minor_cnt = major_cnt = critical_cnt = 0
    problem_list = []
    if not df.empty and "Light" in df.columns:
        for _, row in df.iterrows():
            val_up = str(row.get("Light", "")).strip().upper()
            if "CRITICAL" in val_up:
                critical_cnt += 1; level, badge_cls, pri = "Critical", "badge-tls-critical", 1
            elif "MAJOR" in val_up:
                major_cnt += 1; level, badge_cls, pri = "Major", "badge-tls-major", 2
            elif "MINOR" in val_up:
                minor_cnt += 1; level, badge_cls, pri = "Minor", "badge-tls-minor", 3
            else:
                continue

            sqft_row = float(row.get("_sqft_num", 0.0))
            if sqft_row == 0.0 and col_sqft:
                sqft_row = parse_num(row.get(col_sqft, ""))

            item = {
                "priority": pri,
                "status": level,
                "badge_cls": badge_cls,
                "artikel": str(row.get(col_art, "-")).strip() if col_art else "-",
                "origin": str(row.get(col_ori, "-")).strip() if col_ori else "-",
                "jenis": str(row.get(col_jns, "-")).strip() if col_jns else "-",
                "sqft": sqft_row,
            }
            if include_partai:
                item["partai"] = str(row.get(col_partai, "-")).strip() if col_partai else "-"
            problem_list.append(item)

    problem_list.sort(key=lambda x: x["priority"])
    if critical_cnt > 0:
        status_cls, status_lbl = "lvl-critical", "Critical Problem"
    elif major_cnt > 0:
        status_cls, status_lbl = "lvl-major", "Major Problem"
    elif minor_cnt > 0:
        status_cls, status_lbl = "lvl-minor", "Minor Problem"
    else:
        status_cls, status_lbl = "lvl-safe", "Safe"

    return {
        "title": title,
        "total_lot": total_lot,
        "total_sqft": total_sqft,
        "minor": minor_cnt,
        "major": major_cnt,
        "critical": critical_cnt,
        "status_cls": status_cls,
        "status_lbl": status_lbl,
        "tls_label": "TLS STATUS",
        "show_partai": include_partai,
        "headers": {
            "partai": col_partai or "Partai",
            "artikel": "Artikel",
            "origin": "Origin",
            "jenis": "Jenis",
            "sqft": col_sqft or "Sqft",
        },
        "problem_list": problem_list,
    }


def render_tls_scorecard_html(info: dict) -> str:
    items, hdr = info.get("problem_list", []), info.get("headers", {})
    show_partai = info.get("show_partai", False)

    if not items:
        inline_html = '<div class="sc-tls-safe-note">Tidak ada Minor, Major, maupun Critical Problem.</div>'
    else:
        th_partai = f"<th>{hdr.get('partai', 'Partai')}</th>" if show_partai else ""
        rows_html = ""
        for it in items:
            td_partai = (
                f"<td style='white-space:nowrap;font-weight:700;'>{it.get('partai', '-')}</td>"
                if show_partai else ""
            )
            rows_html += (
                f"<tr>"
                f"<td><span class='{it['badge_cls']}'>{it['status']}</span></td>"
                f"{td_partai}"
                f"<td style='text-align:left;'>{it['artikel']}</td>"
                f"<td>{it['origin']}</td>"
                f"<td>{it['jenis']}</td>"
                f"<td style='text-align:right;white-space:nowrap;'>{format_sqft(it['sqft'])}</td>"
                f"</tr>"
            )
        inline_html = (
            f'<table class="tls-inline-table"><thead><tr>'
            f"<th>TLS</th>{th_partai}"
            f"<th>{hdr.get('artikel','Artikel')}</th><th>{hdr.get('origin','Origin')}</th>"
            f"<th>{hdr.get('jenis','Jenis')}</th><th>{hdr.get('sqft','Sqft')}</th>"
            f"</tr></thead><tbody>{rows_html}</tbody></table>"
        )
    return f"""
    <div class="sc-tls-card {info['status_cls']}">
        <div class="sc-tls-header">
            <span class="sc-tls-title" title="{info['title']}">{info['title']}</span>
            <span class="sc-tls-badge">{info['status_lbl']}</span>
        </div>
        <div class="sc-tls-metrics">
            <div class="sc-tls-metric-box"><div class="sc-tls-metric-lbl">Total Lot</div><div class="sc-tls-metric-val">{format_int(info['total_lot'])}</div></div>
            <div class="sc-tls-metric-box"><div class="sc-tls-metric-lbl">Total Sqft</div><div class="sc-tls-metric-val">{format_sqft(info['total_sqft'])}</div></div>
        </div>
        <div class="sc-tls-divider">{info['tls_label']}</div>
        <div class="sc-tls-counts">
            <div class="sc-tls-pill">Minor<b>{info['minor']}</b></div>
            <div class="sc-tls-pill">Major<b>{info['major']}</b></div>
            <div class="sc-tls-pill">Critical<b>{info['critical']}</b></div>
        </div>
        <details class="sc-tls-details">
            <summary><span class="sc-tls-arrow">▾</span><span>List PO Problem</span></summary>
            <div class="sc-tls-inline-wrap">{inline_html}</div>
        </details>
    </div>
    """


def render_page_overview_wip():
    if BANNER_IMG_URL:
        st.markdown(f'<div class="overview-banner-box"><img src="{BANNER_IMG_URL}" alt="Banner Overview WIP"></div>', unsafe_allow_html=True)

    tab_ringkasan, tab_historis_tls = st.tabs(["Ringkasan 1 Page", "Historis TLS"])

    with tab_ringkasan:
        try:
            blocks, raw_sheet = load_and_parse_1pv()
            pool_df = build_overview_filter_pool(raw_sheet, blocks)

            for k in ("ov_filter_artikel", "ov_filter_grade", "ov_filter_jenis"):
                if k not in st.session_state:
                    st.session_state[k] = "Semua"

            cur_art = st.session_state["ov_filter_artikel"]
            cur_grd = st.session_state["ov_filter_grade"]
            cur_jns = st.session_state["ov_filter_jenis"]

            def filter_pool(df_in: pd.DataFrame, art: str, grd: str, jns: str) -> pd.DataFrame:
                out = df_in
                if art != "Semua" and not out.empty:
                    out = out[out["artikel"].str.strip().str.lower() == norm_exact(art)]
                if grd != "Semua" and not out.empty:
                    out = out[out["grade"].str.strip().str.lower() == norm_exact(grd)]
                if jns != "Semua" and not out.empty:
                    out = out[out["jenis"].str.strip().str.lower() == norm_exact(jns)]
                return out

            opts_artikel = unique_exact_opts(filter_pool(pool_df, "Semua", cur_grd, cur_jns)["artikel"])
            opts_grade = unique_exact_opts(filter_pool(pool_df, cur_art, "Semua", cur_jns)["grade"])
            opts_jenis = unique_exact_opts(filter_pool(pool_df, cur_art, cur_grd, "Semua")["jenis"])

            if cur_art not in opts_artikel:
                st.session_state["ov_filter_artikel"] = "Semua"
                cur_art = "Semua"
            if cur_grd not in opts_grade:
                st.session_state["ov_filter_grade"] = "Semua"
                cur_grd = "Semua"
            if cur_jns not in opts_jenis:
                st.session_state["ov_filter_jenis"] = "Semua"
                cur_jns = "Semua"

            # Baris atas: Filter ramping di kiri + Ringkasan Total PO, Sqft, Minor, Major, Critical di kanan
            col_filter, col_kpi = st.columns([4.4, 7.6], vertical_alignment="center")
            with col_filter:
                fc1, fc2, fc3, fc4 = st.columns([1.8, 1.0, 1.0, 0.7], vertical_alignment="bottom")
                with fc1:
                    sel_artikel = st.selectbox("Artikel (C6)", opts_artikel, key="ov_filter_artikel")
                with fc2:
                    sel_grade = st.selectbox("Grade (C7)", opts_grade, key="ov_filter_grade")
                with fc3:
                    sel_jenis = st.selectbox("Jenis (C8)", opts_jenis, key="ov_filter_jenis")
                with fc4:
                    if st.button("Reset", key="ov_reset_filters", use_container_width=True):
                        st.session_state["ov_filter_artikel"] = "Semua"
                        st.session_state["ov_filter_grade"] = "Semua"
                        st.session_state["ov_filter_jenis"] = "Semua"
                        st.rerun()

            is_ov_filtered = not (sel_artikel == "Semua" and sel_grade == "Semua" and sel_jenis == "Semua")

            cards = [
                load_tls_scorecard_summary(
                    raw_sheet, "N", "M", "O", "K", "N", "M", "Q",
                    sqft_sum_range=True, default_title="Container",
                    sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis,
                ),
                load_tls_scorecard_summary(
                    raw_sheet, "X", "W", "Y", "U", "X", "W", "Z",
                    sqft_sum_range=False, default_title="Stock Pickle",
                    sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis,
                ),
                load_tls_scorecard_summary(
                    raw_sheet, "AG", "AF", "AH", "AD", "AG", "AF", "AI",
                    sqft_sum_range=False, default_title="Pickle Siap Turun",
                    sel_artikel=sel_artikel, sel_grade=sel_grade, sel_jenis=sel_jenis,
                ),
            ]

            skip_keywords = ("container", "kontainer", "stock pickle", "pickle siap turun")
            excluded_keywords = ("wip tc", "siap turun po retanning")
            ov_filter_pairs = [
                (sel_artikel, {"artikel"}),
                (sel_grade, {"grade", "grade finish"}),
                (sel_jenis, {"jenis"}),
            ]

            f_seq = 1
            for blk in blocks:
                lbl_low = f"{blk['code']} {blk['name']}".strip().lower()
                if any(k in lbl_low for k in skip_keywords):
                    continue
                is_excluded = any(k in lbl_low for k in excluded_keywords)
                fdf_blk = apply_exact_filters(blk["df"], ov_filter_pairs)
                card = build_tls_scorecard_from_block(
                    blk,
                    include_partai=not is_excluded,
                    sum_sqft_rows=not is_excluded,
                    is_filtered=is_ov_filtered,
                    filtered_df=fdf_blk,
                )

                stage_name = blk["name"].strip()
                if "gudang" in lbl_low:
                    card["title"] = f"G-1 — {stage_name}" if stage_name else "G-1 — GUDANG"
                elif blk["code"].strip().upper().startswith("F-"):
                    card["title"] = f"F-{f_seq} — {stage_name}" if stage_name else f"F-{f_seq}"
                    f_seq += 1

                cards.append(card)

            sum_po = sum(c["total_lot"] for c in cards)
            sum_sqft = sum(c["total_sqft"] for c in cards)
            sum_minor = sum(c["minor"] for c in cards)
            sum_major = sum(c["major"] for c in cards)
            sum_critical = sum(c["critical"] for c in cards)

            with col_kpi:
                st.markdown(
                    f"""
                    <div class="ov-summary-grid">
                        <div class="ov-sum-card ov-sum-po">
                            <div class="ov-sum-lbl">Total PO</div>
                            <div class="ov-sum-val">{format_int(sum_po)}</div>
                        </div>
                        <div class="ov-sum-card ov-sum-sqft">
                            <div class="ov-sum-lbl">Total Sqft</div>
                            <div class="ov-sum-val" title="{format_sqft(sum_sqft)}">{format_sqft(sum_sqft)}</div>
                        </div>
                        <div class="ov-sum-card ov-sum-minor">
                            <div class="ov-sum-lbl">Total Minor</div>
                            <div class="ov-sum-val">{format_int(sum_minor)}</div>
                        </div>
                        <div class="ov-sum-card ov-sum-major">
                            <div class="ov-sum-lbl">Total Major</div>
                            <div class="ov-sum-val">{format_int(sum_major)}</div>
                        </div>
                        <div class="ov-sum-card ov-sum-critical">
                            <div class="ov-sum-lbl">Total Critical</div>
                            <div class="ov-sum-val">{format_int(sum_critical)}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            for i in range(0, len(cards), 4):
                row_cards = cards[i : i + 4]
                cols = st.columns(4)
                for col, info in zip(cols, row_cards):
                    with col:
                        st.markdown(render_tls_scorecard_html(info), unsafe_allow_html=True)

                if i + 4 < len(cards):
                    st.markdown('<div class="sc-row-divider"></div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Gagal membaca sheet `{SHEET_1PV}`: {e}")

    with tab_historis_tls:
        st.info("Isi tab **Historis TLS** nanti di sini.")


# ==============================================================================
# HALAMAN 1: 1 PAGE VIEW
# ==============================================================================
def get_col_widths(headers: list, has_tls: bool) -> list:
    raw_weights = ([4.2] if has_tls else []) + [COL_WEIGHTS.get(h.lower(), 11.5) for h in headers]
    total_w = sum(raw_weights)
    return [round((w / total_w) * 100, 2) for w in raw_weights]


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

    html = '<div class="stage-wrapper"><table class="wip-table"><colgroup>'
    html += "".join(f'<col style="width:{w}%;">' for w in get_col_widths(headers, has_tls))
    html += "</colgroup><thead><tr>"
    if has_tls:
        html += '<th class="hdr-tls">TLS</th>'
    if block["name"]:
        html += f'<th class="hdr-stage">{block["code"]}</th><th class="hdr-stage" colspan="{max(n_data_cols-1,1)}">{block["name"]}</th>'
    else:
        html += f'<th class="hdr-stage" colspan="{n_data_cols}">{block["code"]}</th>'
    html += "</tr><tr>"
    if has_tls:
        html += '<th class="hdr-col">L</th>'
    html += "".join(f'<th class="hdr-col" title="{h}">{COMPACT_LABELS.get(h.lower(), h)}</th>' for h in headers)
    html += '</tr><tr class="sub-row">'
    if has_tls:
        html += "<td></td>"
    count_placed = False
    for idx_h, h in enumerate(headers):
        h_low = h.lower()
        if h_low in LOT_COLS or (not has_lot_col and idx_h == 0 and not count_placed):
            html += f'<td class="cell-num">{format_int(block["partai_cnt"])}</td>'; count_placed = True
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
                    html += f'<td class="cell-num">{format_int(parse_num(val)) if val else ""}</td>'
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

    st.markdown(
        '<div class="dash-banner"><div class="dash-banner-title">1 PAGE VIEW — WIP & STOCK MONITORING</div>'
        '<div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • Scorecard & Compact Auto-Fit Tables</div></div>',
        unsafe_allow_html=True,
    )

    f1, f2, f3, f4, f5, f6 = st.columns([2.2, 1.1, 1.0, 1.0, 1.3, 0.9])
    with f1: sel_artikel = st.selectbox("Artikel (C6)", get_unique_opts_ci(combined_df, {"artikel"}))
    with f2: sel_origin = st.selectbox("Origin", get_unique_opts_ci(combined_df, {"origin"}))
    with f3: sel_jenis = st.selectbox("Jenis (C8)", get_unique_opts_ci(combined_df, {"jenis"}))
    with f4: sel_grade = st.selectbox("Grade (C7)", get_unique_opts_ci(combined_df, {"grade", "grade finish"}))
    with f5: sel_spo = st.selectbox("SPO", get_unique_opts_ci(combined_df, {"spo"}))
    with f6: cols_per_row = st.selectbox("Kolom", [2, 3, 4], index=1)

    is_unfiltered = all(x == "Semua" for x in (sel_artikel, sel_origin, sel_jenis, sel_grade, sel_spo))
    filter_pairs = [
        (sel_artikel, {"artikel"}),
        (sel_origin, {"origin"}),
        (sel_jenis, {"jenis"}),
        (sel_grade, {"grade", "grade finish"}),
        (sel_spo, {"spo"}),
    ]

    filtered_blocks = []
    for b in blocks:
        fdf = apply_exact_filters(b["df"], filter_pairs)
        has_lot_col = any(h.lower() in LOT_COLS for h in b["headers"])
        partai_cnt = b["sheet_sub_lot"] if (is_unfiltered and b["sheet_sub_lot"] is not None) else (int(round(float(fdf["_lot_num"].sum()))) if (has_lot_col and not fdf.empty) else len(fdf))
        sqft_sum = b["sheet_sub_sqft"] if (is_unfiltered and b["sheet_sub_sqft"] is not None) else (float(fdf["_sqft_num"].sum()) if not fdf.empty else 0.0)
        qty_sum = float(fdf["_qty_num"].sum()) if not fdf.empty else 0.0
        filtered_blocks.append({**b, "fdf": fdf, "partai_cnt": partai_cnt, "sqft_sum": sqft_sum, "qty_sum": qty_sum})

    def collect_kw(blks, kws):
        return [b for b in blks if any(k in f"{b['code']} {b['name']}".lower() for k in kws)]

    def collect_range(blks, start_kws, end_kws, fb_kws):
        s_i = e_i = None
        for i, b in enumerate(blks):
            lbl = f"{b['code']} {b['name']}".lower()
            if s_i is None and any(k in lbl for k in start_kws): s_i = i
            if any(k in lbl for k in end_kws): e_i = i
        out, seen = [], set()
        if s_i is not None and e_i is not None and s_i <= e_i:
            for i in range(s_i, e_i + 1):
                seen.add(i); out.append(blks[i])
        for i, b in enumerate(blks):
            if i not in seen and any(k in f"{b['code']} {b['name']}".lower() for k in fb_kws):
                seen.add(i); out.append(b)
        return out

    k_lot_c15 = int(round(parse_num(raw_sheet.iat[14, 2]))) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 2 else 0
    k_sqft_d15 = float(parse_num(raw_sheet.iat[14, 3])) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 3 else 0.0
    k_blks = collect_kw(filtered_blocks, ["kontainer", "container"])
    sc3_lot = sum(b["partai_cnt"] for b in k_blks) if (not is_unfiltered and k_blks) else k_lot_c15
    sc3_sqft = sum(b["sqft_sum"] for b in k_blks) if (not is_unfiltered and k_blks) else k_sqft_d15

    sc4 = collect_kw(filtered_blocks, ["stock pickle", "pickle siap turun"])
    sc5 = collect_range(filtered_blocks, ["stock depickle", "depickle"], ["pilling tanning"], ["depickle", "tanning proses", "pilling tanning", "t-1", "t-2", "t-3", "t-4", "t-5"])
    sc6 = collect_kw(filtered_blocks, ["wip tc", "siap turun po retanning"])
    sc7 = collect_range(filtered_blocks, ["stock retanning"], ["hanging"], ["stock retanning", "milling retanning", "retanning", "sammying", "setting", "vacuum", "hanging"])
    sc7_codes = {b["code"] for b in sc7}
    sc8 = [b for b in collect_range(filtered_blocks, ["milling"], ["toggle"], ["milling", "staking", "buffing", "dedusting", "toggle"]) if b["code"] not in sc7_codes]
    sc9 = collect_kw(filtered_blocks, ["f-1", "f-2", "general check", "measuring"])
    sc10 = collect_kw(filtered_blocks, ["gudang"])

    stage_scorecards = [
        {"title": "Kontainer", "lot": sc3_lot, "sqft": sc3_sqft, "sub": "Sel C15 & D15"},
        {"title": "Pickle", "lot": sum(b["partai_cnt"] for b in sc4), "sqft": sum(b["sqft_sum"] for b in sc4), "sub": "Stock Pickle + Siap Turun"},
        {"title": "Tanning", "lot": sum(b["partai_cnt"] for b in sc5), "sqft": sum(b["sqft_sum"] for b in sc5), "sub": "Stock Depickle s/d Pilling Tanning"},
        {"title": "TC", "lot": sum(b["partai_cnt"] for b in sc6), "sqft": sum(b["sqft_sum"] for b in sc6), "sub": "WIP TC + Siap Turun PO Retanning"},
        {"title": "Retanning", "lot": sum(b["partai_cnt"] for b in sc7), "sqft": sum(b["sqft_sum"] for b in sc7), "sub": "Stock Retanning s/d Hanging"},
        {"title": "Dry Mechanic", "lot": sum(b["partai_cnt"] for b in sc8), "sqft": sum(b["sqft_sum"] for b in sc8), "sub": "Milling s/d Toggle"},
        {"title": "Finishing", "lot": sum(b["partai_cnt"] for b in sc9), "sqft": sum(b["sqft_sum"] for b in sc9), "sub": "F-1..F-7 / General Check + Measuring"},
        {"title": "Gudang", "lot": sum(b["partai_cnt"] for b in sc10), "sqft": sum(b["sqft_sum"] for b in sc10), "sub": "Gudang"},
    ]

    t1, t2 = st.columns(2)
    with t1:
        st.markdown(f'<div class="sc-main-box"><div class="sc-main-title">Total Lot</div><div class="sc-main-val">{format_int(sum(i["lot"] for i in stage_scorecards))} Lot</div><div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div></div>', unsafe_allow_html=True)
    with t2:
        st.markdown(f'<div class="sc-main-box" style="border-left-color:#B7DABB;"><div class="sc-main-title">Total Sqft</div><div class="sc-main-val">{format_sqft(sum(i["sqft"] for i in stage_scorecards))}</div><div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div></div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    for r_start in range(0, len(stage_scorecards), 4):
        for col, sc in zip(st.columns(4), stage_scorecards[r_start : r_start + 4]):
            with col:
                st.markdown(f'<div class="sc-stage-box"><div class="sc-stage-title">{sc["title"]}</div><div class="sc-stage-sqft">{format_sqft(sc["sqft"])}</div><div class="sc-stage-lot">{format_int(sc["lot"])} Lot</div><div class="sc-stage-sub">{sc["sub"]}</div></div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    for i in range(0, len(filtered_blocks), cols_per_row):
        for col, blk in zip(st.columns(cols_per_row), filtered_blocks[i : i + cols_per_row]):
            with col:
                st.markdown(render_stage_table(blk), unsafe_allow_html=True)


# ==============================================================================
# HALAMAN 2: HISTORIS PO RETANNING
# ==============================================================================
def is_valid_cell(val: str) -> bool:
    s = str(val).strip()
    return bool(s and s not in {"-", "–", "—", "0", "nan", "None"} and not s.startswith("#"))


@st.cache_data(ttl=60)
def load_po_retanning_history():
    raw = pd.read_csv(GVIZ_PO_RET_URL, header=None, dtype=str).fillna("")
    n_rows, n_cols = raw.shape
    et_idx, fe_idx = col_to_idx_0("ET"), min(col_to_idx_0("FE"), n_cols - 1)
    if n_rows < 10 or et_idx >= n_cols:
        return pd.DataFrame(), [], None

    po_keywords = {"nomor po", "no. po", "no po", "po", "no.po"}
    po_col_idx = next((c for r in range(min(9, n_rows)) for c in range(et_idx) if str(raw.iat[r, c]).strip().lower() in po_keywords), 0)

    header_rows = [[str(raw.iat[r, c]).strip() for c in range(et_idx, fe_idx + 1)] for r in range(min(9, n_rows))]
    header_rows = [h for h in header_rows if any(h)]
    n_et_fe = fe_idx - et_idx + 1
    raw_group = header_rows[-2] if len(header_rows) >= 2 else [""] * n_et_fe
    raw_sub = header_rows[-1] if header_rows else [idx_to_col_letter(c) for c in range(et_idx, fe_idx + 1)]

    group_headers, last_grp = [], ""
    for g in raw_group:
        if g: last_grp = g
        group_headers.append(last_grp or "UMUM")

    col_meta = []
    for offset in range(n_et_fe):
        c_idx = et_idx + offset
        col_let, grp_name = idx_to_col_letter(c_idx), group_headers[offset]
        sub_name = raw_sub[offset] or col_let
        col_meta.append({
            "col_idx": c_idx, "col_letter": col_let, "group": grp_name, "sub": sub_name,
            "key": f"{col_let}__{grp_name}__{sub_name}",
            "is_tls": any(k in sub_name.lower() for k in ("tls", "light", "status")),
        })

    records = []
    for r in range(9, n_rows):
        no_po = str(raw.iat[r, po_col_idx]).strip()
        if not is_valid_cell(no_po) or no_po.lower() in (po_keywords | {"total", "subtotal", "grand total"}):
            continue
        vals, filled, has_prob, has_pot = {}, [], False, False
        for m in col_meta:
            v = str(raw.iat[r, m["col_idx"]]).strip()
            vals[m["key"]] = v
            if is_valid_cell(v):
                filled.append(f"{m['group']} ({m['sub']})")
                if "PROBLEM" in v.upper(): has_prob = True
                if "POTENTIAL" in v.upper(): has_pot = True
        if filled:
            records.append({"Row_Sheet": r + 1, "Nomor PO": no_po, "_filled_count": len(filled), "_filled_summary": ", ".join(filled), "_has_problem": has_prob, "_has_potential": has_pot, **vals})
    return pd.DataFrame(records), col_meta, idx_to_col_letter(po_col_idx)


def render_page_historis_po():
    st.markdown('<div class="dash-banner"><div class="dash-banner-title">DATA HISTORIS — PO RETANNING (KOLOM ET – FE)</div><div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • TLS & Remarks Masing-Masing Bagian</div></div>', unsafe_allow_html=True)
    try:
        df_hist, col_meta, po_col_letter = load_po_retanning_history()
    except Exception as e:
        st.error(f"Gagal membaca sheet `PO RETANNING`: {e}"); st.stop()
    if df_hist.empty:
        st.info("Belum ditemukan Nomor PO historis."); st.stop()

    all_groups = sorted({m["group"] for m in col_meta if m["group"]})
    fc1, fc2, fc3, fc4 = st.columns([2.2, 1.5, 1.4, 1.3])
    with fc1: search_po = st.text_input("Cari Nomor PO / Remarks", placeholder="Ketik Nomor PO atau catatan...")
    with fc2: sel_bagian = st.selectbox("Filter Bagian (ET – FE)", ["Semua Bagian"] + all_groups)
    with fc3: sel_tls = st.selectbox("Filter Status TLS", ["Semua Status", "PROBLEM", "POTENTIAL", "Selain Problem/Potential"])
    with fc4: st.write(""); st.write(""); only_filled = st.checkbox("Hanya PO terisi di Bagian ini", value=True)

    visible_meta = col_meta if sel_bagian == "Semua Bagian" else [m for m in col_meta if m["group"] == sel_bagian]
    fdf = df_hist.copy()
    if search_po.strip():
        q = search_po.strip().lower()
        mask = fdf["Nomor PO"].str.lower().str.contains(q, na=False)
        for m in visible_meta: mask |= fdf[m["key"]].astype(str).str.lower().str.contains(q, na=False)
        fdf = fdf[mask]
    if sel_tls == "PROBLEM": fdf = fdf[fdf["_has_problem"]]
    elif sel_tls == "POTENTIAL": fdf = fdf[fdf["_has_potential"]]
    elif sel_tls == "Selain Problem/Potential": fdf = fdf[(~fdf["_has_problem"]) & (~fdf["_has_potential"])]
    if sel_bagian != "Semua Bagian" and only_filled and not fdf.empty:
        mask = pd.Series(False, index=fdf.index)
        for m in visible_meta: mask |= fdf[m["key"]].apply(is_valid_cell)
        fdf = fdf[mask]

    s1, s2, s3, s4 = st.columns(4)
    for col, title, val, sub, color in (
        (s1, "Total Nomor PO Historis", f"{format_int(len(fdf))} PO", f"Kolom {po_col_letter}", "#4A1414"),
        (s2, "PO Status PROBLEM", f"{format_int(int(fdf['_has_problem'].sum()) if not fdf.empty else 0)} PO", "Kolom TLS", "#C94E4E"),
        (s3, "PO Status POTENTIAL", f"{format_int(int(fdf['_has_potential'].sum()) if not fdf.empty else 0)} PO", "Kolom TLS", "#F39C12"),
        (s4, "Total Catatan Terisi", format_int(int(fdf["_filled_count"].sum()) if not fdf.empty else 0), "ET – FE", "#B7DABB"),
    ):
        with col:
            st.markdown(f'<div class="sc-stage-box" style="border-top-color:{color};"><div class="sc-stage-title">{title}</div><div class="sc-stage-sqft" style="font-size:19px;">{val}</div><div class="sc-stage-sub">{sub}</div></div>', unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    if fdf.empty:
        st.warning("Tidak ada Nomor PO historis yang sesuai filter.")
    else:
        spans = []
        for m in visible_meta:
            if spans and spans[-1][0] == m["group"]: spans[-1][1] += 1
            else: spans.append([m["group"], 1])
        html = '<div class="hist-wrapper"><table class="hist-table"><thead><tr><th class="sticky-po" rowspan="2">NOMOR PO</th>'
        html += "".join(f'<th colspan="{sp}">{g}</th>' for g, sp in spans) + "</tr><tr>"
        html += "".join(f'<th title="Kolom {m["col_letter"]}">{m["sub"]}</th>' for m in visible_meta) + "</tr></thead><tbody>"
        for _, row in fdf.iterrows():
            html += f'<tr><td class="sticky-po" title="Baris {row["Row_Sheet"]}">{row["Nomor PO"]}</td>'
            for m in visible_meta:
                v = str(row.get(m["key"], "")).strip()
                if not is_valid_cell(v): html += '<td class="cell-empty">-</td>'
                elif "CRITICAL" in v.upper(): html += f'<td class="hist-tls-critical">{v}</td>'
                elif "MAJOR" in v.upper(): html += f'<td class="hist-tls-major">{v}</td>'
                elif "MINOR" in v.upper(): html += f'<td class="hist-tls-minor">{v}</td>'
                elif "PROBLEM" in v.upper(): html += f'<td class="hist-tls-problem">{v}</td>'
                elif "POTENTIAL" in v.upper(): html += f'<td class="hist-tls-potential">{v}</td>'
                elif m["is_tls"]: html += f'<td class="hist-tls-ok">{v}</td>'
                else: html += f'<td class="cell-remark">{v}</td>'
            html += "</tr>"
        st.markdown(html + "</tbody></table></div>", unsafe_allow_html=True)


# ==============================================================================
# FLOATING CHATBOT: DOMBING & CHAT USER
# ==============================================================================
DEPT_EMAIL_MAP = {
    "Tim Retanning Huni": "retanning.ccb01@gmail.com",
    "Tim Retanning Putih": "retanning.ccb03@gmail.com",
    "Tim Retanning Warna": "retanning.ccb02@gmail.com",
    "Tim Tanning Huni": "tanning.ccb01@gmail.com",
    "Tim Tanning Kayu": "tanning.ccb02@gmail.com",
    "Tim Shaving": "shaving.ccb@gmail.com",
    "Tim Finishing": "finishing.ccb@gmail.com",
    "Tim Fleshing": "fleshing.ccb@gmail.com",
}
MANUAL_OPTION = "Lainnya (Ketik Email Manual)"
TWO_WAY_TAB = "Chat 2 Arah"
CHAT_STEPS = [
    ("nama", "Haloo!, Saya teman jauhnya ELON, siapa kamu ?"),
    ("bagian", "Kamu dari bagian mana?"),
    ("po_partai", "Pasti ada masalah ya? tulis nomor partai-nya dulu ya kalau tidak ada kasih strip aja"),
    ("keluhan", "Apa yang terjadi ?"),
    ("dari_siapa", "Untuk siapa ini?"),
    ("email_tujuan", "Mau Saya kirim ke tim mana? Bisa pilih lebih dari satu, atau ketik manual jika tidak ada di daftar yaa!"),
]


def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def reset_chatbot():
    st.session_state["cb_step"] = 0
    st.session_state["cb_data"] = {}
    st.session_state["cb_messages"] = [{"role": "assistant", "content": CHAT_STEPS[0][1]}]


def init_chatbot_state():
    if "cb_step" not in st.session_state: reset_chatbot()
    if "room_user" not in st.session_state: st.session_state["room_user"] = None


def get_gsheet_workbook():
    sa_info = st.secrets.get("gsheet_service_account", None)
    log_sheet_id = st.secrets.get("gsheet_log", {}).get("sheet_id", "")
    if not sa_info or not log_sheet_id:
        return None, "Kredensial Google Sheets belum diset di `secrets.toml`."
    import gspread
    return gspread.service_account_from_dict(dict(sa_info)).open_by_key(log_sheet_id), ""


def send_complaint_email(data: dict) -> tuple[bool, str]:
    try:
        cfg = st.secrets.get("email", None)
        if not cfg: return False, "Konfigurasi `[email]` belum ada di `secrets.toml`."
        recipients = list(dict.fromkeys([e.strip() for e in data.get("email_tujuan", "").split(",") if e.strip()]))
        if not recipients or any(not is_valid_email(e) for e in recipients):
            return False, "Alamat email tujuan tidak valid."
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        msg = MIMEMultipart()
        msg["From"] = cfg["sender"]
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = f"[ASI Tannery] Laporan Keluhan - {data.get('po_partai','-')} ({data.get('bagian','-')})"
        msg.attach(MIMEText(
            f"Waktu: {now_str}\nPelapor: {data.get('nama','-')}\nBagian: {data.get('bagian','-')}\n"
            f"PO/Partai: {data.get('po_partai','-')}\nUntuk Siapa: {data.get('dari_siapa','-')}\n"
            f"Tujuan: {data.get('tujuan_label','-')}\nKeluhan:\n{data.get('keluhan','-')}\n", "plain", "utf-8"
        ))
        with smtplib.SMTP_SSL(cfg.get("smtp_host", "smtp.gmail.com"), int(cfg.get("smtp_port", 465)), timeout=15) as s:
            s.login(cfg["sender"], cfg["app_password"])
            s.send_message(msg)
        return True, f"Terkirim ke {', '.join(recipients)}"
    except Exception as e:
        return False, f"Gagal kirim email: {e}"


def archive_to_gsheet(data: dict) -> tuple[bool, str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None: return False, err
        import gspread
        tab = st.secrets.get("gsheet_log", {}).get("tab_name", "Log Keluhan")
        try: ws = sh.worksheet(tab)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=tab, rows=1000, cols=8)
            ws.append_row(["Timestamp", "Nama Pelapor", "Bagian", "Nomor PO/Partai", "Keluhan", "Email Tujuan", "Status", "Untuk Siapa"])
        ws.append_row([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), data.get("nama","-"), data.get("bagian","-"), data.get("po_partai","-"), data.get("keluhan","-"), data.get("email_tujuan","-"), "OPEN", data.get("dari_siapa","-")])
        return True, f"Tersimpan di `{tab}`"
    except Exception as e:
        return False, f"Gagal arsip: {e}"


@st.cache_data(ttl=8, show_spinner=False)
def load_two_way_messages() -> tuple[list[dict], str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None: return [], err
        import gspread
        try: ws = sh.worksheet(TWO_WAY_TAB)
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
        if sh is None: return False, err
        import gspread
        try: ws = sh.worksheet(TWO_WAY_TAB)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=TWO_WAY_TAB, rows=2000, cols=4)
            ws.append_row(["Timestamp", "Nama", "Bagian", "Pesan"])
        ws.append_row([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), nama, bagian, pesan])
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
                        if em not in emails: emails.append(em)
                        labels.append(f"{t} ({em})")
                if MANUAL_OPTION in sel_teams:
                    for em in [e.strip() for e in manual_raw.split(",") if e.strip()]:
                        if is_valid_email(em) and em not in emails: emails.append(em); labels.append(em)
                if not emails: st.warning("Pilih minimal 1 tujuan."); return
                st.session_state["cb_data"]["email_tujuan"] = ", ".join(emails)
                st.session_state["cb_data"]["tujuan_label"] = ", ".join(labels)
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
        with c1:
            if st.button("✅ Kirim Laporan", use_container_width=True):
                d = st.session_state["cb_data"]
                e_ok, e_msg = send_complaint_email(d)
                s_ok, s_msg = archive_to_gsheet(d)
                st.session_state["cb_messages"].append({"role": "assistant", "content": f"**Selesai!**\n- Email: {e_msg}\n- Arsip: {s_msg}"})
                st.session_state["cb_step"] = len(CHAT_STEPS) + 1
                st.rerun(scope="fragment")
        with c2:
            if st.button("🔄 Ulangi", use_container_width=True):
                reset_chatbot(); st.rerun(scope="fragment")
    else:
        if st.button("➕ Buat Laporan Baru", use_container_width=True):
            reset_chatbot(); st.rerun(scope="fragment")


@st.dialog("Chat User • Tim Tannery")
def open_two_way_chat_dialog():
    init_chatbot_state()
    st.markdown('<div class="cb-header"><div style="font-size:22px;">💬</div><div>Chat User<small>Tab Google Sheets: Chat 2 Arah</small></div></div>', unsafe_allow_html=True)
    user = st.session_state.get("room_user")
    if not user:
        with st.form("tw_id_form"):
            n = st.text_input("Nama")
            b = st.text_input("Bagian")
            if st.form_submit_button("Masuk ke Chat ➜", use_container_width=True) and n.strip() and b.strip():
                st.session_state["room_user"] = {"nama": n.strip(), "bagian": b.strip()}
                st.rerun(scope="fragment")
        return

    c1, c2, c3 = st.columns([2.6, 0.9, 1.3], vertical_alignment="center")
    with c1: st.caption(f"**{user['nama']}** ({user['bagian']})")
    with c2:
        if st.button("↻", key="tw_ref", use_container_width=True): load_two_way_messages.clear(); st.rerun(scope="fragment")
    with c3:
        if st.button("Ganti", key="tw_chg", use_container_width=True): st.session_state["room_user"] = None; st.rerun(scope="fragment")

    msgs, err = load_two_way_messages()
    if err: st.warning(err)
    else:
        with st.container(height=290, border=True):
            for r in msgs:
                is_me = str(r.get("Nama","")).strip().lower() == user["nama"].lower()
                with st.chat_message("user" if is_me else "assistant"):
                    st.markdown(f"**{r.get('Nama','-')}** · *{r.get('Bagian','-')}*  \n{r.get('Pesan','')}")
    with st.form("tw_send_form", clear_on_submit=True):
        cm, cb = st.columns([4, 1.2])
        with cm: p = st.text_input("Pesan", label_visibility="collapsed", placeholder="Ketik pesan...")
        with cb: s = st.form_submit_button("Kirim", use_container_width=True)
    if s and p.strip():
        ok, em = append_two_way_message(user["nama"], user["bagian"], p.strip())
        if ok: st.rerun(scope="fragment")
        else: st.error(em)


def render_floating_chatbot():
    init_chatbot_state()
    with st.popover(" ", use_container_width=False):
        st.markdown('<div class="cb-header"><div style="font-size:20px;">🐑</div><div>Pilih Menu Chat<small>Dombing Bot atau Chat User</small></div></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🤖 Chat Dombing", key="menu_open_dombing", use_container_width=True):
                st.session_state["open_dialog_now"] = "dombing"; st.rerun()
        with c2:
            if st.button("💬 Chat User", key="menu_open_two_way", use_container_width=True):
                st.session_state["open_dialog_now"] = "two_way"; st.rerun()


# --- ROUTING ---
if selected_page == "Overview WIP":
    render_page_overview_wip()
elif selected_page == "1 Page View":
    render_page_1_page_view()
else:
    render_page_historis_po()

render_floating_chatbot()
_target = st.session_state.pop("open_dialog_now", None)
if _target == "dombing":
    open_dombing_dialog()
elif _target == "two_way":
    open_two_way_chat_dialog()
