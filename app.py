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

# --- KONFIGURASI HALAMAN (SATU KALI DI AWAL) ---
st.set_page_config(
    page_title="ASI Tannery - 1 Page View & Historis PO Retanning",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1SWR-BNKIWcPttwikJFJBcNmZAHJez_CuFXIMwz_W4_g"

# URL Sheet 1: 1 Page View
SHEET_1PV = "1 Page View"
GID_1PV = "1131837077"
EXPORT_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID_1PV}"
GVIZ_1PV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_1PV)}"

# URL Sheet 2: PO RETANNING
SHEET_PO_RET = "PO RETANNING"
GVIZ_PO_RET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(SHEET_PO_RET)}"


# --- HELPER GAMBAR LOKAL (BASE64 + CACHE) ---
def find_local_image(filename: str) -> Path | None:
    for candidate in (Path(__file__).parent / filename, Path(filename)):
        if candidate.exists():
            return candidate
    return None


@st.cache_data(show_spinner=False)
def get_refresh_icon_url(filename: str = "Refresh Symbol.png") -> str:
    img_path = find_local_image(filename)
    if img_path:
        img_b64 = base64.b64encode(img_path.read_bytes()).decode()
        return f"data:image/png;base64,{img_b64}"
    # Fallback ikon refresh hitam polos jika file gambar belum ketemu
    return (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
        "stroke='%23000000' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>"
        "<path d='M21 12a9 9 0 1 1-2.64-6.36L21 8'/>"
        "<polyline points='21 3 21 8 16 8'/></svg>"
    )


@st.cache_data(show_spinner=False)
def get_mascot_image_info(filename: str = "Maskot_Tannery.png") -> tuple[str, str | None]:
    img_path = find_local_image(filename)
    if img_path:
        img_b64 = base64.b64encode(img_path.read_bytes()).decode()
        return f"data:image/png;base64,{img_b64}", str(img_path)
    return "", None


@st.cache_data(show_spinner=False)
def get_banner_image_url(filename: str = "Banner_1.jpeg") -> str:
    img_path = find_local_image(filename)
    if img_path:
        img_b64 = base64.b64encode(img_path.read_bytes()).decode()
        return f"data:image/jpeg;base64,{img_b64}"
    return ""


REFRESH_ICON_URL = get_refresh_icon_url("Refresh Symbol.png")
MASCOT_IMG_URL, MASCOT_IMG_PATH = get_mascot_image_info("Maskot_Tannery.png")
BANNER_IMG_URL = get_banner_image_url("Banner_1.jpeg")

MASCOT_BTN_BG_CSS = (
    f"background-image: url('{MASCOT_IMG_URL}') !important;"
    if MASCOT_IMG_URL
    else "background: linear-gradient(135deg, #4A1414 0%, #C94E4E 100%) !important;"
)

# --- PALET WARNA CUSTOM ---
# #4A1414 : Deep Maroon (Primary Dark / Header / Border / Text)
# #C94E4E : Coral Crimson (Secondary Accent / Alert CRITICAL & MAJOR PROBLEM)
# #F4D03F : Kuning (Alert MINOR PROBLEM)
# #F8FCAC : Soft Cream Yellow (Table Sub-Header / Highlight)
# #B7DABB : Sage Mint Green (Subtotal / Active Status)

