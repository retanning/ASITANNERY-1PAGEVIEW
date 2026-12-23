import base64
import os
import re
import smtplib
from datetime import datetime
from email.message import EmailMessage

import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

# ==============================================================================
# KONFIGURASI MASKOT & CSS INTERAKTIF
# ==============================================================================
MASCOT_FILE = "Maskot_Tannery.png"


def get_base64_image(image_path: str) -> str:
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            data = f.read()
        return f"data:image/png;base64,{base64.b64encode(data).decode()}"
    return ""


mascot_base64 = get_base64_image(MASCOT_FILE)

# CSS khusus tombol floating maskot + balon teks
mascot_bg_css = (
    f"background-image: url('{mascot_base64}') !important;"
    if mascot_base64
    else "background-color: #123458 !important;"
)

st.markdown(
    f"""
    <style>
    /* Posisi container popover melayang di kanan bawah */
    div[data-testid="stPopover"] {{
        position: fixed;
        bottom: 75px;   /* Geser naik/turun di sini */
        right: 24px;    /* Geser kiri/kanan di sini */
        z-index: 99999;
    }}

    /* Animasi mengambang halus */
    @keyframes mascot-float {{
        0% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-6px); }}
        100% {{ transform: translateY(0px); }}
    }}

    /* Ubah tombol popover jadi gambar Maskot */
    div[data-testid="stPopover"] > button {{
        {mascot_bg_css}
        background-size: contain !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        width: 85px !important;
        height: 85px !important;
        padding: 0 !important;
        cursor: pointer;
        filter: drop-shadow(0 8px 14px rgba(0, 0, 0, 0.28));
        animation: mascot-float 3s ease-in-out infinite;
        transition: transform 0.25s ease, filter 0.25s ease;
        position: relative;
    }}

    /* Sembunyikan teks & panah kecil bawaan st.popover */
    div[data-testid="stPopover"] > button * {{
        display: none !important;
    }}

    /* Efek hover: sedikit membesar + glow halus */
    div[data-testid="stPopover"] > button:hover {{
        animation: none;
        transform: scale(1.1) translateY(-4px);
        filter: drop-shadow(0 12px 18px rgba(78, 141, 156, 0.55));
    }}

    /* Balon ucapan kecil di atas maskot */
    div[data-testid="stPopover"] > button::before {{
        content: "Chat me!";
        position: absolute;
        top: -24px;
        left: 50%;
        transform: translateX(-50%);
        background-color: #123458;
        color: #EDF7BD;
        font-size: 11px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 12px;
        white-space: nowrap;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
        border: 1px solid #4E8D9C;
    }}

    /* Header di dalam jendela chat */
    .cb-header-mascot {{
        display: flex;
        align-items: center;
        gap: 12px;
        background: linear-gradient(135deg, #123458 0%, #4E8D9C 100%);
        padding: 10px 14px;
        border-radius: 12px;
        margin-bottom: 10px;
    }}
    .cb-header-img {{
        width: 42px;
        height: 42px;
        border-radius: 50%;
        background-color: #EDF7BD;
        padding: 2px;
        object-fit: contain;
    }}
    .cb-header-title {{
        color: #FFFFFF;
        font-size: 13px;
        font-weight: 700;
        line-height: 1.2;
    }}
    .cb-header-subtitle {{
        color: #EDF7BD;
        font-size: 10px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# STATE & FUNGSI CHATBOT
# ==============================================================================
CHAT_STEPS = [
    ("nama", "Haloo!, Saya teman jauhnya ELON, siapa kamu ?"),
    ("bagian", "Kamu dari bagian mana?"),
    ("po_partai", "Pasti ada masalah ya? tulis nomor partai yang bermasalahnya"),
    ("keluhan", "Apa yang terjadi ?"),
    ("email_tujuan", "Mau Saya kirim ke siapa? tulis alamat email yaa!"),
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


def send_complaint_email(data: dict) -> tuple[bool, str]:
    try:
        cfg = st.secrets["email"]
        sender = cfg["sender"]
        app_password = cfg["app_password"]
        smtp_host = cfg.get("smtp_host", "smtp.gmail.com")
        smtp_port = int(cfg.get("smtp_port", 465))
    except Exception:
        return False, "Konfigurasi [email] di Secrets belum lengkap."

    recipient = data.get("email_tujuan", "").strip()
    if not is_valid_email(recipient):
        return False, "Alamat email tujuan tidak valid."

    msg = EmailMessage()
    msg["Subject"] = (
        f"[Laporan ASI Tannery] {data.get('po_partai', '-')} - {data.get('bagian', '-')}"
    )
    msg["From"] = sender
    msg["To"] = recipient

    body = (
        f"Laporan baru dari Chatbot ASI Tannery\n"
        f"{'-' * 40}\n"
        f"Waktu         : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Nama Pelapor  : {data.get('nama', '-')}\n"
        f"Bagian        : {data.get('bagian', '-')}\n"
        f"PO / Partai   : {data.get('po_partai', '-')}\n"
        f"Keluhan       : {data.get('keluhan', '-')}\n"
        f"Email Tujuan  : {recipient}\n"
    )
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
            server.login(sender, app_password)
            server.send_message(msg)
        return True, f"Terkirim ke {recipient}"
    except Exception as e:
        return False, f"Gagal kirim email: {e}"


def archive_to_gsheet(data: dict) -> tuple[bool, str]:
    try:
        sa_info = dict(st.secrets["gsheet_service_account"])
        log_cfg = st.secrets["gsheet_log"]
        sheet_id = log_cfg["sheet_id"]
        tab_name = log_cfg.get("tab_name", "Log Keluhan")
    except Exception:
        return False, "Kredensial Google Sheets di Secrets belum diset."

    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_info(sa_info, scopes=scopes)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(sheet_id)

        try:
            ws = spreadsheet.worksheet(tab_name)
        except gspread.WorksheetNotFound:
            ws = spreadsheet.add_worksheet(title=tab_name, rows=1000, cols=10)
            ws.append_row(
                [
                    "Timestamp",
                    "Nama Pelapor",
                    "Bagian",
                    "Nomor PO/Partai",
                    "Keluhan",
                    "Email Tujuan",
                    "Status",
                ]
            )

        ws.append_row(
            [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                data.get("nama", "-"),
                data.get("bagian", "-"),
                data.get("po_partai", "-"),
                data.get("keluhan", "-"),
                data.get("email_tujuan", "-"),
                "Terkirim",
            ]
        )
        return True, f"Tersimpan di tab '{tab_name}'"
    except Exception as e:
        return False, f"Gagal arsip ke Sheet: {e}"


# ==============================================================================
# RENDER FLOATING CHATBOT
# ==============================================================================
def render_floating_chatbot():
    init_chatbot_state()

    with st.popover(" ", use_container_width=False):
        header_img = (
            f'<img class="cb-header-img" src="{mascot_base64}">'
            if mascot_base64
            else ""
        )
        st.markdown(
            f"""
            <div class="cb-header-mascot">
                {header_img}
                <div>
                    <div class="cb-header-title">BOT TANNERY</div>
                    <div class="cb-header-subtitle">Teman Jauh ELON • Lapor Kendala</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        chat_box = st.container(height=280, border=False)
        with chat_box:
            for msg in st.session_state["cb_messages"]:
                avatar = (
                    MASCOT_FILE
                    if (msg["role"] == "assistant" and os.path.exists(MASCOT_FILE))
                    else None
                )
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

        step = st.session_state["cb_step"]

        # STEP 0–4: Input berurutan via st.form
        if step < len(CHAT_STEPS):
            field_key, _ = CHAT_STEPS[step]
            placeholders = {
                "nama": "Ketik nama kamu...",
                "bagian": "Contoh: Retanning",
                "po_partai": "Contoh: PO-123 / P-45",
                "keluhan": "Jelaskan kendala...",
                "email_tujuan": "Contoh: ppc@perusahaan.com",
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

                if field_key == "email_tujuan" and not is_valid_email(clean_val):
                    st.session_state["cb_messages"].append(
                        {"role": "user", "content": clean_val}
                    )
                    st.session_state["cb_messages"].append(
                        {
                            "role": "assistant",
                            "content": "⚠️ Format email belum sesuai. Mohon ketik ulang dengan benar (contoh: `nama@domain.com`).",
                        }
                    )
                    st.rerun()

                st.session_state["cb_data"][field_key] = clean_val
                st.session_state["cb_messages"].append(
                    {"role": "user", "content": clean_val}
                )

                next_step = step + 1
                st.session_state["cb_step"] = next_step

                if next_step < len(CHAT_STEPS):
                    st.session_state["cb_messages"].append(
                        {"role": "assistant", "content": CHAT_STEPS[next_step][1]}
                    )
                else:
                    d = st.session_state["cb_data"]
                    summary_md = (
                        "Cek dulu ya, datanya sudah benar belum sebelum dikirim:\n\n"
                        f"- **Nama:** {d.get('nama', '-')}\n"
                        f"- **Bagian:** {d.get('bagian', '-')}\n"
                        f"- **PO / Partai:** {d.get('po_partai', '-')}\n"
                        f"- **Keluhan:** {d.get('keluhan', '-')}\n"
                        f"- **Email Tujuan:** {d.get('email_tujuan', '-')}"
                    )
                    st.session_state["cb_messages"].append(
                        {"role": "assistant", "content": summary_md}
                    )
                st.rerun()

        # STEP 5: Konfirmasi sebelum kirim email & arsip
        elif step == len(CHAT_STEPS):
            c_ok, c_reset = st.columns(2)
            with c_ok:
                if st.button(
                    "✅ Kirim Laporan", key="cb_btn_send", use_container_width=True
                ):
                    d = st.session_state["cb_data"]
                    email_ok, email_msg = send_complaint_email(d)
                    sheet_ok, sheet_msg = archive_to_gsheet(d)

                    status_lines = ["✅ **Laporan selesai diproses!**"]
                    status_lines.append(
                        f"- Email: {'✔️' if email_ok else 'ℹ️'} {email_msg}"
                    )
                    status_lines.append(
                        f"- Arsip Sheet: {'✔️' if sheet_ok else 'ℹ️'} {sheet_msg}"
                    )

                    st.session_state["cb_messages"].append(
                        {"role": "assistant", "content": "\n".join(status_lines)}
                    )
                    st.session_state["cb_step"] = len(CHAT_STEPS) + 1
                    st.rerun()
            with c_reset:
                if st.button("🔄 Ulangi", key="cb_btn_retry", use_container_width=True):
                    reset_chatbot()
                    st.rerun()

        # STEP 6: Selesai -> Tombol laporan baru
        else:
            if st.button(
                "➕ Buat Laporan Baru", key="cb_btn_new", use_container_width=True
            ):
                reset_chatbot()
                st.rerun()


# Panggil di bagian paling bawah app.py
render_floating_chatbot()
