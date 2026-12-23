# ==============================================================================
# FLOATING MENU MASKOT: 1) CHAT DOMBING  |  2) CHAT 2 ARAH ANTAR USER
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


# --- HELPER CHAT 2 ARAH (GOOGLE SHEETS) ---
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


# --- DIALOG 2: CHAT 2 ARAH ANTAR USER (WAJIB IDENTITAS + LIVE AUTO-REFRESH) ---
@st.fragment(run_every="10s")
def render_two_way_feed(current_user: dict):
    messages, err = load_two_way_messages()
    if err:
        st.warning(err)
        return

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
                sender_name.lower() == current_user["nama"].lower()
                and sender_dept.lower() == current_user["bagian"].lower()
            )
            role = "user" if is_me else "assistant"
            with st.chat_message(role):
                st.markdown(f"**{sender_name}** · *{sender_dept}*  \n{body}")
                if ts:
                    st.caption(ts)


@st.dialog("Chat 2 Arah • Tim Tannery")
def open_two_way_chat_dialog():
    init_chatbot_state()
    st.markdown(
        """
        <div class="cb-header">
            <div style="font-size:24px;line-height:1;">💬</div>
            <div>
                Chat 2 Arah Tim Tannery
                <small>Sinkron otomatis tiap 10 detik via Google Sheets</small>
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

    # Bar info identitas aktif + tombol ganti identitas
    c_id, c_chg = st.columns([3.2, 1.4], vertical_alignment="center")
    with c_id:
        st.caption(f"Masuk sebagai: **{user['nama']}** ({user['bagian']})")
    with c_chg:
        if st.button("Ganti Identitas", key="tw_change_user", use_container_width=True):
            st.session_state["room_user"] = None
            st.rerun(scope="fragment")

    # Daftar pesan live
    render_two_way_feed(user)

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
@st.fragment
def render_floating_chatbot():
    init_chatbot_state()

    with st.popover(" ", use_container_width=False):
        st.markdown(
            """
            <div class="cb-header" style="margin-bottom:10px;">
                <div style="font-size:20px;">🐑</div>
                <div>
                    Pilih Menu Chat
                    <small>Dombing Bot atau Chat 2 Arah</small>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_dombing, col_user = st.columns(2)
        with col_dombing:
            if st.button("🤖\nChat\nDombing", key="menu_open_dombing", use_container_width=True):
                open_dombing_dialog()
        with col_user:
            if st.button("💬\nChat 2 Arah\nUser", key="menu_open_two_way", use_container_width=True):
                open_two_way_chat_dialog()