st.markdown(
    f"""
    <style>
    .block-container {{
        padding-top: 0.9rem;
        padding-bottom: 1.5rem;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 100%;
    }}

    [data-testid="stHorizontalBlock"] {{
        gap: 0.6rem !important;
    }}

    /* --- SIDEBAR --- */
    section[data-testid="stSidebar"] {{
        background-color: #F4F6F8 !important;
        border-right: 1px solid #DCE2E6;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.2rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }}
    .sb-header-title {{
        font-size: 19px;
        font-weight: 800;
        color: #4A1414;
        margin: 0 0 18px 0;
        letter-spacing: -0.2px;
        line-height: 1.2;
    }}

    /* --- Kunci Footer (ASI Tannery WIP Data + Refresh) di Paling Bawah Panel Kiri --- */
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        display: flex !important;
        flex-direction: column !important;
        height: 100dvh !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        padding-bottom: 14px !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"],
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        gap: 0.2rem !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:has([data-testid="stHorizontalBlock"]) {{
        margin-top: auto !important;
        width: 100% !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {{
        border-top: 1.5px solid #DCE2E6 !important;
        padding-top: 10px !important;
        padding-bottom: 4px !important;
        width: 100% !important;
        max-width: 100% !important;
        align-items: center !important;
        gap: 0.45rem !important;
        background-color: #F4F6F8 !important;
    }}

    /* --- MENU SIDEBAR POLOS DENGAN GARIS PEMISAH & RATA KIRI --- */
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
        background-color: transparent !important;
        color: #3A2525 !important;
        border: none !important;
        border-bottom: 1px solid #D0D7DE !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
        padding: 0.72rem 0.2rem !important;
        min-height: 44px !important;
        margin: 0 0 4px 0 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        align-items: center !important;
        width: 100% !important;
        transition: color 0.15s ease, border-color 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] > div,
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] p {{
        text-align: left !important;
        width: 100% !important;
        justify-content: flex-start !important;
        margin: 0 !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
        background-color: transparent !important;
        color: #C94E4E !important;
        border-bottom-color: #C94E4E !important;
    }}
    .sb-active-card {{
        background-color: transparent !important;
        border: none !important;
        border-bottom: 2px solid #C94E4E !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        padding: 0.72rem 0.2rem !important;
        min-height: 44px !important;
        margin: 0 0 4px 0 !important;
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        text-align: left !important;
        width: 100% !important;
    }}
    .sb-active-text {{
        font-size: 13.5px;
        font-weight: 800;
        color: #4A1414;
        text-align: left;
    }}
    .sb-active-badge {{
        background-color: #C94E4E;
        color: #FFFFFF;
        font-size: 9.5px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
    }}
    .sb-footer-box {{
        background-color: transparent !important;
        border: none !important;
        border-radius: 0 !important;
        padding: 4px 2px !important;
        font-size: 11.5px;
        color: #5C3A3A;
        margin-top: 0;
        line-height: 1.25;
    }}

    /* --- BANNER GAMBAR OVERVIEW WIP --- */
    .overview-banner-box {{
        width: 100%;
        margin-bottom: 10px;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 6px rgba(74, 20, 20, 0.14);
        line-height: 0;
    }}
    .overview-banner-box img {{
        width: 100%;
        height: 180px;
        display: block;
        object-fit: cover;
        object-position: 50% 22%;
    }}

    /* --- SCORECARD OVERVIEW (GRADASI LEMBUT DENGAN PUTIH) --- */
    .sc-tls-card {{
        border-radius: 10px;
        padding: 12px 14px 10px 14px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        border: 1.5px solid #DCE2E6;
        border-top-width: 4px;
        margin-top: 6px;
        margin-bottom: 10px;
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    /* 1. Critical -> Merah lembut gradasi putih */
    .sc-tls-card.lvl-critical {{
        background: linear-gradient(145deg, #FFFFFF 0%, #FFF2F2 55%, #F8D0D0 100%);
        border-color: #E5A0A0;
        border-top-color: #C93B3B;
        color: #7A1C1C;
    }}
    .sc-tls-card.lvl-critical .sc-tls-badge {{
        background-color: #C93B3B;
        color: #FFFFFF;
    }}
    .sc-tls-card.lvl-critical .sc-tls-header {{
        border-bottom-color: rgba(201, 59, 59, 0.22);
    }}
    .sc-tls-card.lvl-critical .sc-tls-metric-box,
    .sc-tls-card.lvl-critical .sc-tls-pill {{
        background-color: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(201, 59, 59, 0.16);
    }}

    /* 2. Major -> Orange lembut gradasi putih */
    .sc-tls-card.lvl-major {{
        background: linear-gradient(145deg, #FFFFFF 0%, #FFF6EE 55%, #FBD9B8 100%);
        border-color: #EBB682;
        border-top-color: #D97724;
        color: #7C350B;
    }}
    .sc-tls-card.lvl-major .sc-tls-badge {{
        background-color: #D97724;
        color: #FFFFFF;
    }}
    .sc-tls-card.lvl-major .sc-tls-header {{
        border-bottom-color: rgba(217, 119, 36, 0.22);
    }}
    .sc-tls-card.lvl-major .sc-tls-metric-box,
    .sc-tls-card.lvl-major .sc-tls-pill {{
        background-color: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(217, 119, 36, 0.16);
    }}

    /* 3. Minor -> Kuning lembut gradasi putih */
    .sc-tls-card.lvl-minor {{
        background: linear-gradient(145deg, #FFFFFF 0%, #FFFDF0 55%, #F9ECAD 100%);
        border-color: #E5CE6E;
        border-top-color: #C9A21A;
        color: #5C4600;
    }}
    .sc-tls-card.lvl-minor .sc-tls-badge {{
        background-color: #C9A21A;
        color: #FFFFFF;
    }}
    .sc-tls-card.lvl-minor .sc-tls-header {{
        border-bottom-color: rgba(201, 162, 26, 0.24);
    }}
    .sc-tls-card.lvl-minor .sc-tls-metric-box,
    .sc-tls-card.lvl-minor .sc-tls-pill {{
        background-color: rgba(255, 255, 255, 0.75);
        border: 1px solid rgba(201, 162, 26, 0.18);
    }}

    /* 4. Safe -> Hijau lembut gradasi putih */
    .sc-tls-card.lvl-safe {{
        background: linear-gradient(145deg, #FFFFFF 0%, #F1FAF4 55%, #C9E8D3 100%);
        border-color: #93C9A5;
        border-top-color: #2E8B57;
        color: #1B4D2E;
    }}
    .sc-tls-card.lvl-safe .sc-tls-badge {{
        background-color: #2E8B57;
        color: #FFFFFF;
    }}
    .sc-tls-card.lvl-safe .sc-tls-header {{
        border-bottom-color: rgba(46, 139, 87, 0.22);
    }}
    .sc-tls-card.lvl-safe .sc-tls-metric-box,
    .sc-tls-card.lvl-safe .sc-tls-pill {{
        background-color: rgba(255, 255, 255, 0.75);
        border: 1px solid rgba(46, 139, 87, 0.16);
    }}

    .sc-tls-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1.5px solid rgba(0, 0, 0, 0.12);
        padding-bottom: 6px;
        margin-bottom: 10px;
    }}
    .sc-tls-title {{
        font-size: 13.5px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }}
    .sc-tls-badge {{
        font-size: 9.5px;
        font-weight: 800;
        padding: 2.5px 8px;
        border-radius: 12px;
        text-transform: uppercase;
        letter-spacing: 0.2px;
    }}

    .sc-tls-metrics {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        text-align: center;
        margin-bottom: 10px;
    }}
    .sc-tls-metric-box {{
        border-radius: 7px;
        padding: 7px 6px;
    }}
    .sc-tls-metric-lbl {{
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        opacity: 0.85;
    }}
    .sc-tls-metric-val {{
        font-size: 18px;
        font-weight: 900;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }}

    .sc-tls-divider {{
        font-size: 10px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        opacity: 0.85;
        margin-bottom: 5px;
        text-align: center;
    }}
    .sc-tls-counts {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 6px;
        text-align: center;
    }}
    .sc-tls-pill {{
        border-radius: 6px;
        padding: 5px 4px;
        font-size: 10px;
        font-weight: 700;
        line-height: 1.25;
    }}
    .sc-tls-pill b {{
        display: block;
        font-size: 15px;
        font-weight: 900;
    }}

    /* --- DROPDOWN "LIST PO PROBLEM" DI DALAM SCORECARD --- */
    details.sc-tls-details {{
        margin-top: 8px;
        border-top: 1px dashed rgba(0, 0, 0, 0.16);
        padding-top: 6px;
    }}
    details.sc-tls-details summary {{
        list-style: none;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        gap: 4px;
        font-size: 10px;
        font-weight: 700;
        opacity: 0.9;
        user-select: none;
        padding: 2px 2px;
    }}
    details.sc-tls-details summary::-webkit-details-marker {{
        display: none;
    }}
    details.sc-tls-details summary:hover {{
        opacity: 1;
        text-decoration: underline;
    }}
    details.sc-tls-details .sc-tls-arrow {{
        display: inline-block;
        font-size: 10px;
        line-height: 1;
        transition: transform 0.2s ease;
    }}
    details.sc-tls-details[open] .sc-tls-arrow {{
        transform: rotate(180deg);
    }}
    .sc-tls-inline-wrap {{
        margin-top: 6px;
        max-height: 220px;
        overflow-y: auto;
        overflow-x: auto;
        background-color: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(0, 0, 0, 0.12);
        border-radius: 6px;
        padding: 4px;
    }}
    table.tls-inline-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 9.8px;
        line-height: 1.25;
    }}
    table.tls-inline-table th {{
        background-color: #4A1414;
        color: #F8FCAC;
        padding: 4px 4px;
        border: 1px solid #4A1414;
        text-align: center;
        font-weight: 800;
        white-space: nowrap;
    }}
    table.tls-inline-table td {{
        padding: 4px 4px;
        border: 1px solid #DCE2E6;
        text-align: center;
        color: #2B1111;
    }}
    .sc-tls-safe-note {{
        font-size: 10px;
        font-weight: 700;
        text-align: center;
        color: #1B4D2E;
        padding: 6px 4px;
    }}
    .badge-tls-critical {{
        background-color: #C93B3B;
        color: #FFFFFF;
        font-weight: 800;
        padding: 1.5px 5px;
        border-radius: 8px;
        font-size: 8.8px;
        white-space: nowrap;
    }}
    .badge-tls-major {{
        background-color: #D97724;
        color: #FFFFFF;
        font-weight: 800;
        padding: 1.5px 5px;
        border-radius: 8px;
        font-size: 8.8px;
        white-space: nowrap;
    }}
    .badge-tls-minor {{
        background-color: #F4D03F;
        color: #3E2723;
        font-weight: 800;
        padding: 1.5px 5px;
        border-radius: 8px;
        font-size: 8.8px;
        white-space: nowrap;
    }}

    /* --- FLOATING POP-UP CHATBOT MASKOT (POJOK KANAN BAWAH) --- */
    @keyframes mascot-float {{
        0% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-6px); }}
        100% {{ transform: translateY(0px); }}
    }}

    div[data-testid="stPopover"] {{
        position: fixed !important;
        bottom: 65px !important;   /* Atur naik/turun di sini */
        right: 24px !important;    /* Atur kiri/kanan di sini */
        z-index: 9999 !important;
        width: auto !important;
    }}
    div[data-testid="stPopover"] > button,
    div[data-testid="stPopover"] > div > button,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"] {{
        {MASCOT_BTN_BG_CSS}
        background-size: contain !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        width: 85px !important;    /* Atur lebar maskot di sini */
        height: 85px !important;   /* Atur tinggi maskot di sini */
        min-width: 85px !important;
        min-height: 85px !important;
        padding: 0 !important;
        cursor: pointer !important;
        position: relative !important;
        overflow: visible !important;
        filter: drop-shadow(0 6px 12px rgba(74, 20, 20, 0.35)) !important;
        animation: mascot-float 3s ease-in-out infinite;
        transition: transform 0.25s ease, filter 0.25s ease !important;
    }}
    /* Sembunyikan teks, SVG & panah kecil bawaan st.popover */
    div[data-testid="stPopover"] > button *,
    div[data-testid="stPopover"] > div > button *,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"] * {{
        display: none !important;
    }}
    /* Balon teks kecil di atas maskot */
    div[data-testid="stPopover"] > button::before,
    div[data-testid="stPopover"] > div > button::before,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"]::before {{
        content: "Chat Dombing!";
        position: absolute;
        top: -22px;
        left: 50%;
        transform: translateX(-50%);
        background-color: #4A1414;
        color: #F8FCAC;
        font-size: 11px;
        font-weight: 800;
        padding: 3px 9px;
        border-radius: 12px;
        white-space: nowrap;
        border: 1.5px solid #C94E4E;
        box-shadow: 0 3px 8px rgba(0, 0, 0, 0.2);
    }}
    div[data-testid="stPopover"] > button:hover,
    div[data-testid="stPopover"] > div > button:hover,
    div[data-testid="stPopover"] button[data-testid="stPopoverButton"]:hover {{
        animation: none;
        transform: scale(1.1) translateY(-4px);
        filter: drop-shadow(0 10px 18px rgba(201, 78, 78, 0.5)) !important;
    }}
    div[data-testid="stPopoverBody"] {{
        width: 310px !important;
        max-width: 92vw !important;
        border-radius: 12px !important;
        border: 1.5px solid #4A1414 !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22) !important;
    }}
    .cb-header {{
        display: flex;
        align-items: center;
        gap: 10px;
        background: linear-gradient(90deg, #4A1414 0%, #C94E4E 100%);
        color: #F8FCAC;
        padding: 8px 12px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 13px;
        margin-bottom: 8px;
    }}
    .cb-header-img {{
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background-color: #F8FCAC;
        border: 2px solid #B7DABB;
        padding: 2px;
        object-fit: contain;
        flex-shrink: 0;
    }}
    .cb-header small {{
        display: block;
        color: #FFFFFF;
        font-weight: 500;
        font-size: 10.5px;
        opacity: 0.9;
    }}
    .cb-summary-card {{
        background-color: #FFFDF5;
        border: 1px solid #C94E4E;
        border-left: 4px solid #4A1414;
        border-radius: 6px;
        padding: 8px 10px;
        font-size: 12px;
        color: #4A1414;
        margin-top: 4px;
    }}

    /* Header Banner */
    .dash-banner {{
        background: linear-gradient(90deg, #4A1414 0%, #6E2121 65%, #C94E4E 100%);
        color: #F8FCAC;
        padding: 10px 16px;
        border-radius: 8px;
        border-bottom: 4px solid #B7DABB;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .dash-banner-title {{
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.4px;
        margin: 0;
    }}
    .dash-banner-sub {{
        font-size: 11px;
        color: #FFFFFF;
        opacity: 0.9;
        margin-top: 2px;
    }}

    /* Scorecard Utama (Scorecard 1 & 2) */
    .sc-main-box {{
        background: linear-gradient(135deg, #4A1414 0%, #631C1C 100%);
        border: 1.5px solid #4A1414;
        border-left: 6px solid #C94E4E;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 4px;
        box-shadow: 0 3px 6px rgba(74, 20, 20, 0.14);
        text-align: center;
    }}
    .sc-main-title {{
        font-size: 11px;
        color: #F8FCAC;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}
    .sc-main-val {{
        font-size: 22px;
        color: #FFFFFF;
        font-weight: 900;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }}
    .sc-main-sub {{
        font-size: 10.5px;
        color: #B7DABB;
        font-weight: 600;
        margin-top: 1px;
    }}

    /* Scorecard Tahapan & Ringkasan */
    .sc-stage-box {{
        background-color: #FFFFFF;
        border: 1.5px solid #4A1414;
        border-top: 4px solid #4A1414;
        border-radius: 7px;
        padding: 7px 10px;
        margin-bottom: 6px;
        box-shadow: 0 2px 4px rgba(74, 20, 20, 0.08);
        text-align: center;
    }}
    .sc-stage-title {{
        font-size: 10.5px;
        color: #C94E4E;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .sc-stage-sqft {{
        font-size: 16px;
        color: #4A1414;
        font-weight: 900;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }}
    .sc-stage-lot {{
        display: inline-block;
        background-color: #B7DABB;
        color: #4A1414;
        font-size: 10.5px;
        font-weight: 800;
        padding: 1px 8px;
        border-radius: 10px;
        margin-top: 3px;
    }}
    .sc-stage-sub {{
        font-size: 9.5px;
        color: #5C3A3A;
        margin-top: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}

    /* Card Wrapper & Tabel Ramping 1 Page View */
    .stage-wrapper {{
        width: 100%;
        overflow: hidden;
        margin-bottom: 14px;
        border-radius: 7px;
        border: 1.5px solid #4A1414;
        box-shadow: 0 2px 6px rgba(74, 20, 20, 0.10);
        background-color: #FFFFFF;
    }}
    table.wip-table {{
        width: 100%;
        table-layout: fixed;
        border-collapse: collapse;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 9.8px;
        line-height: 1.2;
        background-color: #FFFFFF;
    }}
    table.wip-table th, table.wip-table td {{
        border: 1px solid #4A1414;
        padding: 2.5px 3px;
        overflow: hidden;
        text-overflow: ellipsis;
        vertical-align: middle;
        text-align: center !important;
    }}
    table.wip-table tr:first-child th {{ border-top: none; }}
    table.wip-table tr:last-child td {{ border-bottom: none; }}
    table.wip-table tr th:first-child,
    table.wip-table tr td:first-child {{ border-left: none; }}
    table.wip-table tr th:last-child,
    table.wip-table tr td:last-child {{ border-right: none; }}

    .hdr-tls {{
        background-color: #C94E4E;
        color: #FFFFFF;
        font-weight: 800;
        text-align: center !important;
        font-size: 9px;
        padding: 3px 1px !important;
    }}
    .hdr-stage {{
        background-color: #4A1414;
        color: #F8FCAC;
        font-weight: 800;
        text-align: center !important;
        font-size: 10.5px;
        letter-spacing: 0.2px;
        padding: 4px 4px !important;
    }}
    .hdr-col {{
        background-color: #F8FCAC;
        color: #4A1414;
        font-weight: 800;
        text-align: center !important;
        font-size: 9.2px;
        padding: 3px 2px !important;
    }}
    .sub-row {{
        background-color: #B7DABB;
        font-weight: 800;
        color: #4A1414;
        text-align: center !important;
        font-size: 9.8px;
    }}
    table.wip-table tbody tr:nth-child(even) {{
        background-color: #FDFDF6;
    }}
    table.wip-table tbody tr:hover {{
        background-color: #F8FCAC;
    }}

    /* Indikator Status TLS (1 Page View) */
    .tls-minor {{
        background-color: #F4D03F !important;
        color: #F4D03F !important;
        user-select: none;
        padding: 2px 1px !important;
    }}
    .tls-major {{
        background-color: #E67E22 !important;
        color: #E67E22 !important;
        user-select: none;
        padding: 2px 1px !important;
    }}
    .tls-critical {{
        background-color: #C94E4E !important;
        color: #C94E4E !important;
        user-select: none;
        padding: 2px 1px !important;
    }}
    .tls-ok {{
        background-color: #B7DABB !important;
        color: #B7DABB !important;
        user-select: none;
        padding: 2px 1px !important;
    }}
    .tls-blank {{
        background-color: #FFFFFF !important;
        color: #FFFFFF !important;
        padding: 2px 1px !important;
    }}

    .cell-num {{
        text-align: center !important;
        font-variant-numeric: tabular-nums;
        font-weight: 600;
        color: #4A1414;
        white-space: nowrap;
    }}
    .cell-center {{
        text-align: center !important;
        color: #2B1111;
        white-space: nowrap;
    }}
    .cell-wrap {{
        text-align: center !important;
        color: #2B1111;
        white-space: normal;
        word-break: break-word;
        font-size: 9.2px;
        line-height: 1.15;
    }}

    /* Tabel Halaman Historis PO Retanning (ET - FE) */
    .hist-wrapper {{
        width: 100%;
        max-height: 72vh;
        overflow: auto;
        border: 1.5px solid #4A1414;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(74, 20, 20, 0.10);
        background-color: #FFFFFF;
    }}
    table.hist-table {{
        width: 100%;
        border-collapse: collapse;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 10.5px;
        line-height: 1.25;
        background-color: #FFFFFF;
    }}
    table.hist-table th, table.hist-table td {{
        border: 1px solid #4A1414;
        padding: 4px 6px;
        vertical-align: middle;
        text-align: center;
    }}
    table.hist-table thead th {{
        position: sticky;
        z-index: 2;
    }}
    table.hist-table thead tr:nth-child(1) th {{
        top: 0;
        background-color: #4A1414;
        color: #F8FCAC;
        font-weight: 800;
        font-size: 10.5px;
        letter-spacing: 0.3px;
    }}
    table.hist-table thead tr:nth-child(2) th {{
        top: 25px;
        background-color: #F8FCAC;
        color: #4A1414;
        font-weight: 800;
        font-size: 10px;
    }}
    table.hist-table th.sticky-po,
    table.hist-table td.sticky-po {{
        position: sticky;
        left: 0;
        z-index: 3;
        min-width: 135px;
        max-width: 170px;
        font-weight: 800;
    }}
    table.hist-table thead th.sticky-po {{
        z-index: 4;
        background-color: #C94E4E !important;
        color: #FFFFFF !important;
    }}
    table.hist-table tbody td.sticky-po {{
        background-color: #FFFDF5;
        color: #4A1414;
        white-space: nowrap;
    }}
    table.hist-table tbody tr:nth-child(even) {{
        background-color: #FDFDF6;
    }}
    table.hist-table tbody tr:hover {{
        background-color: #F8FCAC;
    }}
    table.hist-table tbody tr:hover td.sticky-po {{
        background-color: #F8FCAC;
    }}
    .hist-tls-critical,
    .hist-tls-major,
    .hist-tls-problem {{
        background-color: #C94E4E !important;
        color: #FFFFFF !important;
        font-weight: 800;
        white-space: nowrap;
    }}
    .hist-tls-minor {{
        background-color: #F4D03F !important;
        color: #4A1414 !important;
        font-weight: 800;
        white-space: nowrap;
    }}
    .hist-tls-potential {{
        background-color: #F39C12 !important;
        color: #FFFFFF !important;
        font-weight: 800;
        white-space: nowrap;
    }}
    .hist-tls-ok {{
        background-color: #B7DABB !important;
        color: #4A1414 !important;
        font-weight: 700;
        white-space: nowrap;
    }}
    .cell-remark {{
        text-align: left !important;
        min-width: 140px;
        max-width: 240px;
        white-space: normal;
        word-break: break-word;
        color: #2B1111;
    }}
    .cell-empty {{
        color: #C5B3B3;
    }}
    hr {{
        border: none;
        border-top: 2px solid #B7DABB;
        margin: 0.45rem 0 0.75rem 0;
    }}

    /* --- STYLING TABS OVERVIEW WIP (BAR GELAP + TAB AKTIF PUTIH) --- */
    .stApp div[data-testid="stTabs"] div[data-baseweb="tab-list"],
    .stApp .stTabs div[role="tablist"] {{
        background: linear-gradient(180deg, #424242 0%, #2C2C2C 100%) !important;
        padding: 6px 10px 0px 10px !important;
        border-radius: 6px !important;
        border: none !important;
        display: flex !important;
        align-items: flex-end !important;
        gap: 6px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18) !important;
    }}

    .stApp div[data-testid="stTabs"] [role="tab"],
    .stApp .stTabs button[data-baseweb="tab"] {{
        background-color: transparent !important;
        color: #FFFFFF !important;
        padding: 10px 28px !important;
        margin: 0 !important;
        border: none !important;
        border-radius: 7px 7px 0 0 !important;
        height: auto !important;
        min-height: 40px !important;
        transition: background-color 0.2s ease, color 0.2s ease !important;
    }}

    /* Teks tab tidak aktif -> PUTIH */
    .stApp div[data-testid="stTabs"] [role="tab"] p,
    .stApp div[data-testid="stTabs"] [role="tab"] span,
    .stApp div[data-testid="stTabs"] [role="tab"] div[data-testid="stMarkdownContainer"] p,
    .stApp .stTabs button[data-baseweb="tab"] p {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 13.5px !important;
        letter-spacing: 0.2px !important;
        margin: 0 !important;
        opacity: 1 !important;
    }}

    /* Hover pada tab tidak aktif -> highlight tipis agar responsif */
    .stApp div[data-testid="stTabs"] [role="tab"]:hover,
    .stApp .stTabs button[data-baseweb="tab"]:hover {{
        background-color: rgba(255, 255, 255, 0.12) !important;
    }}

    /* Tab AKTIF -> kotak PUTIH solid dengan sudut atas membulat & teks MERAH GELAP */
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"],
    .stApp .stTabs button[data-baseweb="tab"][aria-selected="true"] {{
        background-color: #FFFFFF !important;
        border-radius: 7px 7px 0 0 !important;
        box-shadow: none !important;
    }}
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] span,
    .stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] div[data-testid="stMarkdownContainer"] p,
    .stApp .stTabs button[data-baseweb="tab"][aria-selected="true"] p {{
        color: #8B1A1A !important;
        font-weight: 800 !important;
    }}

    /* Hilangkan garis merah & abu-abu bawaan Streamlit */
    .stApp div[data-baseweb="tab-highlight"],
    .stApp div[data-baseweb="tab-border"] {{
        display: none !important;
        height: 0px !important;
        background-color: transparent !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- CSS KHUSUS TOMBOL REFRESH TRANSPARAN (STREAMLIT BARU & LAMA) ---
st.markdown(
    f"""
    <style>
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
        background-color: transparent !important;
        background-image: url("{REFRESH_ICON_URL}") !important;
        background-size: 18px 18px !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 50% !important;
        width: 28px !important;
        height: 28px !important;
        min-height: 28px !important;
        min-width: 28px !important;
        padding: 0 !important;
        margin-top: 4px !important;
        color: transparent !important;
        transition: transform 0.35s ease, opacity 0.2s ease, background-color 0.2s ease !important;
    }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover,
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:hover {{
        background-color: rgba(0, 0, 0, 0.06) !important;
        background-image: url("{REFRESH_ICON_URL}") !important;
        transform: rotate(180deg);
        opacity: 0.85;
    }}
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:focus,
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:active,
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:focus,
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"]:active {{
        background-color: transparent !important;
        box-shadow: none !important;
        outline: none !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- INISIALISASI STATE HALAMAN ---
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview WIP"

