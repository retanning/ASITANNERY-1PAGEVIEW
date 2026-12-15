import urllib.parse
import pandas as pd
import streamlit as st

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Historis PO Retanning (ET - FE)",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1SWR-BNKIWcPttwikJFJBcNmZAHJez_CuFXIMwz_W4_g"
SHEET_NAME = "PO RETANNING"
ENCODED_SHEET = urllib.parse.quote(SHEET_NAME)
GVIZ_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={ENCODED_SHEET}"

# --- PALET WARNA CUSTOM (SELARAS DENGAN 1 PAGE VIEW) ---
# #4A1414 : Deep Maroon
# #C94E4E : Coral Crimson
# #F8FCAC : Soft Cream Yellow
# #B7DABB : Sage Mint Green

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1.5rem;
        padding-left: 1.2rem;
        padding-right: 1.2rem;
        max-width: 100%;
    }

    /* Header Banner */
    .dash-banner {
        background: linear-gradient(90deg, #4A1414 0%, #6E2121 65%, #C94E4E 100%);
        color: #F8FCAC;
        padding: 12px 18px;
        border-radius: 8px;
        border-bottom: 4px solid #B7DABB;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .dash-banner-title {
        font-size: 17px;
        font-weight: 800;
        letter-spacing: 0.4px;
        margin: 0;
    }
    .dash-banner-sub {
        font-size: 11.5px;
        color: #FFFFFF;
        opacity: 0.92;
        margin-top: 2px;
    }

    /* Scorecard Ringkasan */
    .sc-card {
        background-color: #FFFFFF;
        border: 1.5px solid #4A1414;
        border-top: 4px solid #4A1414;
        border-radius: 8px;
        padding: 10px 12px;
        text-align: center;
        box-shadow: 0 2px 5px rgba(74, 20, 20, 0.08);
        margin-bottom: 8px;
    }
    .sc-title {
        font-size: 10.5px;
        font-weight: 800;
        color: #C94E4E;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .sc-val {
        font-size: 20px;
        font-weight: 900;
        color: #4A1414;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }
    .sc-sub {
        font-size: 10px;
        color: #5C3A3A;
        margin-top: 2px;
    }

    /* Tabel Historis */
    .hist-wrapper {
        width: 100%;
        max-height: 72vh;
        overflow: auto;
        border: 1.5px solid #4A1414;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(74, 20, 20, 0.10);
        background-color: #FFFFFF;
    }
    table.hist-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 10.5px;
        line-height: 1.25;
        background-color: #FFFFFF;
    }
    table.hist-table th, table.hist-table td {
        border: 1px solid #4A1414;
        padding: 4px 6px;
        vertical-align: middle;
        text-align: center;
    }
    table.hist-table thead th {
        position: sticky;
        z-index: 2;
    }
    table.hist-table thead tr:nth-child(1) th {
        top: 0;
        background-color: #4A1414;
        color: #F8FCAC;
        font-weight: 800;
        font-size: 10.5px;
        letter-spacing: 0.3px;
    }
    table.hist-table thead tr:nth-child(2) th {
        top: 25px;
        background-color: #F8FCAC;
        color: #4A1414;
        font-weight: 800;
        font-size: 10px;
    }
    /* Sticky kolom Nomor PO di kiri */
    table.hist-table th.sticky-po,
    table.hist-table td.sticky-po {
        position: sticky;
        left: 0;
        z-index: 3;
        min-width: 135px;
        max-width: 170px;
        font-weight: 800;
    }
    table.hist-table thead th.sticky-po {
        z-index: 4;
        background-color: #C94E4E !important;
        color: #FFFFFF !important;
    }
    table.hist-table tbody td.sticky-po {
        background-color: #FFFDF5;
        color: #4A1414;
        white-space: nowrap;
    }
    table.hist-table tbody tr:nth-child(even) {
        background-color: #FDFDF6;
    }
    table.hist-table tbody tr:hover {
        background-color: #F8FCAC;
    }
    table.hist-table tbody tr:hover td.sticky-po {
        background-color: #F8FCAC;
    }

    /* Pewarnaan TLS */
    .tls-problem {
        background-color: #C94E4E !important;
        color: #FFFFFF !important;
        font-weight: 800;
        white-space: nowrap;
    }
    .tls-potential {
        background-color: #F39C12 !important;
        color: #FFFFFF !important;
        font-weight: 800;
        white-space: nowrap;
    }
    .tls-ok {
        background-color: #B7DABB !important;
        color: #4A1414 !important;
        font-weight: 700;
        white-space: nowrap;
    }
    .cell-remark {
        text-align: left !important;
        min-width: 140px;
        max-width: 240px;
        white-space: normal;
        word-break: break-word;
        color: #2B1111;
    }
    .cell-empty {
        color: #C5B3B3;
    }
    hr {
        border: none;
        border-top: 2px solid #B7DABB;
        margin: 0.5rem 0 0.8rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def col_letter_to_idx(col_str: str) -> int:
    """Konversi huruf kolom Excel/Sheets (misal 'ET', 'FE') menjadi index 0-based."""
    idx = 0
    for ch in col_str.strip().upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def idx_to_col_letter(idx: int) -> str:
    """Konversi index 0-based kembali ke huruf kolom (misal 149 -> 'ET')."""
    n = idx + 1
    chars = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(65 + rem))
    return "".join(reversed(chars))


def is_valid_cell(val: str) -> bool:
    """Cek apakah sel benar-benar berisi data (bukan kosong, strip, atau error rumus)."""
    s = str(val).strip()
    if not s or s in {"-", "–", "—", "0", "nan", "None"}:
        return False
    if s.startswith("#"):
        return False
    return True


@st.cache_data(ttl=60)
def load_po_retanning_history():
    raw = pd.read_csv(GVIZ_CSV_URL, header=None, dtype=str).fillna("")
    n_rows, n_cols = raw.shape

    et_idx = col_letter_to_idx("ET")  # Kolom ET (index 149)
    fe_idx = min(col_letter_to_idx("FE"), n_cols - 1)  # Kolom FE (index 160)

    if n_rows < 10 or et_idx >= n_cols:
        return pd.DataFrame(), [], None

    # 1. Deteksi otomatis kolom Nomor PO pada baris header (baris 1 s/d 9 -> index 0..8)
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

    # Fallback jika header PO memakai variasi seperti "NO PO RETANNING"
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

    # 2. Ambil 2 level header untuk rentang kolom ET - FE dari baris 1 s/d 9 (forward-fill untuk merged cell)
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

    # Forward-fill nama Bagian pada baris header atas (karena di sheet biasanya di-merge per bagian)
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

    # 3. Ambil data mulai baris ke-10 (index 9) sampai baris terakhir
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

        # Hanya masukkan Nomor PO yang mempunyai isi di dalam rentang ET - FE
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


# --- BANNER ---
st.markdown(
    """
    <div class="dash-banner">
        <div>
            <div class="dash-banner-title">📜 DATA HISTORIS — PO RETANNING (KOLOM ET – FE)</div>
            <div class="dash-banner-sub">02. ASI TANNERY DATA CENTER • TLS & Remarks Masing-Masing Bagian (Baris 10 – Akhir, Khusus Nomor PO Terisi)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- LOAD DATA ---
try:
    df_hist, col_meta, po_col_letter = load_po_retanning_history()
except Exception as e:
    st.error(f"Gagal membaca sheet `PO RETANNING`: {e}")
    st.stop()

if df_hist.empty:
    st.info("Belum ditemukan Nomor PO yang memiliki isi pada kolom ET sampai FE (mulai baris 10).")
    st.stop()

# --- FILTER BAR ---
all_groups = sorted({m["group"] for m in col_meta if m["group"]})

fc1, fc2, fc3, fc4, fc5 = st.columns([2.0, 1.5, 1.3, 1.2, 0.9])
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
    only_filled_bagian = st.checkbox("Hanya PO yg terisi di Bagian terpilih", value=True)
with fc5:
    st.write("")
    st.write("")
    if st.button("🔄 Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# Filter kolom berdasarkan Bagian terpilih
visible_meta = (
    col_meta
    if sel_bagian == "Semua Bagian"
    else [m for m in col_meta if m["group"] == sel_bagian]
)

# Filter baris Nomor PO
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

# --- SCORECARD RINGKASAN ---
total_po_hist = len(filtered_df)
total_problem = int(filtered_df["_has_problem"].sum()) if not filtered_df.empty else 0
total_potential = int(filtered_df["_has_potential"].sum()) if not filtered_df.empty else 0
total_entries = int(filtered_df["_filled_count"].sum()) if not filtered_df.empty else 0

s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown(
        f"""<div class="sc-card">
            <div class="sc-title">Total Nomor PO Historis</div>
            <div class="sc-val">{total_po_hist:,} PO</div>
            <div class="sc-sub">Kolom PO ({po_col_letter}) • Baris ≥ 10</div>
        </div>""".replace(",", "."),
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f"""<div class="sc-card" style="border-top-color:#C94E4E;">
            <div class="sc-title">PO Status PROBLEM</div>
            <div class="sc-val" style="color:#C94E4E;">{total_problem:,} PO</div>
            <div class="sc-sub">Tercatat pada kolom TLS</div>
        </div>""".replace(",", "."),
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f"""<div class="sc-card" style="border-top-color:#F39C12;">
            <div class="sc-title">PO Status POTENTIAL</div>
            <div class="sc-val" style="color:#D68910;">{total_potential:,} PO</div>
            <div class="sc-sub">Tercatat pada kolom TLS</div>
        </div>""".replace(",", "."),
        unsafe_allow_html=True,
    )
with s4:
    st.markdown(
        f"""<div class="sc-card" style="border-top-color:#B7DABB;">
            <div class="sc-title">Total Catatan Terisi</div>
            <div class="sc-val">{total_entries:,}</div>
            <div class="sc-sub">Akumulasi sel terisi ET – FE</div>
        </div>""".replace(",", "."),
        unsafe_allow_html=True,
    )

st.markdown("<hr>", unsafe_allow_html=True)

# --- RENDER TABEL HISTORIS HTML (GROUPED HEADER BAGIAN + TLS & REMARKS) ---
if filtered_df.empty:
    st.warning("Tidak ada Nomor PO historis yang sesuai dengan kriteria filter.")
else:
    # Hitung colspan untuk header tingkat 1 (Nama Bagian)
    group_spans = []
    for m in visible_meta:
        if group_spans and group_spans[-1][0] == m["group"]:
            group_spans[-1][1] += 1
        else:
            group_spans.append([m["group"], 1])

    html = '<div class="hist-wrapper"><table class="hist-table"><thead>'

    # Header Baris 1: Nomor PO + Nama Bagian (Merged Colspan)
    html += "<tr>"
    html += '<th class="sticky-po" rowspan="2">NOMOR PO</th>'
    for grp_name, span in group_spans:
        html += f'<th colspan="{span}">{grp_name}</th>'
    html += "</tr>"

    # Header Baris 2: Sub-kolom (TLS / Remarks / Kode Kolom)
    html += "<tr>"
    for m in visible_meta:
        html += f'<th title="Kolom {m["col_letter"]}">{m["sub"]}</th>'
    html += "</tr></thead><tbody>"

    # Isi Baris Data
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
                if "PROBLEM" in val_up:
                    html += f'<td class="tls-problem">{cell_val}</td>'
                elif "POTENTIAL" in val_up:
                    html += f'<td class="tls-potential">{cell_val}</td>'
                elif m["is_tls"]:
                    html += f'<td class="tls-ok">{cell_val}</td>'
                else:
                    html += f'<td class="cell-remark">{cell_val}</td>'
        html += "</tr>"

    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)
