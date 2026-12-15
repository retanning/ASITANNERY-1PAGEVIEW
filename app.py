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

    /* Scorecard Utama (Scorecard 1 & 2) */
    .sc-main-box {
        background: linear-gradient(135deg, #4A1414 0%, #631C1C 100%);
        border: 1.5px solid #4A1414;
        border-left: 6px solid #C94E4E;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 4px;
        box-shadow: 0 3px 6px rgba(74, 20, 20, 0.14);
        text-align: center;
    }
    .sc-main-title {
        font-size: 11px;
        color: #F8FCAC;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    .sc-main-val {
        font-size: 22px;
        color: #FFFFFF;
        font-weight: 900;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }
    .sc-main-sub {
        font-size: 10.5px;
        color: #B7DABB;
        font-weight: 600;
        margin-top: 1px;
    }

    /* Scorecard Tahapan (Scorecard 3 - 10) */
    .sc-stage-box {
        background-color: #FFFFFF;
        border: 1.5px solid #4A1414;
        border-top: 4px solid #4A1414;
        border-radius: 7px;
        padding: 7px 10px;
        margin-bottom: 6px;
        box-shadow: 0 2px 4px rgba(74, 20, 20, 0.08);
        text-align: center;
    }
    .sc-stage-title {
        font-size: 10.5px;
        color: #C94E4E;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .sc-stage-sqft {
        font-size: 16px;
        color: #4A1414;
        font-weight: 900;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }
    .sc-stage-lot {
        display: inline-block;
        background-color: #B7DABB;
        color: #4A1414;
        font-size: 10.5px;
        font-weight: 800;
        padding: 1px 8px;
        border-radius: 10px;
        margin-top: 3px;
    }
    .sc-stage-sub {
        font-size: 9.5px;
        color: #5C3A3A;
        margin-top: 3px;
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
    .cell-wrap {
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
        margin: 0.45rem 0 0.75rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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


def parse_num(val) -> float:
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
    """Format angka desimal ke gaya 1 Page View: 12.004,00."""
    formatted = f"{val:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def format_int(val: float) -> str:
    """Format angka bulat dengan pemisah ribuan titik."""
    return f"{int(round(val)):,}".replace(",", ".")


def find_col_ci(df: pd.DataFrame, candidates: set) -> str | None:
    """Cari nama kolom di DataFrame tanpa membedakan huruf besar/kecil."""
    if df.empty:
        return None
    for col in df.columns:
        if str(col).strip().lower() in candidates:
            return col
    return None


def get_unique_opts_ci(df: pd.DataFrame, candidates: set) -> list:
    """Ambil daftar opsi unik bersih dari semua kolom yang cocok secara case-insensitive."""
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


def is_table_header_row(raw: pd.DataFrame, r: int, c: int) -> tuple[bool, list, list]:
    """Deteksi apakah sel (r, c) adalah kolom pertama dari header tabel."""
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
            # Hapus kolom Week Kirim / WK dari tampilan tabel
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
    """Cek apakah baris tepat di bawah header (r + 1) adalah baris subtotal bawaan sheet."""
    if sub_r >= raw.shape[0]:
        return False

    row_vals = [str(raw.iat[sub_r, idx]).strip() for idx in col_indices]
    if not any(row_vals):
        return False

    # Kolom teks seperti Artikel, Jenis, Grade, SPO kosong pada baris subtotal sheet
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
def load_and_parse_sheet():
    raw = fetch_raw_sheet()
    n_rows, n_cols = raw.shape

    # Langkah 1: Temukan seluruh jangkar header tabel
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

    # Langkah 2: Ekstrak masing-masing blok tabel & lewati baris subtotal sheet agar tidak double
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
            # Ambil nilai subtotal Sqft dari baris r + 1
            for i_h, h_name in enumerate(headers):
                if h_name.lower() in SQFT_COLS:
                    val_sq = str(raw.iat[r + 1, col_indices[i_h]]).strip()
                    if val_sq and not val_sq.startswith("#"):
                        sheet_sub_sqft = parse_num(val_sq)
                    break

            # Ambil nilai subtotal Lot: prioritaskan kolom Total Lot, lalu kolom pertama (Orig/Partai)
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


# --- LOAD DATA ---
try:
    blocks, raw_sheet = load_and_parse_sheet()
except Exception as e:
    st.error(f"Gagal membaca Google Sheets (pastikan akses link 'Anyone with the link can view'): {e}")
    st.stop()

if not blocks:
    st.warning("Struktur tabel belum terbaca dari sheet `1 Page View`.")
    st.stop()

all_dfs = [b["df"] for b in blocks if not b["df"].empty]
combined_df = pd.concat(all_dfs, ignore_index=True).fillna("") if all_dfs else pd.DataFrame()

# --- HEADER BANNER ---
st.markdown(
    """
    <div class="dash-banner">
        <div>
            <div class="dash-banner-title">📊 1 PAGE VIEW — WIP & STOCK MONITORING</div>
            <div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • Scorecard & Compact Auto-Fit Tables</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- FILTER BAR ---
f1, f2, f3, f4, f5, f6, f7 = st.columns([2.2, 1.1, 1.0, 1.0, 1.3, 0.9, 0.9])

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
with f7:
    st.write("")
    st.write("")
    if st.button("🔄 Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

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


def collect_blocks_by_range(
    blks: list,
    start_keywords: list[str],
    end_keywords: list[str],
    fallback_keywords: list[str],
) -> list[dict]:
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


# --- HITUNG 10 SCORECARD SESUAI SPESIFIKASI ---
kontainer_lot_c15 = int(round(parse_num(raw_sheet.iat[14, 2]))) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 2 else 0
kontainer_sqft_d15 = float(parse_num(raw_sheet.iat[14, 3])) if raw_sheet.shape[0] > 14 and raw_sheet.shape[1] > 3 else 0.0

kontainer_blks = collect_blocks_by_keywords(filtered_blocks, ["kontainer", "container"])
if not is_unfiltered and kontainer_blks:
    sc3_lot = sum(b["partai_cnt"] for b in kontainer_blks)
    sc3_sqft = sum(b["sqft_sum"] for b in kontainer_blks)
else:
    sc3_lot = kontainer_lot_c15
    sc3_sqft = kontainer_sqft_d15

# Scorecard 4: Pickle (Stock Pickle & Pickle Siap Turun)
sc4_blks = collect_blocks_by_keywords(filtered_blocks, ["stock pickle", "pickle siap turun"])
sc4_lot = sum(b["partai_cnt"] for b in sc4_blks)
sc4_sqft = sum(b["sqft_sum"] for b in sc4_blks)

# Scorecard 5: Tanning (Stock Depickle sampai Pilling Tanning)
sc5_blks = collect_blocks_by_range(
    filtered_blocks,
    start_keywords=["stock depickle", "depickle"],
    end_keywords=["pilling tanning"],
    fallback_keywords=["depickle", "tanning proses", "pilling tanning", "t-1", "t-2", "t-3", "t-4", "t-5"],
)
sc5_lot = sum(b["partai_cnt"] for b in sc5_blks)
sc5_sqft = sum(b["sqft_sum"] for b in sc5_blks)

# Scorecard 6: TC (WIP TC dan Siap Turun PO Retanning)
sc6_blks = collect_blocks_by_keywords(filtered_blocks, ["wip tc", "siap turun po retanning"])
sc6_lot = sum(b["partai_cnt"] for b in sc6_blks)
sc6_sqft = sum(b["sqft_sum"] for b in sc6_blks)

# Scorecard 7: Retanning (Stock Retanning sampai Hanging)
sc7_blks = collect_blocks_by_range(
    filtered_blocks,
    start_keywords=["stock retanning"],
    end_keywords=["hanging"],
    fallback_keywords=["stock retanning", "milling retanning", "retanning", "sammying", "setting", "vacuum", "hanging"],
)
sc7_lot = sum(b["partai_cnt"] for b in sc7_blks)
sc7_sqft = sum(b["sqft_sum"] for b in sc7_blks)

# Scorecard 8: Dry Mechanic (Milling sampai Toggle)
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

# Scorecard 9: Finishing (General Check dan Measuring)
sc9_blks = collect_blocks_by_keywords(filtered_blocks, ["general check", "measuring"])
sc9_lot = sum(b["partai_cnt"] for b in sc9_blks)
sc9_sqft = sum(b["sqft_sum"] for b in sc9_blks)

# Scorecard 10: Gudang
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

# --- TAMPILKAN SCORECARD 1 & 2 ---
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

# --- TAMPILKAN SCORECARD 3 S/D 10 (4 KOLOM x 2 BARIS) ---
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

# Mapping label header singkat & proporsi lebar kolom (%) tanpa kolom WK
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


def get_col_widths(headers: list, has_tls: bool) -> list:
    """Hitung persentase lebar tiap kolom sehingga total tepat 100%."""
    raw_weights = []
    if has_tls:
        raw_weights.append(4.2)
    for h in headers:
        raw_weights.append(COL_WEIGHTS.get(h.lower(), 11.5))
    total_w = sum(raw_weights)
    return [round((w / total_w) * 100, 2) for w in raw_weights]


def get_tls_cell_html(light_val: str, first_col_val: str) -> str:
    """Aturan warna TLS (kolom L):
    - 'PROBLEM'   -> cell merah (#C94E4E) & tulisan merah (#C94E4E) agar tersamarkan
    - 'POTENTIAL' -> cell orange (#F39C12) & tulisan orange (#F39C12) agar tersamarkan
    - Kosong tapi nomor Partai/item ada -> cell hijau (#B7DABB)
    """
    status_up = light_val.strip().upper()
    if "PROBLEM" in status_up:
        return f'<td class="tls-problem" title="{light_val}">{light_val}</td>'
    if "POTENTIAL" in status_up:
        return f'<td class="tls-potential" title="{light_val}">{light_val}</td>'
    if not status_up and first_col_val.strip():
        return '<td class="tls-ok" title="Normal / Ready"></td>'
    return f'<td class="tls-blank">{light_val}</td>'


def render_stage_table(block: dict) -> str:
    """Render 1 blok tabel HTML ramping dengan hanya 1 baris total (subtotal) & rata tengah."""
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

    # Baris 1: TLS (jika ada) + Kode & Nama Blok
    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-tls">TLS</th>'
    if block["name"]:
        html += f'<th class="hdr-stage">{block["code"]}</th>'
        html += f'<th class="hdr-stage" colspan="{max(n_data_cols - 1, 1)}">{block["name"]}</th>'
    else:
        html += f'<th class="hdr-stage" colspan="{n_data_cols}">{block["code"]}</th>'
    html += "</tr>"

    # Baris 2: Nama Kolom Ringkas
    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-col" title="Light">L</th>'
    for h in headers:
        short_h = COMPACT_LABELS.get(h.lower(), h)
        html += f'<th class="hdr-col" title="{h}">{short_h}</th>'
    html += "</tr>"

    # Baris 3: Satu-satunya Baris Total (Count/Lot & Sqft)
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

    # Baris Data (tanpa baris subtotal duplikat)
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


# --- TAMPILKAN BLOK SECARA BERJEJER ---
for i in range(0, len(filtered_blocks), cols_per_row):
    row_blocks = filtered_blocks[i : i + cols_per_row]
    cols = st.columns(cols_per_row)
    for col, blk in zip(cols, row_blocks):
        with col:
            st.markdown(render_stage_table(blk), unsafe_allow_html=True)