PAGES = [
    ("Overview WIP", "Overview WIP"),
    ("1 Page View", "1 Page View"),
    ("Historis PO Retanning", "Historis PO Retanning"),
]

# --- NAVIGASI SIDEBAR ---
with st.sidebar:
    st.markdown(
        """
        <div class="sb-header-title">ASI TANNERY WIP MONITORING</div>
        """,
        unsafe_allow_html=True,
    )

    for page_key, page_label in PAGES:
        if st.session_state["active_page"] == page_key:
            st.markdown(
                f"""
                <div class="sb-active-card">
                    <span class="sb-active-text">{page_label}</span>
                    <span class="sb-active-badge">AKTIF</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            if st.button(
                page_label,
                key=f"nav_{page_key}",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state["active_page"] = page_key
                st.rerun()

    # Baris paling bawah (flexbox + border atas): ASI Tannery WIP Data + Tombol Gambar Refresh Transparan
    sb_col_info, sb_col_btn = st.columns([4.2, 1.0], vertical_alignment="center")
    with sb_col_info:
        st.markdown(
            """
            <div class="sb-footer-box">
                <b>ASI Tannery WIP Data</b>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with sb_col_btn:
        if st.button(" ", key="btn_refresh_icon", help="Refresh Semua Data", type="primary"):
            st.cache_data.clear()
            st.rerun()

selected_page = st.session_state["active_page"]


# ==============================================================================
# HELPER FUNCTIONS UMUM
# ==============================================================================
def parse_num(val) -> float:
    if pd.isna(val):
        return 0.0
    s = str(val).strip()
    if not s or s.startswith("#"):
        return 0.0
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts[-1]) == 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def format_sqft(val: float) -> str:
    formatted = f"{val:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def format_int(val: float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


# ==============================================================================
# HALAMAN 0: OVERVIEW WIP
# ==============================================================================
def col_to_idx_0(col_letter: str) -> int:
    idx = 0
    for ch in col_letter.strip().upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


