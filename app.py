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
EXPORT_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID_1_PAGE_VIEW}"
GVIZ_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={ENCODED_SHEET}"

# --- PALET WARNA CUSTOM ---
# #4A1414 : Deep Maroon (Primary Dark / Header / Border / Text)
# #C94E4E : Coral Crimson (Secondary Accent / Alert PROBLEM)
# #F8FCAC : Soft Cream Yellow (Table Sub-Header / Highlight)
# #B7DABB : Sage Mint Green (Subtotal / Active Status)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 0.9rem;
        padding-bottom: 1.5rem;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 100%;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.6rem !important;
    }

    /* Header Banner */
    .dash-banner {
        background: linear-gradient(90deg, #4A1414 0%, #6E2121 65%, #C94E4E 100%);
        color: #F8FCAC;
        padding: 10px 16px;
        border-radius: 8px;
        border-bottom: 4px solid #B7DABB;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .dash-banner-title {
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.4px;
        margin: 0;
    }
    .dash-banner-sub {
        font-size: 11px;
        color: #FFFFFF;
        opacity: 0.9;
    }

    /* KPI Summary Cards */
    .summary-box {
        background-color: #FFFFFF;
        border: 1.5px solid #4A1414;
        border-left: 5px solid #4A1414;
        border-radius: 7px;
        padding: 7px 10px;
        margin-bottom: 6px;
        box-shadow: 0 2px 4px rgba(74, 20, 20, 0.08);
    }
    .summary-title {
        font-size: 10px;
        color: #C94E4E;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .summary-val {
        font-size: 16px;
        color: #4A1414;
        font-weight: 900;
        margin-top: 1px;
    }
    .summary-sub {
        font-size: 10px;
        color: #5C3A3A;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Card Wrapper & Tabel Ramping Tanpa Horizontal Scroll */
    .stage-wrapper {
        width: 100%;
        overflow: hidden;
        margin-bottom: 14px;
        border-radius: 7px;
        border: 1.5px solid #4A1414;
        box-shadow: 0 2px 6px rgba(74, 20, 20, 0.10);
        background-color: #FFFFFF;
    }
    table.wip-table {
        width: 100%;
        table-layout: fixed;
        border-collapse: collapse;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 9.8px;
        line-height: 1.2;
        background-color: #FFFFFF;
    }
    table.wip-table th, table.wip-table td {
        border: 1px solid #4A1414;
        padding: 2.5px 3px;
        overflow: hidden;
        text-overflow: ellipsis;
        vertical-align: middle;
        text-align: center !important;
    }
    table.wip-table tr:first-child th { border-top: none; }
    table.wip-table tr:last-child td { border-bottom: none; }
    table.wip-table tr th:first-child,
    table.wip-table tr td:first-child { border-left: none; }
    table.wip-table tr th:last-child,
    table.wip-table tr td:last-child { border-right: none; }

    .hdr-tls {
        background-color: #C94E4E;
        color: #FFFFFF;
        font-weight: 800;
        text-align: center !important;
        font-size: 9px;
        padding: 3px 1px !important;
    }
    .hdr-stage {
        background-color: #4A1414;
        color: #F8FCAC;
        font-weight: 800;
        text-align: center !important;
        font-size: 10.5px;
        letter-spacing: 0.2px;
        padding: 4px 4px !important;
    }
    .hdr-col {
        background-color: #F8FCAC;
        color: #4A1414;
        font-weight: 800;
        text-align: center !important;
        font-size: 9.2px;
        padding: 3px 2px !important;
    }
    .sub-row {
        background-color: #B7DABB;
        font-weight: 800;
        color: #4A1414;
        text-align: center !important;
        font-size: 9.8px;
    }
    table.wip-table tbody tr:nth-child(even) {
        background-color: #FDFDF6;
    }
    table.wip-table tbody tr:hover {
        background-color: #F8FCAC;
    }

    /* Indikator Status TLS (Kolom L) */
    .tls-problem {
        background-color: #C94E4E !important;
        color: #C94E4E !important;
        user-select: none;
        padding: 2px 1px !important;
    }
    .tls-potential {
        background-color: #F39C12 !important;
        color: #F39C12 !important;
        user-select: none;
        padding: 2px 1px !important;
    }
    .tls-ok {
        background-color: #B7DABB !important;
        color: #B7DABB !important;
        user-select: none;
        padding: 2px 1px !important;
    }
    .tls-blank {
        background-color: #FFFFFF !important;
        color: #FFFFFF !important;
        padding: 2px 1px !important;
    }

    .cell-num {
        text-align: center !important;
        font-variant-numeric: tabular-nums;
        font-weight: 600;
        color: #4A1414;
        white-space: nowrap;
    }
    .cell-center {
        text-align: center !important;
        color: #2B1111;
        white-space: nowrap;
    }
    .cell-artikel {
        text-align: center !important;
        color: #2B1111;
        white-space: normal;
        word-break: break-word;
        font-size: 9.2px;
        line-height: 1.15;
    }
    hr {
        border: none;
        border-top: 2px solid #B7DABB;
        margin: 0.4rem 0 0.8rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def parse_sqft(val) -> float:
    """Konversi format angka Indonesia (12.004,00) atau US (12,004.00) ke float."""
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
    """Format angka kembali ke gaya 1 Page View: 12.004,00."""
    formatted = f"{val:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def get_unique_opts(df: pd.DataFrame, col_name: str) -> list:
    """Ambil daftar opsi unik bersih dari NaN/angka agar aman saat di-sort."""
    if df.empty or col_name not in df.columns:
        return ["Semua"]
    clean_series = df[col_name].fillna("").astype(str).str.strip()
    unique_vals = sorted([v for v in clean_series.unique() if v and v.lower() != "nan"])
    return ["Semua"] + unique_vals


def fetch_raw_sheet() -> pd.DataFrame:
    """Ambil data mentah sheet '1 Page View' via GID maupun nama sheet."""
    for url in (EXPORT_CSV_URL, GVIZ_CSV_URL):
        try:
            df = pd.read_csv(url, header=None, dtype=str).fillna("")
            normalized = df.apply(lambda col: col.astype(str).str.strip().str.lower())
            if (normalized == "partai").any().any():
                return df
        except Exception:
            continue
    return pd.read_csv(EXPORT_CSV_URL, header=None, dtype=str).fillna("")


@st.cache_data(ttl=60)
def load_and_parse_blocks():
    raw = fetch_raw_sheet()
    n_rows, n_cols = raw.shape

    # Langkah 1: Temukan semua titik header tabel (Partai + Artikel) lebih dulu
    header_anchors = []
    stage_title_cells = set()
    for r in range(n_rows):
        for c in range(n_cols):
            cell = str(raw.iat[r, c]).strip()
            if cell.lower() == "partai":
                if c + 1 < n_cols and str(raw.iat[r, c + 1]).strip().lower() == "artikel":
                    header_anchors.append((r, c))
                    if r > 0:
                        # Tandai baris judul tahap (r - 1) agar tidak pernah terbaca sebagai data blok atasnya
                        stage_title_cells.add((r - 1, c))

    # Langkah 2: Ekstrak masing-masing blok proses dengan batas berhenti yang akurat
    blocks = []
    for r, c in header_anchors:
        stage_code = str(raw.iat[r - 1, c]).strip() if r > 0 else f"Blok {len(blocks)+1}"
        stage_name = ""
        for offset in range(1, 8):
            if r > 0 and c + offset < n_cols:
                val = str(raw.iat[r - 1, c + offset]).strip()
                if val:
                    stage_name = val
                    break

        headers = []
        col_indices = []
        for offset in range(0, 10):
            if c + offset < n_cols:
                h_val = str(raw.iat[r, c + offset]).strip()
                if h_val:
                    headers.append(h_val)
                    col_indices.append(c + offset)
                elif len(headers) >= 5:
                    break

        has_tls = c >= 2 and (
            "tls" in str(raw.iat[r, c - 2]).lower()
            or "tls" in str(raw.iat[r, c - 1]).lower()
            or (r + 1 < n_rows and "light" in str(raw.iat[r + 1, c - 2]).lower())
        )

        data_start = r + 2
        records = []
        for dr in range(data_start, n_rows):
            # Berhenti jika menyentuh baris judul atau header blok berikutnya di kolom yang sama
            if (dr, c) in stage_title_cells or (dr, c) in header_anchors:
                break

            partai_val = str(raw.iat[dr, c]).strip()
            artikel_val = str(raw.iat[dr, c + 1]).strip() if c + 1 < n_cols else ""

            # Cadangan pengecekan jika baris berikutnya adalah header/kode blok (T-*, TC-*, R-*, F-*, dll.)
            if partai_val.lower() == "partai" or re.match(r"^[A-Z]{1,4}-\d+$", partai_val, re.I):
                break

            if not partai_val and not artikel_val:
                continue
            if partai_val.startswith("#") or artikel_val.startswith("#"):
                continue

            row_dict = {
                "Light": str(raw.iat[dr, c - 2]).strip() if has_tls else "",
            }
            for h_name, c_idx in zip(headers, col_indices):
                row_dict[h_name] = str(raw.iat[dr, c_idx]).strip()

            row_dict["_sqft_num"] = parse_sqft(row_dict.get("Sqft", 0))
            records.append(row_dict)

        df_block = pd.DataFrame(records).fillna("")
        blocks.append(
            {
                "code": stage_code or f"T-{len(blocks)+1}",
                "name": stage_name or "Proses",
                "has_tls": has_tls,
                "headers": headers,
                "df": df_block,
                "row_pos": r,
                "col_pos": c,
            }
        )

    blocks.sort(key=lambda b: (b["row_pos"] // 10, b["col_pos"]))
    return blocks


# --- LOAD DATA ---
try:
    blocks = load_and_parse_blocks()
except Exception as e:
    st.error(f"Gagal membaca Google Sheets (pastikan akses link 'Anyone with the link can view'): {e}")
    st.stop()

if not blocks:
    st.warning("Struktur tabel (Partai / Artikel) belum terbaca dari sheet `1 Page View`.")
    st.stop()

all_dfs = [b["df"] for b in blocks if not b["df"].empty]
combined_df = pd.concat(all_dfs, ignore_index=True).fillna("") if all_dfs else pd.DataFrame()

# --- HEADER BANNER ---
st.markdown(
    """
    <div class="dash-banner">
        <div>
            <div class="dash-banner-title">📊 1 PAGE VIEW — WIP & STOCK MONITORING</div>
            <div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • Compact Auto-Fit View</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- FILTER BAR ---
f1, f2, f3, f4, f5, f6, f7 = st.columns([2.2, 1.1, 1.0, 1.0, 1.3, 0.9, 0.9])

artikel_opts = get_unique_opts(combined_df, "Artikel")
origin_opts = get_unique_opts(combined_df, "Origin")
jenis_opts = get_unique_opts(combined_df, "Jenis")
grade_opts = get_unique_opts(combined_df, "Grade")
spo_opts = get_unique_opts(combined_df, "SPO")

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
with f7:
    st.write("")
    st.write("")
    if st.button("🔄 Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    if sel_artikel != "Semua" and "Artikel" in out.columns:
        out = out[out["Artikel"].astype(str).str.strip() == sel_artikel]
    if sel_origin != "Semua" and "Origin" in out.columns:
        out = out[out["Origin"].astype(str).str.strip() == sel_origin]
    if sel_jenis != "Semua" and "Jenis" in out.columns:
        out = out[out["Jenis"].astype(str).str.strip() == sel_jenis]
    if sel_grade != "Semua" and "Grade" in out.columns:
        out = out[out["Grade"].astype(str).str.strip() == sel_grade]
    if sel_spo != "Semua" and "SPO" in out.columns:
        out = out[out["SPO"].astype(str).str.strip() == sel_spo]
    return out


filtered_blocks = []
total_partai_all = 0
total_sqft_all = 0.0

for b in blocks:
    fdf = apply_filters(b["df"])
    partai_cnt = len(fdf)
    sqft_sum = float(fdf["_sqft_num"].sum()) if not fdf.empty else 0.0
    total_partai_all += partai_cnt
    total_sqft_all += sqft_sum
    filtered_blocks.append({**b, "fdf": fdf, "partai_cnt": partai_cnt, "sqft_sum": sqft_sum})

# --- KPI SUMMARY CARDS ---
sum_cols = st.columns([1.2, 1.4] + [1.0] * min(len(filtered_blocks), 6))
with sum_cols[0]:
    st.markdown(
        f"""<div class="summary-box" style="border-left-color:#4A1414;">
            <div class="summary-title">Total Partai</div>
            <div class="summary-val">{total_partai_all:,} Lot</div>
            <div class="summary-sub">Semua Proses</div>
        </div>""",
        unsafe_allow_html=True,
    )
with sum_cols[1]:
    st.markdown(
        f"""<div class="summary-box" style="border-left-color:#C94E4E;">
            <div class="summary-title">Total Sqft</div>
            <div class="summary-val">{format_sqft(total_sqft_all)}</div>
            <div class="summary-sub">Akumulasi Terfilter</div>
        </div>""",
        unsafe_allow_html=True,
    )

for idx, fb in enumerate(filtered_blocks[:6]):
    with sum_cols[idx + 2]:
        st.markdown(
            f"""<div class="summary-box" style="border-left-color:#B7DABB;">
                <div class="summary-title">{fb['code']} ({fb['partai_cnt']} Lot)</div>
                <div class="summary-val" style="font-size:14px;">{format_sqft(fb['sqft_sum'])}</div>
                <div class="summary-sub">{fb['name'][:20]}</div>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("<hr>", unsafe_allow_html=True)

# Mapping label header singkat & proporsi lebar kolom (%) tanpa kolom WK
COMPACT_LABELS = {
    "partai": "Partai",
    "artikel": "Artikel",
    "origin": "Orig",
    "jenis": "Jns",
    "grade": "Grd",
    "sqft": "Sqft",
    "spo": "SPO",
}

COL_WEIGHTS = {
    "partai": 14.5,
    "artikel": 26.5,
    "origin": 9.5,
    "jenis": 9.5,
    "grade": 7.5,
    "sqft": 13.5,
    "spo": 15.0,
}


def get_col_widths(headers: list, has_tls: bool) -> list:
    """Hitung persentase lebar tiap kolom sehingga total tepat 100%."""
    raw_weights = []
    if has_tls:
        raw_weights.append(4.2)
    for h in headers:
        raw_weights.append(COL_WEIGHTS.get(h.lower(), 11.0))
    total_w = sum(raw_weights)
    return [round((w / total_w) * 100, 2) for w in raw_weights]


def get_tls_cell_html(light_val: str, partai_val: str) -> str:
    """Aturan warna TLS (kolom L):
    - 'PROBLEM'   -> cell merah (#C94E4E) & tulisan merah (#C94E4E) agar tersamarkan
    - 'POTENTIAL' -> cell orange (#F39C12) & tulisan orange (#F39C12) agar tersamarkan
    - Kosong tapi nomor Partai ada -> cell hijau (#B7DABB)
    """
    status_up = light_val.strip().upper()
    if "PROBLEM" in status_up:
        return f'<td class="tls-problem" title="{light_val}">{light_val}</td>'
    if "POTENTIAL" in status_up:
        return f'<td class="tls-potential" title="{light_val}">{light_val}</td>'
    if not status_up and partai_val.strip():
        return '<td class="tls-ok" title="Normal / Ready"></td>'
    return f'<td class="tls-blank">{light_val}</td>'


def render_stage_table(block: dict) -> str:
    """Render 1 blok tabel HTML ramping tanpa WK & seluruh tulisan rata tengah."""
    fdf = block["fdf"]
    headers = block["headers"]
    has_tls = block["has_tls"]
    n_data_cols = len(headers)
    widths = get_col_widths(headers, has_tls)

    html = '<div class="stage-wrapper"><table class="wip-table">'
    html += "<colgroup>"
    for w in widths:
        html += f'<col style="width:{w}%;">'
    html += "</colgroup><thead>"

    # Baris 1: TLS (1 kolom) + Kode & Nama Tahap
    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-tls">TLS</th>'
    html += f'<th class="hdr-stage">{block["code"]}</th>'
    html += f'<th class="hdr-stage" colspan="{max(n_data_cols - 1, 1)}">{block["name"]}</th>'
    html += "</tr>"

    # Baris 2: Nama Kolom Ringkas (hanya L, tanpa WK)
    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-col" title="Light">L</th>'
    for h in headers:
        short_h = COMPACT_LABELS.get(h.lower(), h)
        html += f'<th class="hdr-col" title="{h}">{short_h}</th>'
    html += "</tr>"

    # Baris 3: Subtotal Partai & Sqft
    html += '<tr class="sub-row">'
    if has_tls:
        html += "<td></td>"
    for h in headers:
        if h.lower() == "artikel":
            html += f"<td>{block['partai_cnt']}</td>"
        elif h.lower() == "sqft":
            html += f'<td class="cell-num">{format_sqft(block["sqft_sum"])}</td>'
        else:
            html += "<td></td>"
    html += "</tr></thead><tbody>"

    # Baris Data
    if fdf.empty:
        total_cols = n_data_cols + (1 if has_tls else 0)
        html += f'<tr><td colspan="{total_cols}" class="cell-center" style="color:#C94E4E;font-weight:600;padding:6px;">Kosong / Tidak ada data</td></tr>'
    else:
        for _, row in fdf.iterrows():
            html += "<tr>"
            if has_tls:
                light_val = str(row.get("Light", "")).strip()
                partai_val = str(row.get("Partai", "")).strip()
                html += get_tls_cell_html(light_val, partai_val)

            for h in headers:
                val = str(row.get(h, "")).strip()
                h_low = h.lower()
                if h_low == "sqft":
                    html += f'<td class="cell-num">{format_sqft(row["_sqft_num"])}</td>'
                elif h_low == "artikel":
                    html += f'<td class="cell-artikel" title="{val}">{val}</td>'
                else:
                    html += f'<td class="cell-center" title="{val}">{val}</td>'
            html += "</tr>"

    html += "</tbody></table></div>"
    return html


# --- TAMPILKAN BLOK SECARA BERJEJER ---
for i in range(0, len(filtered_blocks), cols_per_row):
    row_blocks = filtered_blocks[i : i + cols_per_row]
    cols = st.columns(cols_per_row)
    for col, blk in zip(cols, row_blocks):
        with col:
            st.markdown(render_stage_table(blk), unsafe_allow_html=True)
