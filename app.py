import re
import urllib.parse
import pandas as pd
import streamlit as st

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="1 Page View - WIP & Stock Monitoring",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SHEET_ID = "1SWR-BNKIWcPttwikJFJBcNmZAHJez_CuFXIMwz_W4_g"
SHEET_NAME = "1 Page View"
GID_1_PAGE_VIEW = "1131837077"

ENCODED_SHEET = urllib.parse.quote(SHEET_NAME)
GVIZ_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={ENCODED_SHEET}"
EXPORT_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID_1_PAGE_VIEW}"

# --- STYLING CUSTOM (MIRIP 1 PAGE VIEW + PALET WARNA DASHBOARD) ---
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 100%; }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #123458;
        border-left: 5px solid #123458;
        border-radius: 6px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    .kpi-title { font-size: 12px; color: #4E8D9C; font-weight: 700; text-transform: uppercase; }
    .kpi-value { font-size: 20px; color: #123458; font-weight: 800; margin-top: 2px; }
    .kpi-sub { font-size: 11px; color: #555; }

    /* Tabel Blok Proses (T-1, T-2, dst.) */
    .stage-wrapper {
        width: 100%;
        overflow-x: auto;
        margin-bottom: 18px;
    }
    table.wip-table {
        width: 100%;
        border-collapse: collapse;
        font-family: Arial, sans-serif;
        font-size: 11.5px;
        background-color: #FFFFFF;
    }
    table.wip-table th, table.wip-table td {
        border: 1px solid #333333;
        padding: 4px 6px;
        white-space: nowrap;
    }
    .hdr-tls {
        background-color: #F4F6F8;
        color: #123458;
        font-weight: 700;
        text-align: center;
    }
    .hdr-stage {
        background-color: #FFD966;
        color: #000000;
        font-weight: 800;
        text-align: center;
        font-size: 12px;
    }
    .hdr-col {
        background-color: #FFF2CC;
        color: #000000;
        font-weight: 700;
        text-align: center;
    }
    .sub-row {
        background-color: #EDF7BD;
        font-weight: 800;
        color: #123458;
        text-align: center;
    }
    .cell-green {
        background-color: #00E640;
        text-align: center;
        font-weight: 700;
        min-width: 34px;
    }
    .cell-blank {