@st.cache_data(ttl=60, show_spinner=False)
def load_tls_scorecard_summary(
    title_col: str,
    lot_col: str,
    sqft_col: str,
    tls_col: str,
    artikel_col: str,
    origin_col: str,
    jenis_col: str,
    sqft_sum_range: bool = False,
    row_start: int = 4,
    row_end: int = 33,
    default_title: str = "Scorecard",
) -> dict:
    raw = fetch_raw_1pv_sheet()
    n_rows, n_cols = raw.shape

    def safe_cell(r: int, c: int) -> str:
        if r < n_rows and c < n_cols:
            return str(raw.iat[r, c]).strip()
        return ""

    c_title = col_to_idx_0(title_col)
    c_lot = col_to_idx_0(lot_col)
    c_sqft = col_to_idx_0(sqft_col)
    c_tls = col_to_idx_0(tls_col)
    c_art = col_to_idx_0(artikel_col)
    c_ori = col_to_idx_0(origin_col)
    c_jns = col_to_idx_0(jenis_col)

    r0 = row_start - 1
    r1 = min(row_end, n_rows)

    title_val = safe_cell(0, c_title) or default_title

    # Header dari baris 2 (index 1)
    hdr_artikel = safe_cell(1, c_art) or "Artikel"
    hdr_origin = safe_cell(1, c_ori) or "Origin"
    hdr_jenis = safe_cell(1, c_jns) or "Jenis"
    hdr_sqft = safe_cell(1, c_sqft) or "Sqft"

    # Total Lot dari baris 3 (index 2)
    total_lot = int(round(parse_num(safe_cell(2, c_lot))))

    # Total Sqft: dari SUM range (row 4–33) atau langsung dari sel baris 3 (index 2)
    if sqft_sum_range:
        total_sqft = sum(parse_num(safe_cell(r, c_sqft)) for r in range(r0, r1))
    else:
        total_sqft = parse_num(safe_cell(2, c_sqft))

    # TLS & List PO Problem (row 4–33)
    minor_cnt = 0
    major_cnt = 0
    critical_cnt = 0
    problem_list = []

    for r in range(r0, r1):
        val_up = safe_cell(r, c_tls).upper()

        level = None
        if "CRITICAL" in val_up:
            critical_cnt += 1
            level = "Critical"
            badge_cls = "badge-tls-critical"
            priority = 1
        elif "MAJOR" in val_up:
            major_cnt += 1
            level = "Major"
            badge_cls = "badge-tls-major"
            priority = 2
        elif "MINOR" in val_up:
            minor_cnt += 1
            level = "Minor"
            badge_cls = "badge-tls-minor"
            priority = 3

        if level:
            problem_list.append({
                "priority": priority,
                "status": level,
                "badge_cls": badge_cls,
                "artikel": safe_cell(r, c_art) or "-",
                "origin": safe_cell(r, c_ori) or "-",
                "jenis": safe_cell(r, c_jns) or "-",
                "sqft": parse_num(safe_cell(r, c_sqft)),
            })

    problem_list.sort(key=lambda x: x["priority"])

    if critical_cnt > 0:
        status_cls = "lvl-critical"
        status_lbl = "Critical Problem"
    elif major_cnt > 0:
        status_cls = "lvl-major"
        status_lbl = "Major Problem"
    elif minor_cnt > 0:
        status_cls = "lvl-minor"
        status_lbl = "Minor Problem"
    else:
        status_cls = "lvl-safe"
        status_lbl = "Safe"

    return {
        "title": title_val,
        "total_lot": total_lot,
        "total_sqft": total_sqft,
        "minor": minor_cnt,
        "major": major_cnt,
        "critical": critical_cnt,
        "status_cls": status_cls,
        "status_lbl": status_lbl,
        "tls_label": f"TLS ({tls_col}{row_start} – {tls_col}{row_end})",
        "headers": {
            "artikel": hdr_artikel,
            "origin": hdr_origin,
            "jenis": hdr_jenis,
            "sqft": hdr_sqft,
        },
        "problem_list": problem_list,
    }


def render_tls_scorecard_html(info: dict) -> str:
    items = info.get("problem_list", [])
    hdr = info.get("headers", {})

    if not items:
        inline_list_html = (
            '<div class="sc-tls-safe-note">Tidak ada Minor, Major, maupun Critical Problem.</div>'
        )
    else:
        rows_html = ""
        for item in items:
            rows_html += (
                f"<tr>"
                f"<td><span class='{item['badge_cls']}'>{item['status']}</span></td>"
                f"<td style='text-align:left;'>{item['artikel']}</td>"
                f"<td>{item['origin']}</td>"
                f"<td>{item['jenis']}</td>"
                f"<td style='text-align:right;font-variant-numeric:tabular-nums;'>{format_sqft(item['sqft'])}</td>"
                f"</tr>"
            )
        inline_list_html = (
            f'<table class="tls-inline-table">'
            f"<thead><tr>"
            f"<th>TLS</th>"
            f"<th>{hdr.get('artikel', 'Artikel')}</th>"
            f"<th>{hdr.get('origin', 'Origin')}</th>"
            f"<th>{hdr.get('jenis', 'Jenis')}</th>"
            f"<th>{hdr.get('sqft', 'Sqft')}</th>"
            f"</tr></thead>"
            f"<tbody>{rows_html}</tbody>"
            f"</table>"
        )

    return f"""
    <div class="sc-tls-card {info['status_cls']}">
        <div class="sc-tls-header">
            <span class="sc-tls-title">{info['title']}</span>
            <span class="sc-tls-badge">{info['status_lbl']}</span>
        </div>
        <div class="sc-tls-metrics">
            <div class="sc-tls-metric-box">
                <div class="sc-tls-metric-lbl">Total Lot</div>
                <div class="sc-tls-metric-val">{format_int(info['total_lot'])}</div>
            </div>
            <div class="sc-tls-metric-box">
                <div class="sc-tls-metric-lbl">Total Sqft</div>
                <div class="sc-tls-metric-val">{format_sqft(info['total_sqft'])}</div>
            </div>
        </div>
        <div class="sc-tls-divider">{info['tls_label']}</div>
        <div class="sc-tls-counts">
            <div class="sc-tls-pill">Minor<b>{info['minor']}</b></div>
            <div class="sc-tls-pill">Major<b>{info['major']}</b></div>
            <div class="sc-tls-pill">Critical<b>{info['critical']}</b></div>
        </div>
        <details class="sc-tls-details">
            <summary><span class="sc-tls-arrow">▾</span><span>List PO Problem</span></summary>
            <div class="sc-tls-inline-wrap">
                {inline_list_html}
            </div>
        </details>
    </div>
    """


