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

# --- STYLING CUSTOM (MIRIP 1 PAGE VIEW) ---
st.markdown(
    """
    <style>
    .block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 100%; }
    .summary-box {
        background-color: #FFFFFF;
        border: 1px solid #123458;
        border-left: 5px solid #123458;
        border-radius: 6px;
        padding: 8px 12px;
        margin-bottom: 8px;
    }
    .summary-title { font-size: 11px; color: #4E8D9C; font-weight: 700; text-transform: uppercase; }
    .summary-val { font-size: 18px; color: #123458; font-weight: 800; }
    .summary-sub { font-size: 11px; color: #555555; }

    /* Tabel Blok Proses (T-1, T-2, T-3, dst.) */
    .stage-wrapper {
        width: 100%;
        overflow-x: auto;
        margin-bottom: 16px;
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
        padding: 3px 6px;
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
        background-color: #FFFFFF;
        text-align: center;
        min-width: 34px;
    }
    .num-right { text-align: right; font-variant-numeric: tabular-nums; }
    .txt-center { text-align: center; }
    .txt-left { text-align: left; }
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
    blocks = []

    for r in range(n_rows):
        for c in range(n_cols):
            cell = str(raw.iat[r, c]).strip()
            if cell.lower() == "partai":
                if c + 1 < n_cols and str(raw.iat[r, c + 1]).strip().lower() == "artikel":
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
                        partai_val = str(raw.iat[dr, c]).strip()
                        artikel_val = str(raw.iat[dr, c + 1]).strip() if c + 1 < n_cols else ""

                        # Berhenti jika bertemu blok baru di bawahnya
                        if partai_val.lower() == "partai" or re.match(r"^T-\d+$", partai_val, re.I):
                            break

                        # Lewati baris kosong atau error #REF!
                        if not partai_val and not artikel_val:
                            continue
                        if partai_val.startswith("#") or artikel_val.startswith("#"):
                            continue

                        row_dict = {
                            "Light": str(raw.iat[dr, c - 2]).strip() if has_tls else "",
                            "W. Kirim": str(raw.iat[dr, c - 1]).strip() if has_tls else "",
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

    blocks.sort(key=lambda b: (b["row_pos"] // 15, b["col_pos"]))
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

# --- HEADER & FILTER BAR ---
st.markdown("### 📊 1 PAGE VIEW — WIP & STOCK MONITORING")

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
    cols_per_row = st.selectbox("Kolom", [3, 4], index=0)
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

# --- RINGKASAN ATAS (MIRIP SUMMARY TABLE DI 1 PAGE VIEW) ---
sum_cols = st.columns([1.2, 1.4] + [1.0] * min(len(filtered_blocks), 6))
with sum_cols[0]:
    st.markdown(
        f"""<div class="summary-box">
            <div class="summary-title">Total Partai</div>
            <div class="summary-val">{total_partai_all:,} Lot</div>
            <div class="summary-sub">Semua Proses</div>
        </div>""",
        unsafe_allow_html=True,
    )
with sum_cols[1]:
    st.markdown(
        f"""<div class="summary-box" style="border-left-color:#4E8D9C;">
            <div class="summary-title">Total Sqft</div>
            <div class="summary-val">{format_sqft(total_sqft_all)}</div>
            <div class="summary-sub">Akumulasi Terfilter</div>
        </div>""",
        unsafe_allow_html=True,
    )

for idx, fb in enumerate(filtered_blocks[:6]):
    with sum_cols[idx + 2]:
        st.markdown(
            f"""<div class="summary-box" style="border-left-color:#85C79A;">
                <div class="summary-title">{fb['code']} ({fb['partai_cnt']} Lot)</div>
                <div class="summary-val" style="font-size:15px;">{format_sqft(fb['sqft_sum'])}</div>
                <div class="summary-sub">{fb['name'][:22]}</div>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("---")


def render_stage_table(block: dict) -> str:
    """Render 1 blok tabel HTML dinamis (tinggi mengikuti jumlah baris tanpa row kosong)."""
    fdf = block["fdf"]
    headers = block["headers"]
    has_tls = block["has_tls"]
    n_data_cols = len(headers)

    html = '<div class="stage-wrapper"><table class="wip-table"><thead>'
    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-tls" colspan="2">TLS</th>'
    html += f'<th class="hdr-stage">{block["code"]}</th>'
    html += f'<th class="hdr-stage" colspan="{max(n_data_cols - 1, 1)}">{block["name"]}</th>'
    html += "</tr>"

    html += "<tr>"
    if has_tls:
        html += '<th class="hdr-col">Light</th><th class="hdr-col">W. Kirim</th>'
    for h in headers:
        html += f'<th class="hdr-col">{h}</th>'
    html += "</tr>"

    html += '<tr class="sub-row">'
    if has_tls:
        html += "<td></td><td></td>"
    for h in headers:
        if h.lower() == "artikel":
            html += f"<td>{block['partai_cnt']}</td>"
        elif h.lower() == "sqft":
            html += f'<td class="num-right">{format_sqft(block["sqft_sum"])}</td>'
        else:
            html += "<td></td>"
    html += "</tr></thead><tbody>"

    if fdf.empty:
        total_cols = n_data_cols + (2 if has_tls else 0)
        html += f'<tr><td colspan="{total_cols}" class="txt-center" style="color:#888;padding:6px;">Kosong / Tidak ada data sesuai filter</td></tr>'
    else:
        for _, row in fdf.iterrows():
            html += "<tr>"
            if has_tls:
                light_val = str(row.get("Light", "")).strip()
                kirim_val = str(row.get("W. Kirim", "")).strip()
                cls_l = "cell-green" if light_val else "cell-blank"
                cls_k = "cell-green" if kirim_val else "cell-blank"
                html += f'<td class="{cls_l}">{light_val}</td><td class="{cls_k}">{kirim_val}</td>'

            for h in headers:
                val = str(row.get(h, "")).strip()
                h_low = h.lower()
                if h_low == "sqft":
                    html += f'<td class="num-right">{format_sqft(row["_sqft_num"])}</td>'
                elif h_low in ("partai", "origin", "jenis", "grade", "spo"):
                    html += f'<td class="txt-center">{val}</td>'
                else:
                    html += f'<td class="txt-left">{val}</td>'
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