def render_page_overview_wip():
    if BANNER_IMG_URL:
        st.markdown(
            f"""
            <div class="overview-banner-box">
                <img src="{BANNER_IMG_URL}" alt="Banner Overview WIP">
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab_ringkasan, tab_historis_tls = st.tabs(["Ringkasan 1 Page", "Historis TLS"])

    with tab_ringkasan:
        try:
            # Scorecard 1: Container
            container_info = load_tls_scorecard_summary(
                title_col="N",
                lot_col="M",
                sqft_col="O",
                tls_col="K",
                artikel_col="N",
                origin_col="M",
                jenis_col="Q",
                sqft_sum_range=True,   # SUM(O4:O33)
                row_start=4,
                row_end=33,
                default_title="Container",
            )

            # Scorecard 2: Stock Pickle
            stock_pickle_info = load_tls_scorecard_summary(
                title_col="X",
                lot_col="W",
                sqft_col="Y",
                tls_col="U",           # U4:U33
                artikel_col="X",
                origin_col="W",
                jenis_col="Z",
                sqft_sum_range=False,  # Langsung dari sel Y3
                row_start=4,
                row_end=33,
                default_title="Stock Pickle",
            )

            # Scorecard 3: Pickle Siap Turun
            pickle_siap_turun_info = load_tls_scorecard_summary(
                title_col="AG",
                lot_col="AF",
                sqft_col="AH",
                tls_col="AD",          # AD4:AD33
                artikel_col="AG",
                origin_col="AF",
                jenis_col="AI",
                sqft_sum_range=False,  # Langsung dari sel AH3
                row_start=4,
                row_end=33,
                default_title="Pickle Siap Turun",
            )

            col_c1, col_c2, col_c3, col_c4 = st.columns(4)
            with col_c1:
                st.markdown(render_tls_scorecard_html(container_info), unsafe_allow_html=True)
            with col_c2:
                st.markdown(render_tls_scorecard_html(stock_pickle_info), unsafe_allow_html=True)
            with col_c3:
                st.markdown(render_tls_scorecard_html(pickle_siap_turun_info), unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Gagal membaca sheet `{SHEET_1PV}`: {e}")

    with tab_historis_tls:
        st.info("Isi tab **Historis TLS** nanti di sini.")


# ==============================================================================
# HALAMAN 1: 1 PAGE VIEW (WIP & STOCK MONITORING)
# ==============================================================================
HEADER_KEYWORDS = {
    "partai", "no. partai", "no partai", "lot", "total lot", "container",
    "no container", "no. container", "kontainer", "no kontainer",
    "no. kontainer", "bl", "artikel", "origin", "jenis", "grade",
    "grade finish", "sqft", "sf", "total sqft", "spo", "lbr", "lembar",
    "pcs", "qty", "size", "tebal", "supplier", "tgl", "tanggal", "eta",
    "status", "arahan", "keterangan", "ket", "kode",
}

SQFT_COLS = {"sqft", "sf", "total sqft"}
LOT_COLS = {"total lot", "lot"}
COUNT_COLS = {"lbr", "lembar", "pcs", "qty"}

COMPACT_LABELS = {
    "partai": "Partai",
    "no. partai": "Partai",
    "no partai": "Partai",
    "container": "Container",
    "no container": "Container",
    "no. container": "Container",
    "kontainer": "Kontainer",
    "artikel": "Artikel",
    "origin": "Orig",
    "jenis": "Jns",
    "grade": "Grd",
    "grade finish": "Grd",
    "sqft": "Sqft",
    "sf": "Sqft",
    "spo": "SPO",
    "total lot": "Lot",
    "lot": "Lot",
    "kode": "Kode",
    "lbr": "Lbr",
    "lembar": "Lbr",
    "pcs": "Pcs",
    "qty": "Qty",
    "size": "Size",
    "tebal": "Tbl",
    "supplier": "Supp",
    "tgl": "Tgl",
    "tanggal": "Tgl",
    "eta": "ETA",
    "status": "Status",
    "arahan": "Arahan",
    "keterangan": "Ket",
}

COL_WEIGHTS = {
    "partai": 14.5,
    "no. partai": 14.5,
    "no partai": 14.5,
    "container": 16.0,
    "no container": 16.0,
    "no. container": 16.0,
    "kontainer": 16.0,
    "artikel": 26.0,
    "origin": 10.0,
    "jenis": 9.5,
    "grade": 8.0,
    "grade finish": 8.5,
    "sqft": 14.0,
    "sf": 14.0,
    "spo": 14.5,
    "total lot": 8.5,
    "lot": 8.5,
    "kode": 9.0,
    "lbr": 9.5,
    "lembar": 9.5,
    "pcs": 9.5,
    "qty": 9.5,
    "size": 10.5,
    "tebal": 9.5,
    "supplier": 14.0,
    "tgl": 11.5,
    "tanggal": 11.5,
    "eta": 11.5,
    "status": 12.0,
    "arahan": 16.0,
    "keterangan": 15.0,
}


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
    vals = set()
    for col in df.columns:
        if str(col).strip().lower() in candidates:
            clean_series = df[col].fillna("").astype(str).str.strip()
            for v in clean_series.unique():
                if v and v.lower() != "nan":
                    vals.add(v)
    return ["Semua"] + sorted(vals)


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
    n_rows, n_cols = raw.shape
    first_val = str(raw.iat[r, c]).strip()
    if not first_val or first_val.lower() in {"tls", "light", "w. kirim", "wk", "week kirim"}:
        return False, [], []

    if c > 0:
        left_val = str(raw.iat[r, c - 1]).strip().lower()
        if left_val in HEADER_KEYWORDS:
            return False, [], []

    headers = []
    col_indices = []
    for offset in range(0, 12):
        if c + offset >= n_cols:
            break
        h_val = str(raw.iat[r, c + offset]).strip()
        if h_val:
            if offset > 0 and h_val.lower() in {"tls", "light"}:
                break
            if h_val.lower() not in {"w. kirim", "wk", "week kirim"}:
                headers.append(h_val)
                col_indices.append(c + offset)
        else:
            break

    if len(headers) < 3:
        return False, [], []

    matched_kw = sum(1 for h in headers if h.lower() in HEADER_KEYWORDS)
    if matched_kw < 2:
        return False, [], []

    return True, headers, col_indices


def is_sheet_subtotal_row(raw: pd.DataFrame, sub_r: int, headers: list, col_indices: list) -> bool:
    if sub_r >= raw.shape[0]:
        return False

    row_vals = [str(raw.iat[sub_r, idx]).strip() for idx in col_indices]
    if not any(row_vals):
        return False

    text_col_vals = []
    has_numeric_sub = False
    for h_name, val in zip(headers, row_vals):
        h_low = h_name.lower()
        if h_low in {"artikel", "jenis", "grade", "grade finish", "spo"}:
            text_col_vals.append(val)
        elif val:
            cleaned = val.replace(".", "").replace(",", "").replace("-", "").strip()
            if cleaned.isdigit():
                has_numeric_sub = True

    return has_numeric_sub and all(v == "" for v in text_col_vals)


@st.cache_data(ttl=60)
def load_and_parse_1pv():
    raw = fetch_raw_1pv_sheet()
    n_rows, n_cols = raw.shape

    header_anchors = []
    title_cells = set()

    for r in range(n_rows):
        for c in range(n_cols):
            ok, headers, col_indices = is_table_header_row(raw, r, c)
            if ok:
                header_anchors.append((r, c, headers, col_indices))
                if r > 0:
                    for offset in range(0, len(headers) + 1):
                        if c + offset < n_cols:
                            title_cells.add((r - 1, c + offset))

    anchor_coords = {(r, c) for r, c, _, _ in header_anchors}

    blocks = []
    for r, c, headers, col_indices in header_anchors:
        title_parts = []
        if r > 0:
            for offset in range(0, len(headers) + 1):
                if c + offset < n_cols:
                    val = str(raw.iat[r - 1, c + offset]).strip()
                    if val and val not in title_parts:
                        title_parts.append(val)

        if len(title_parts) >= 2:
            stage_code = title_parts[0]
            stage_name = " — ".join(title_parts[1:])
        elif len(title_parts) == 1:
            stage_code = title_parts[0]
            stage_name = ""
        else:
            stage_code = f"Blok {len(blocks) + 1}"
            stage_name = ""

        has_tls = False
        tls_col_idx = None
        for back in (2, 1):
            if c - back >= 0:
                above_tls = str(raw.iat[r, c - back]).strip().lower()
                sub_tls = str(raw.iat[r + 1, c - back]).strip().lower() if r + 1 < n_rows else ""
                if "tls" in above_tls or "light" in above_tls or "light" in sub_tls:
                    has_tls = True
                    tls_col_idx = c - back
                    break

        data_start = r + 1
        sheet_sub_lot = None
        sheet_sub_sqft = None

        if is_sheet_subtotal_row(raw, r + 1, headers, col_indices):
            data_start = r + 2
            for i_h, h_name in enumerate(headers):
                if h_name.lower() in SQFT_COLS:
                    val_sq = str(raw.iat[r + 1, col_indices[i_h]]).strip()
                    if val_sq and not val_sq.startswith("#"):
                        sheet_sub_sqft = parse_num(val_sq)
                    break

            lot_idx_candidates = []
            for i_h, h_name in enumerate(headers):
                if h_name.lower() in LOT_COLS:
                    lot_idx_candidates.append(col_indices[i_h])
            lot_idx_candidates.append(col_indices[0])

            for cand_c in lot_idx_candidates:
                cand_val = str(raw.iat[r + 1, cand_c]).strip()
                if cand_val and not cand_val.startswith("#"):
                    cleaned = cand_val.replace(".", "").replace(",", "").strip()
                    if cleaned.isdigit():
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

            if not any(row_vals):
                continue
            if any(v.startswith("#") for v in row_vals):
                continue

            row_dict = {
                "Light": str(raw.iat[dr, tls_col_idx]).strip() if (has_tls and tls_col_idx is not None) else "",
            }
            sqft_val = 0.0
            lot_val = 1.0
            qty_val = 0.0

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

        df_block = pd.DataFrame(records).fillna("")
        blocks.append(
            {
                "code": stage_code,
                "name": stage_name,
                "has_tls": has_tls,
                "headers": headers,
                "df": df_block,
                "row_pos": r,
                "col_pos": c,
                "sheet_sub_lot": sheet_sub_lot,
                "sheet_sub_sqft": sheet_sub_sqft,
            }
        )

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


def get_col_widths(headers: list, has_tls: bool) -> list:
    raw_weights = []
    if has_tls:
        raw_weights.append(4.2)
    for h in headers:
        raw_weights.append(COL_WEIGHTS.get(h.lower(), 11.5))
    total_w = sum(raw_weights)
    return [round((w / total_w) * 100, 2) for w in raw_weights]


def get_tls_cell_html(light_val: str, first_col_val: str) -> str:
    status_up = light_val.strip().upper()
    if "CRITICAL" in status_up:
        return f'<td class="tls-critical" title="{light_val}">{light_val}</td>'
    if "MAJOR" in status_up:
        return f'<td class="tls-major" title="{light_val}">{light_val}</td>'
    if "MINOR" in status_up:
        return f'<td class="tls-minor" title="{light_val}">{light_val}</td>'
    if status_up or first_col_val.strip():
        title_txt = light_val if status_up else "Normal / Ready"
        return f'<td class="tls-ok" title="{title_txt}">{light_val}</td>'
    return f'<td class="tls-blank">{light_val}</td>'


def render_stage_table(block: dict) -> str:
    fdf = block["fdf"]
    headers = block["headers"]
    has_tls = block["has_tls"]
    n_data_cols = len(headers)
    widths = get_col_widths(headers, has_tls)
    has_lot_col = any(h.lower() in LOT_COLS for h in headers)

    html = '<div class="stage-wrapper"><table class="wip-table">'
    html += "<colgroup>"
    for w in widths:
        html += f'<col style="width:{w}%;">'
    html += "</colgroup><thead>"

    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-tls">TLS</th>'
    if block["name"]:
        html += f'<th class="hdr-stage">{block["code"]}</th>'
        html += f'<th class="hdr-stage" colspan="{max(n_data_cols - 1, 1)}">{block["name"]}</th>'
    else:
        html += f'<th class="hdr-stage" colspan="{n_data_cols}">{block["code"]}</th>'
    html += "</tr>"

    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-col" title="Light">L</th>'
    for h in headers:
        short_h = COMPACT_LABELS.get(h.lower(), h)
        html += f'<th class="hdr-col" title="{h}">{short_h}</th>'
    html += "</tr>"

    html += '<tr class="sub-row">'
    if has_tls:
        html += "<td></td>"
    count_placed = False
    for idx_h, h in enumerate(headers):
        h_low = h.lower()
        if h_low in LOT_COLS:
            html += f'<td class="cell-num">{format_int(block["partai_cnt"])}</td>'
            count_placed = True
        elif not has_lot_col and idx_h == 0 and not count_placed:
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
        total_cols = n_data_cols + (1 if has_tls else 0)
        html += f'<tr><td colspan="{total_cols}" class="cell-center" style="color:#C94E4E;font-weight:600;padding:6px;">Kosong / Tidak ada data</td></tr>'
    else:
        first_col_name = headers[0]
        for _, row in fdf.iterrows():
            html += "<tr>"
            if has_tls:
                light_val = str(row.get("Light", "")).strip()
                first_val = str(row.get(first_col_name, "")).strip()
                html += get_tls_cell_html(light_val, first_val)

            for h in headers:
                val = str(row.get(h, "")).strip()
                h_low = h.lower()
                if h_low in SQFT_COLS:
                    html += f'<td class="cell-num">{format_sqft(parse_num(val))}</td>'
                elif h_low in LOT_COLS or h_low in COUNT_COLS:
                    html += f'<td class="cell-num">{format_int(parse_num(val)) if val else ""}</td>'
                elif h_low in {"artikel", "supplier", "arahan", "keterangan"}:
                    html += f'<td class="cell-wrap" title="{val}">{val}</td>'
                else:
                    html += f'<td class="cell-center" title="{val}">{val}</td>'
            html += "</tr>"

    html += "</tbody></table></div>"
    return html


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
        """
        <div class="dash-banner">
            <div>
                <div class="dash-banner-title">1 PAGE VIEW — WIP & STOCK MONITORING</div>
                <div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • Scorecard & Compact Auto-Fit Tables</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    f1, f2, f3, f4, f5, f6 = st.columns([2.2, 1.1, 1.0, 1.0, 1.3, 0.9])
    artikel_opts = get_unique_opts_ci(combined_df, {"artikel"})
    origin_opts = get_unique_opts_ci(combined_df, {"origin"})
    jenis_opts = get_unique_opts_ci(combined_df, {"jenis"})
    grade_opts = get_unique_opts_ci(combined_df, {"grade", "grade finish"})
    spo_opts = get_unique_opts_ci(combined_df, {"spo"})

    with f1:
        sel_artikel = st.selectbox("Artikel (C6)", artikel_opts, index=0)
    with f2:
        sel_origin = st.selectbox("Origin", origin_opts, index=0)
    with f3:
        sel_jenis = st.selectbox("Jenis", jenis_opts, index=0)
    with f4:
        sel_grade = st.selectbox("Grade", grade_opts, index=0)
    with f5:
        sel_spo = st.selectbox("SPO", spo_opts, index=0)
    with f6:
        cols_per_row = st.selectbox("Kolom", [2, 3, 4], index=1)

    is_unfiltered = (
        sel_artikel == "Semua"
        and sel_origin == "Semua"
        and sel_jenis == "Semua"
        and sel_grade == "Semua"
        and sel_spo == "Semua"
    )

    def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        out = df.copy()
        col_art = find_col_ci(out, {"artikel"})
        if sel_artikel != "Semua" and col_art:
            out = out[out[col_art].astype(str).str.strip() == sel_artikel]
        col_ori = find_col_ci(out, {"origin"})
        if sel_origin != "Semua" and col_ori:
            out = out[out[col_ori].astype(str).str.strip() == sel_origin]
        col_jns = find_col_ci(out, {"jenis"})
        if sel_jenis != "Semua" and col_jns:
            out = out[out[col_jns].astype(str).str.strip() == sel_jenis]
        col_grd = find_col_ci(out, {"grade", "grade finish"})
        if sel_grade != "Semua" and col_grd:
            out = out[out[col_grd].astype(str).str.strip() == sel_grade]
        col_spo = find_col_ci(out, {"spo"})
        if sel_spo != "Semua" and col_spo:
            out = out[out[col_spo].astype(str).str.strip() == sel_spo]
        return out

    filtered_blocks = []
    for b in blocks:
        fdf = apply_filters(b["df"])
        has_lot_col = any(h.lower() in LOT_COLS for h in b["headers"])

        if is_unfiltered and b["sheet_sub_lot"] is not None:
            partai_cnt = b["sheet_sub_lot"]
        elif has_lot_col and not fdf.empty:
            partai_cnt = int(round(float(fdf["_lot_num"].sum())))
        else:
            partai_cnt = len(fdf)

        if is_unfiltered and b["sheet_sub_sqft"] is not None:
            sqft_sum = b["sheet_sub_sqft"]
        else:
            sqft_sum = float(fdf["_sqft_num"].sum()) if not fdf.empty else 0.0

        qty_sum = float(fdf["_qty_num"].sum()) if not fdf.empty else 0.0
        filtered_blocks.append(
            {
                **b,
                "fdf": fdf,
                "partai_cnt": partai_cnt,
                "sqft_sum": sqft_sum,
                "qty_sum": qty_sum,
            }
        )

    def get_block_label(blk: dict) -> str:
        return f"{blk['code']} {blk['name']}".strip().lower()

    def collect_blocks_by_keywords(blks: list, keywords: list[str]) -> list[dict]:
        selected = []
        seen = set()
        for idx, b in enumerate(blks):
            lbl = get_block_label(b)
            if any(kw in lbl for kw in keywords):
                if idx not in seen:
                    seen.add(idx)
                    selected.append(b)
        return selected

    def collect_blocks_by_range(blks: list, start_keywords: list[str], end_keywords: list[str], fallback_keywords: list[str]) -> list[dict]:
        start_idx = None
        end_idx = None
        for idx, b in enumerate(blks):
            lbl = get_block_label(b)
            if start_idx is None and any(kw in lbl for kw in start_keywords):
                start_idx = idx
            if any(kw in lbl for kw in end_keywords):
                end_idx = idx

        selected = []
        seen = set()
        if start_idx is not None and end_idx is not None and start_idx <= end_idx:
            for idx in range(start_idx, end_idx + 1):
                seen.add(idx)
                selected.append(blks[idx])

        for idx, b in enumerate(blks):
            lbl = get_block_label(b)
            if any(kw in lbl for kw in fallback_keywords):
                if idx not in seen:
                    seen.add(idx)
                    selected.append(b)
        return selected

    kontainer_lot_c15 = int(round(parse_num(raw_sheet.iat[14, 2]))) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 2 else 0
    kontainer_sqft_d15 = float(parse_num(raw_sheet.iat[14, 3])) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 3 else 0.0

    kontainer_blks = collect_blocks_by_keywords(filtered_blocks, ["kontainer", "container"])
    if not is_unfiltered and kontainer_blks:
        sc3_lot = sum(b["partai_cnt"] for b in kontainer_blks)
        sc3_sqft = sum(b["sqft_sum"] for b in kontainer_blks)
    else:
        sc3_lot = kontainer_lot_c15
        sc3_sqft = kontainer_sqft_d15

    sc4_blks = collect_blocks_by_keywords(filtered_blocks, ["stock pickle", "pickle siap turun"])
    sc4_lot = sum(b["partai_cnt"] for b in sc4_blks)
    sc4_sqft = sum(b["sqft_sum"] for b in sc4_blks)

    sc5_blks = collect_blocks_by_range(
        filtered_blocks,
        start_keywords=["stock depickle", "depickle"],
        end_keywords=["pilling tanning"],
        fallback_keywords=["depickle", "tanning proses", "pilling tanning", "t-1", "t-2", "t-3", "t-4", "t-5"],
    )
    sc5_lot = sum(b["partai_cnt"] for b in sc5_blks)
    sc5_sqft = sum(b["sqft_sum"] for b in sc5_blks)

    sc6_blks = collect_blocks_by_keywords(filtered_blocks, ["wip tc", "siap turun po retanning"])
    sc6_lot = sum(b["partai_cnt"] for b in sc6_blks)
    sc6_sqft = sum(b["sqft_sum"] for b in sc6_blks)

    sc7_blks = collect_blocks_by_range(
        filtered_blocks,
        start_keywords=["stock retanning"],
        end_keywords=["hanging"],
        fallback_keywords=["stock retanning", "milling retanning", "retanning", "sammying", "setting", "vacuum", "hanging"],
    )
    sc7_lot = sum(b["partai_cnt"] for b in sc7_blks)
    sc7_sqft = sum(b["sqft_sum"] for b in sc7_blks)

    sc8_blks = collect_blocks_by_range(
        filtered_blocks,
        start_keywords=["milling"],
        end_keywords=["toggle"],
        fallback_keywords=["milling", "staking", "buffing", "dedusting", "toggle"],
    )
    sc7_codes = {b["code"] for b in sc7_blks}
    sc8_blks = [b for b in sc8_blks if b["code"] not in sc7_codes]
    sc8_lot = sum(b["partai_cnt"] for b in sc8_blks)
    sc8_sqft = sum(b["sqft_sum"] for b in sc8_blks)

    sc9_blks = collect_blocks_by_keywords(filtered_blocks, ["general check", "measuring"])
    sc9_lot = sum(b["partai_cnt"] for b in sc9_blks)
    sc9_sqft = sum(b["sqft_sum"] for b in sc9_blks)

    sc10_blks = collect_blocks_by_keywords(filtered_blocks, ["gudang"])
    sc10_lot = sum(b["partai_cnt"] for b in sc10_blks)
    sc10_sqft = sum(b["sqft_sum"] for b in sc10_blks)

    stage_scorecards = [
        {"title": "Kontainer", "lot": sc3_lot, "sqft": sc3_sqft, "sub": "Sel C15 & D15"},
        {"title": "Pickle", "lot": sc4_lot, "sqft": sc4_sqft, "sub": "Stock Pickle + Siap Turun"},
        {"title": "Tanning", "lot": sc5_lot, "sqft": sc5_sqft, "sub": "Stock Depickle s/d Pilling Tanning"},
        {"title": "TC", "lot": sc6_lot, "sqft": sc6_sqft, "sub": "WIP TC + Siap Turun PO Retanning"},
        {"title": "Retanning", "lot": sc7_lot, "sqft": sc7_sqft, "sub": "Stock Retanning s/d Hanging"},
        {"title": "Dry Mechanic", "lot": sc8_lot, "sqft": sc8_sqft, "sub": "Milling s/d Toggle"},
        {"title": "Finishing", "lot": sc9_lot, "sqft": sc9_sqft, "sub": "General Check + Measuring"},
        {"title": "Gudang", "lot": sc10_lot, "sqft": sc10_sqft, "sub": "Gudang"},
    ]

    grand_total_lot = sum(item["lot"] for item in stage_scorecards)
    grand_total_sqft = sum(item["sqft"] for item in stage_scorecards)

    top_c1, top_c2 = st.columns(2)
    with top_c1:
        st.markdown(
            f"""<div class="sc-main-box">
                <div class="sc-main-title">Total Lot</div>
                <div class="sc-main-val">{format_int(grand_total_lot)} Lot</div>
                <div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with top_c2:
        st.markdown(
            f"""<div class="sc-main-box" style="border-left-color:#B7DABB;">
                <div class="sc-main-title">Total Sqft</div>
                <div class="sc-main-val">{format_sqft(grand_total_sqft)}</div>
                <div class="sc-main-sub">Akumulasi Kontainer s/d Gudang</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<hr>", unsafe_allow_html=True)

    for r_start in range(0, len(stage_scorecards), 4):
        row_items = stage_scorecards[r_start : r_start + 4]
        sc_cols = st.columns(4)
        for col, sc in zip(sc_cols, row_items):
            with col:
                st.markdown(
                    f"""<div class="sc-stage-box">
                        <div class="sc-stage-title">{sc['title']}</div>
                        <div class="sc-stage-sqft">{format_sqft(sc['sqft'])}</div>
                        <div class="sc-stage-lot">{format_int(sc['lot'])} Lot</div>
                        <div class="sc-stage-sub" title="{sc['sub']}">{sc['sub']}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    st.markdown("<hr>", unsafe_allow_html=True)

    for i in range(0, len(filtered_blocks), cols_per_row):
        row_blocks = filtered_blocks[i : i + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, blk in zip(cols, row_blocks):
            with col:
                st.markdown(render_stage_table(blk), unsafe_allow_html=True)


# ==============================================================================
# HALAMAN 2: HISTORIS PO RETANNING (KOLOM ET - FE, BARIS 10 - AKHIR)
# ==============================================================================
def col_letter_to_idx(col_str: str) -> int:
    idx = 0
    for ch in col_str.strip().upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def idx_to_col_letter(idx: int) -> str:
    n = idx + 1
    chars = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(65 + rem))
    return "".join(reversed(chars))


def is_valid_cell(val: str) -> bool:
    s = str(val).strip()
    if not s or s in {"-", "–", "—", "0", "nan", "None"}:
        return False
    if s.startswith("#"):
        return False
    return True


@st.cache_data(ttl=60)
def load_po_retanning_history():
    raw = pd.read_csv(GVIZ_PO_RET_URL, header=None, dtype=str).fillna("")
    n_rows, n_cols = raw.shape

    et_idx = col_letter_to_idx("ET")
    fe_idx = min(col_letter_to_idx("FE"), n_cols - 1)

    if n_rows < 10 or et_idx >= n_cols:
        return pd.DataFrame(), [], None

    po_col_idx = None
    po_keywords = {"nomor po", "no. po", "no po", "po", "no.po"}
    for r in range(min(9, n_rows)):
        for c in range(et_idx):
            cell_low = str(raw.iat[r, c]).strip().lower()
            if cell_low in po_keywords:
                po_col_idx = c
                break
        if po_col_idx is not None:
            break

    if po_col_idx is None:
        for r in range(min(9, n_rows)):
            for c in range(et_idx):
                cell_low = str(raw.iat[r, c]).strip().lower()
                if "po" in cell_low and "post" not in cell_low and "posisi" not in cell_low:
                    po_col_idx = c
                    break
            if po_col_idx is not None:
                break

    if po_col_idx is None:
        po_col_idx = 0

    header_rows = []
    for r in range(min(9, n_rows)):
        row_slice = [str(raw.iat[r, c]).strip() for c in range(et_idx, fe_idx + 1)]
        if any(row_slice):
            header_rows.append(row_slice)

    n_et_fe = fe_idx - et_idx + 1
    if len(header_rows) >= 2:
        raw_group = header_rows[-2]
        raw_sub = header_rows[-1]
    elif len(header_rows) == 1:
        raw_group = [""] * n_et_fe
        raw_sub = header_rows[0]
    else:
        raw_group = [""] * n_et_fe
        raw_sub = [f"Kolom {idx_to_col_letter(c)}" for c in range(et_idx, fe_idx + 1)]

    group_headers = []
    last_grp = ""
    for g in raw_group:
        if g:
            last_grp = g
        group_headers.append(last_grp if last_grp else "UMUM")

    col_meta = []
    for offset in range(n_et_fe):
        c_idx = et_idx + offset
        col_let = idx_to_col_letter(c_idx)
        grp_name = group_headers[offset]
        sub_name = raw_sub[offset] if raw_sub[offset] else col_let
        is_tls = "tls" in sub_name.lower() or "light" in sub_name.lower() or "status" in sub_name.lower()
        col_meta.append(
            {
                "col_idx": c_idx,
                "col_letter": col_let,
                "group": grp_name,
                "sub": sub_name,
                "key": f"{col_let}__{grp_name}__{sub_name}",
                "is_tls": is_tls,
            }
        )

    records = []
    for r in range(9, n_rows):
        no_po = str(raw.iat[r, po_col_idx]).strip()
        if not is_valid_cell(no_po):
            continue
        if no_po.lower() in po_keywords or no_po.lower() in {"total", "subtotal", "grand total"}:
            continue

        et_fe_values = {}
        has_any_history = False
        filled_cols = []
        has_problem = False
        has_potential = False

        for m in col_meta:
            val = str(raw.iat[r, m["col_idx"]]).strip()
            et_fe_values[m["key"]] = val
            if is_valid_cell(val):
                has_any_history = True
                filled_cols.append(f"{m['group']} ({m['sub']})")
                val_up = val.upper()
                if "PROBLEM" in val_up:
                    has_problem = True
                if "POTENTIAL" in val_up:
                    has_potential = True

        if has_any_history:
            records.append(
                {
                    "Row_Sheet": r + 1,
                    "Nomor PO": no_po,
                    "_filled_count": len(filled_cols),
                    "_filled_summary": ", ".join(filled_cols),
                    "_has_problem": has_problem,
                    "_has_potential": has_potential,
                    **et_fe_values,
                }
            )

    df_hist = pd.DataFrame(records)
    return df_hist, col_meta, idx_to_col_letter(po_col_idx)


def render_page_historis_po():
    st.markdown(
        """
        <div class="dash-banner">
            <div>
                <div class="dash-banner-title">DATA HISTORIS — PO RETANNING (KOLOM ET – FE)</div>
                <div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • TLS & Remarks Masing-Masing Bagian (Baris 10 – Akhir, Khusus Nomor PO Terisi)</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        df_hist, col_meta, po_col_letter = load_po_retanning_history()
    except Exception as e:
        st.error(f"Gagal membaca sheet `PO RETANNING`: {e}")
        st.stop()

    if df_hist.empty:
        st.info("Belum ditemukan Nomor PO yang memiliki isi pada kolom ET sampai FE (mulai baris 10).")
        st.stop()

    all_groups = sorted({m["group"] for m in col_meta if m["group"]})

    fc1, fc2, fc3, fc4 = st.columns([2.2, 1.5, 1.4, 1.3])
    with fc1:
        search_po = st.text_input("Cari Nomor PO / Kata Kunci Remarks", placeholder="Ketik Nomor PO atau catatan...")
    with fc2:
        sel_bagian = st.selectbox("Filter Bagian (ET – FE)", ["Semua Bagian"] + all_groups, index=0)
    with fc3:
        sel_tls = st.selectbox(
            "Filter Status TLS",
            ["Semua Status", "PROBLEM", "POTENTIAL", "Selain Problem/Potential"],
            index=0,
        )
    with fc4:
        st.write("")
        st.write("")
        only_filled_bagian = st.checkbox("Hanya PO terisi di Bagian ini", value=True)

    visible_meta = (
        col_meta
        if sel_bagian == "Semua Bagian"
        else [m for m in col_meta if m["group"] == sel_bagian]
    )

    filtered_df = df_hist.copy()

    if search_po.strip():
        q = search_po.strip().lower()
        mask_po = filtered_df["Nomor PO"].str.lower().str.contains(q, na=False)
        mask_rem = pd.Series(False, index=filtered_df.index)
        for m in visible_meta:
            mask_rem = mask_rem | filtered_df[m["key"]].astype(str).str.lower().str.contains(q, na=False)
        filtered_df = filtered_df[mask_po | mask_rem]

    if sel_tls == "PROBLEM":
        filtered_df = filtered_df[filtered_df["_has_problem"]]
    elif sel_tls == "POTENTIAL":
        filtered_df = filtered_df[filtered_df["_has_potential"]]
    elif sel_tls == "Selain Problem/Potential":
        filtered_df = filtered_df[(~filtered_df["_has_problem"]) & (~filtered_df["_has_potential"])]

    if sel_bagian != "Semua Bagian" and only_filled_bagian and not filtered_df.empty:
        mask_bag = pd.Series(False, index=filtered_df.index)
        for m in visible_meta:
            mask_bag = mask_bag | filtered_df[m["key"]].apply(is_valid_cell)
        filtered_df = filtered_df[mask_bag]

    total_po_hist = len(filtered_df)
    total_problem = int(filtered_df["_has_problem"].sum()) if not filtered_df.empty else 0
    total_potential = int(filtered_df["_has_potential"].sum()) if not filtered_df.empty else 0
    total_entries = int(filtered_df["_filled_count"].sum()) if not filtered_df.empty else 0

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(
            f"""<div class="sc-stage-box">
                <div class="sc-stage-title">Total Nomor PO Historis</div>
                <div class="sc-stage-sqft" style="font-size:19px;">{format_int(total_po_hist)} PO</div>
                <div class="sc-stage-sub">Kolom PO ({po_col_letter}) • Baris ≥ 10</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""<div class="sc-stage-box" style="border-top-color:#C94E4E;">
                <div class="sc-stage-title">PO Status PROBLEM</div>
                <div class="sc-stage-sqft" style="font-size:19px;color:#C94E4E;">{format_int(total_problem)} PO</div>
                <div class="sc-stage-sub">Tercatat pada kolom TLS</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""<div class="sc-stage-box" style="border-top-color:#F39C12;">
                <div class="sc-stage-title">PO Status POTENTIAL</div>
                <div class="sc-stage-sqft" style="font-size:19px;color:#D68910;">{format_int(total_potential)} PO</div>
                <div class="sc-stage-sub">Tercatat pada kolom TLS</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with s4:
        st.markdown(
            f"""<div class="sc-stage-box" style="border-top-color:#B7DABB;">
                <div class="sc-stage-title">Total Catatan Terisi</div>
                <div class="sc-stage-sqft" style="font-size:19px;">{format_int(total_entries)}</div>
                <div class="sc-stage-sub">Akumulasi sel terisi ET – FE</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<hr>", unsafe_allow_html=True)

    if filtered_df.empty:
        st.warning("Tidak ada Nomor PO historis yang sesuai dengan kriteria filter.")
    else:
        group_spans = []
        for m in visible_meta:
            if group_spans and group_spans[-1][0] == m["group"]:
                group_spans[-1][1] += 1
            else:
                group_spans.append([m["group"], 1])

        html = '<div class="hist-wrapper"><table class="hist-table"><thead>'
        html += "<tr>"
        html += '<th class="sticky-po" rowspan="2">NOMOR PO</th>'
        for grp_name, span in group_spans:
            html += f'<th colspan="{span}">{grp_name}</th>'
        html += "</tr>"

        html += "<tr>"
        for m in visible_meta:
            html += f'<th title="Kolom {m["col_letter"]}">{m["sub"]}</th>'
        html += "</tr></thead><tbody>"

        for _, row in filtered_df.iterrows():
            po_val = str(row["Nomor PO"]).strip()
            row_sheet = row["Row_Sheet"]
            html += "<tr>"
            html += f'<td class="sticky-po" title="Baris Sheet: {row_sheet} | Terisi: {row["_filled_summary"]}">{po_val}</td>'

            for m in visible_meta:
                cell_val = str(row.get(m["key"], "")).strip()
                if not is_valid_cell(cell_val):
                    html += '<td class="cell-empty">-</td>'
                else:
                    val_up = cell_val.upper()
                    if "CRITICAL" in val_up:
                        html += f'<td class="hist-tls-critical">{cell_val}</td>'
                    elif "MAJOR" in val_up:
                        html += f'<td class="hist-tls-major">{cell_val}</td>'
                    elif "MINOR" in val_up:
                        html += f'<td class="hist-tls-minor">{cell_val}</td>'
                    elif "PROBLEM" in val_up:
                        html += f'<td class="hist-tls-problem">{cell_val}</td>'
                    elif "POTENTIAL" in val_up:
                        html += f'<td class="hist-tls-potential">{cell_val}</td>'
                    elif m["is_tls"]:
                        html += f'<td class="hist-tls-ok">{cell_val}</td>'
                    else:
                        html += f'<td class="cell-remark">{cell_val}</td>'
            html += "</tr>"

        html += "</tbody></table></div>"
        st.markdown(html, unsafe_allow_html=True)


# ==============================================================================
# FLOATING MENU MASKOT: 1) CHAT DOMBING  |  2) CHAT USER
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
    st.session_state["cb_messages"] = [
        {"role": "assistant", "content": CHAT_STEPS[0][1]}
    ]


def init_chatbot_state():
    if "cb_step" not in st.session_state:
        reset_chatbot()
    if "room_user" not in st.session_state:
        st.session_state["room_user"] = None  # {"nama": ..., "bagian": ...}


def get_gsheet_workbook():
    sa_info = st.secrets.get("gsheet_service_account", None)
    log_sheet_id = st.secrets.get("gsheet_log", {}).get("sheet_id", "")
    if not sa_info or not log_sheet_id:
        return None, "Kredensial Google Sheets belum diset di `secrets.toml`."
    import gspread

    gc = gspread.service_account_from_dict(dict(sa_info))
    return gc.open_by_key(log_sheet_id), ""


def send_complaint_email(data: dict) -> tuple[bool, str]:
    try:
        email_cfg = st.secrets.get("email", None)
        if not email_cfg:
            return False, "Konfigurasi `[email]` belum ada di `secrets.toml`."

        sender = email_cfg["sender"]
        password = email_cfg["app_password"]
        raw_receivers = data.get("email_tujuan", "").strip()
        smtp_host = email_cfg.get("smtp_host", "smtp.gmail.com")
        smtp_port = int(email_cfg.get("smtp_port", 465))

        recipients = list(dict.fromkeys([e.strip() for e in raw_receivers.split(",") if e.strip()]))
        if not recipients or any(not is_valid_email(e) for e in recipients):
            return False, f"Alamat email tujuan tidak valid: `{raw_receivers}`"

        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        subject = f"[ASI Tannery] Laporan Keluhan - {data.get('po_partai', '-')} ({data.get('bagian', '-')})"
        body = (
            f"Laporan Keluhan Baru dari Dashboard ASI Tannery\n"
            f"===============================================\n"
            f"Waktu      : {now_str}\n"
            f"Pelapor    : {data.get('nama', '-')}\n"
            f"Bagian     : {data.get('bagian', '-')}\n"
            f"PO/Partai  : {data.get('po_partai', '-')}\n"
            f"Untuk Siapa: {data.get('dari_siapa', '-')}\n"
            f"Tujuan     : {data.get('tujuan_label', raw_receivers)}\n"
            f"Keluhan    :\n{data.get('keluhan', '-')}\n"
        )

        msg = MIMEMultipart()
        msg["From"] = sender
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
            server.login(sender, password)
            server.send_message(msg)

        return True, f"Email terkirim ke {len(recipients)} tujuan (`{', '.join(recipients)}`)"
    except Exception as e:
        return False, f"Gagal kirim email: {e}"


def archive_to_gsheet(data: dict) -> tuple[bool, str]:
    try:
        sh, err = get_gsheet_workbook()
        if sh is None:
            return False, err

        import gspread

        log_tab = st.secrets.get("gsheet_log", {}).get("tab_name", "Log Keluhan")
        try:
            ws = sh.worksheet(log_tab)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(title=log_tab, rows=1000, cols=8)
            ws.append_row([
                "Timestamp", "Nama Pelapor", "Bagian",
                "Nomor PO/Partai", "Keluhan", "Email Tujuan", "Status", "Untuk Siapa"
            ])

        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws.append_row([
            now_str,
            data.get("nama", "-"),
            data.get("bagian", "-"),
            data.get("po_partai", "-"),
            data.get("keluhan", "-"),
            data.get("email_tujuan", "-"),
            "OPEN",
            data.get("dari_siapa", "-"),
        ])
        return True, f"Tersimpan di sheet `{log_tab}`"
    except Exception as e:
        return False, f"Gagal arsip ke Sheet: {e}"


# --- HELPER CHAT USER (GOOGLE SHEETS) ---
@st.cache_data(ttl=8, show_spinner=False)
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

        rows = ws.get_all_records()
        # Ambil maksimal 80 pesan terakhir agar ringan
        return rows[-80:], ""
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

        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws.append_row([now_str, nama, bagian, pesan])
        load_two_way_messages.clear()
        return True, ""
    except Exception as e:
        return False, f"Gagal mengirim pesan: {e}"


# --- DIALOG 1: CHAT DENGAN DOMBING ---
@st.dialog("Dombing • Lapor Kendala")
def open_dombing_dialog():
    init_chatbot_state()

    header_img_html = (
        f'<img class="cb-header-img" src="{MASCOT_IMG_URL}" alt="Dombing">'
        if MASCOT_IMG_URL
        else ""
    )
    st.markdown(
        f"""
        <div class="cb-header">
            {header_img_html}
            <div>
                Dombing
                <small>Teman Jauh ELON • Lapor Kendala</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chat_box = st.container(height=320, border=False)
    with chat_box:
        for msg in st.session_state["cb_messages"]:
            avatar = MASCOT_IMG_PATH if msg["role"] == "assistant" else None
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

    step = st.session_state["cb_step"]

    if step < len(CHAT_STEPS):
        field_key, _ = CHAT_STEPS[step]

        if field_key == "email_tujuan":
            selected_teams = st.multiselect(
                "Pilih Tim Tujuan",
                options=list(DEPT_EMAIL_MAP.keys()) + [MANUAL_OPTION],
                placeholder="Pilih 1 atau beberapa tim...",
                key="cb_multiselect_teams",
            )
            manual_raw = ""
            if MANUAL_OPTION in selected_teams:
                manual_raw = st.text_input(
                    "Email Manual (pisahkan koma jika > 1)",
                    placeholder="contoh: a@gmail.com, b@gmail.com",
                    key="cb_manual_email_input",
                )

            if st.button("Kirim ➜", key="cb_btn_submit_email", use_container_width=True):
                target_emails, target_labels, invalid_emails = [], [], []
                for team in selected_teams:
                    if team != MANUAL_OPTION:
                        em = DEPT_EMAIL_MAP[team]
                        if em not in target_emails:
                            target_emails.append(em)
                        target_labels.append(f"{team} ({em})")

                if MANUAL_OPTION in selected_teams:
                    parsed_manual = [e.strip() for e in manual_raw.split(",") if e.strip()]
                    if not parsed_manual:
                        st.warning("Silakan ketik minimal 1 alamat email manual.")
                        return
                    for em in parsed_manual:
                        if is_valid_email(em):
                            if em not in target_emails:
                                target_emails.append(em)
                            target_labels.append(em)
                        else:
                            invalid_emails.append(em)

                if invalid_emails:
                    st.session_state["cb_messages"].append({
                        "role": "assistant",
                        "content": f"⚠️ Format email berikut belum sesuai: `{', '.join(invalid_emails)}`.",
                    })
                    st.rerun(scope="fragment")

                if not target_emails:
                    st.warning("Pilih minimal 1 tim tujuan atau isi email manual.")
                    return

                emails_str = ", ".join(target_emails)
                labels_str = ", ".join(target_labels)
                st.session_state["cb_data"]["email_tujuan"] = emails_str
                st.session_state["cb_data"]["tujuan_label"] = labels_str
                st.session_state["cb_messages"].append({"role": "user", "content": labels_str})
                st.session_state["cb_step"] = step + 1

                d = st.session_state["cb_data"]
                summary_md = (
                    "Terima kasih! Mohon **periksa kembali** laporan Anda sebelum dikirim:\n\n"
                    f"- **Nama:** {d.get('nama', '-')}\n"
                    f"- **Bagian:** {d.get('bagian', '-')}\n"
                    f"- **PO / Partai:** {d.get('po_partai', '-')}\n"
                    f"- **Keluhan:** {d.get('keluhan', '-')}\n"
                    f"- **Untuk Siapa:** {d.get('dari_siapa', '-')}\n"
                    f"- **Tujuan:** {d.get('tujuan_label', '-')}"
                )
                st.session_state["cb_messages"].append({"role": "assistant", "content": summary_md})
                st.rerun(scope="fragment")
        else:
            placeholders = {
                "nama": "Ketik nama Anda...",
                "bagian": "Contoh: Retanning",
                "po_partai": "Contoh: PO-123 / P-45 atau -",
                "keluhan": "Jelaskan kendala yang terjadi...",
                "dari_siapa": "Contoh: SPV / Tim Finishing...",
            }
            with st.form(key=f"cb_form_step_{step}", clear_on_submit=True):
                user_text = st.text_input(
                    "Pesan",
                    placeholder=placeholders.get(field_key, "Ketik di sini..."),
                    label_visibility="collapsed",
                )
                submitted = st.form_submit_button("Kirim ➜", use_container_width=True)

            if submitted and user_text.strip():
                clean_val = user_text.strip()
                st.session_state["cb_data"][field_key] = clean_val
                st.session_state["cb_messages"].append({"role": "user", "content": clean_val})

                next_step = step + 1
                st.session_state["cb_step"] = next_step
                if next_step < len(CHAT_STEPS):
                    st.session_state["cb_messages"].append(
                        {"role": "assistant", "content": CHAT_STEPS[next_step][1]}
                    )
                st.rerun(scope="fragment")

    elif step == len(CHAT_STEPS):
        c_ok, c_reset = st.columns(2)
        with c_ok:
            if st.button("✅ Kirim Laporan", key="cb_btn_send", use_container_width=True):
                d = st.session_state["cb_data"]
                email_ok, email_msg = send_complaint_email(d)
                sheet_ok, sheet_msg = archive_to_gsheet(d)

                status_lines = [
                    "✅ **Laporan selesai diproses!**",
                    f"- Email: {'✔️' if email_ok else 'ℹ️'} {email_msg}",
                    f"- Arsip Sheet: {'✔️' if sheet_ok else 'ℹ️'} {sheet_msg}",
                ]
                st.session_state["cb_messages"].append(
                    {"role": "assistant", "content": "\n".join(status_lines)}
                )
                st.session_state["cb_step"] = len(CHAT_STEPS) + 1
                st.rerun(scope="fragment")
        with c_reset:
            if st.button("🔄 Ulangi", key="cb_btn_retry", use_container_width=True):
                reset_chatbot()
                st.rerun(scope="fragment")
    else:
        if st.button("➕ Buat Laporan Baru", key="cb_btn_new", use_container_width=True):
            reset_chatbot()
            st.rerun(scope="fragment")


# --- DIALOG 2: CHAT USER (WAJIB IDENTITAS) ---
@st.dialog("Chat User • Tim Tannery")
def open_two_way_chat_dialog():
    init_chatbot_state()
    st.markdown(
        """
        <div class="cb-header">
            <div style="font-size:24px;line-height:1;">💬</div>
            <div>
                Chat User
                <small>Terhubung ke tab Google Sheets: Chat 2 Arah</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = st.session_state.get("room_user")

    # WAJIB ISI IDENTITAS SEBELUM BISA MENGETIK DI KOLOM CHAT
    if not user:
        st.info("Isi identitas dulu sebelum mulai mengetik di kolom chat.")
        with st.form("tw_identity_form"):
            in_nama = st.text_input("Nama", placeholder="Contoh: Rifky")
            in_bagian = st.text_input("Bagian / Departemen", placeholder="Contoh: Retanning Warna / PPC")
            enter_btn = st.form_submit_button("Masuk ke Chat ➜", use_container_width=True)

        if enter_btn:
            if not in_nama.strip() or not in_bagian.strip():
                st.warning("Nama dan Bagian wajib diisi.")
            else:
                st.session_state["room_user"] = {
                    "nama": in_nama.strip(),
                    "bagian": in_bagian.strip(),
                }
                st.rerun(scope="fragment")
        return

    # Bar info identitas aktif + tombol refresh & ganti identitas
    c_id, c_ref, c_chg = st.columns([2.6, 0.9, 1.3], vertical_alignment="center")
    with c_id:
        st.caption(f"Masuk sebagai: **{user['nama']}** ({user['bagian']})")
    with c_ref:
        if st.button("↻ Refresh", key="tw_refresh_feed", use_container_width=True):
            load_two_way_messages.clear()
            st.rerun(scope="fragment")
    with c_chg:
        if st.button("Ganti Identitas", key="tw_change_user", use_container_width=True):
            st.session_state["room_user"] = None
            st.rerun(scope="fragment")

    # Daftar pesan
    messages, err = load_two_way_messages()
    if err:
        st.warning(err)
    else:
        feed = st.container(height=300, border=True)
        with feed:
            if not messages:
                st.caption("Belum ada pesan. Mulai obrolan pertama untuk tim Tannery!")
            for row in messages:
                sender_name = str(row.get("Nama", "-")).strip()
                sender_dept = str(row.get("Bagian", "-")).strip()
                ts = str(row.get("Timestamp", "")).strip()
                body = str(row.get("Pesan", "")).strip()

                is_me = (
                    sender_name.lower() == user["nama"].lower()
                    and sender_dept.lower() == user["bagian"].lower()
                )
                role = "user" if is_me else "assistant"
                with st.chat_message(role):
                    st.markdown(f"**{sender_name}** · *{sender_dept}*  \n{body}")
                    if ts:
                        st.caption(ts)

    # Form kirim pesan
    with st.form("tw_send_msg_form", clear_on_submit=True):
        c_msg, c_btn = st.columns([4, 1.2], vertical_alignment="center")
        with c_msg:
            pesan = st.text_input(
                "Pesan",
                placeholder=f"Ketik pesan sebagai {user['nama']}...",
                label_visibility="collapsed",
            )
        with c_btn:
            sent = st.form_submit_button("Kirim", use_container_width=True)

    if sent and pesan.strip():
        ok, err_msg = append_two_way_message(user["nama"], user["bagian"], pesan.strip())
        if not ok:
            st.error(err_msg)
        else:
            st.rerun(scope="fragment")


# --- TOMBOL MASKOT POJOK KANAN BAWAH -> MUNCUL 2 PILIHAN LOGO ---
def render_floating_chatbot():
    init_chatbot_state()

    with st.popover(" ", use_container_width=False):
        st.markdown(
            """
            <div class="cb-header" style="margin-bottom:10px;">
                <div style="font-size:20px;">🐑</div>
                <div>
                    Pilih Menu Chat
                    <small>Dombing Bot atau Chat User</small>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_dombing, col_user = st.columns(2)
        with col_dombing:
            if st.button("🤖\nChat\nDombing", key="menu_open_dombing", use_container_width=True):
                st.session_state["open_dialog_now"] = "dombing"
                st.rerun()
        with col_user:
            if st.button("💬\nChat User", key="menu_open_two_way", use_container_width=True):
                st.session_state["open_dialog_now"] = "two_way"
                st.rerun()


# ==============================================================================
# ROUTING HALAMAN
# ==============================================================================
if selected_page == "Overview WIP":
    render_page_overview_wip()
elif selected_page == "1 Page View":
    render_page_1_page_view()
else:
    render_page_historis_po()

# Tampilkan pop-up menu maskot mengambang di semua halaman
render_floating_chatbot()

# Buka dialog secara bersih di luar popover (one-shot trigger)
_target_dialog = st.session_state.pop("open_dialog_now", None)
if _target_dialog == "dombing":
    open_dombing_dialog()
elif _target_dialog == "two_way":
    open_two_way_chat_dialog()
