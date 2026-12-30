
import streamlit as st
import json
import hashlib
import secrets
from pathlib import Path
from datetime import datetime

# ======================================
# 1. KONFIGURASI
# ======================================

st.set_page_config(
    page_title="Smart Laundry",
    page_icon="🧺",
    layout="wide"
)

DATA_FILE = Path("laundry_data.json")
QRIS_FILE = Path("qris.png")

HARGA_REGULER = 7000
HARGA_EXPRESS = 12000
DISKON = 0.10
MIN_DISKON = 50000


# ======================================
# 2. DESAIN WEBSITE
# ======================================

st.markdown("""
<style>
.stApp {
    background-color: #f3f6fb;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #1769aa;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

.stButton button {
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# ======================================
# 3. DATABASE
# ======================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def load_data():

    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            data = {}
    else:
        data = {}

    data.setdefault("users", [])
    data.setdefault("orders", [])

    if not any(
        u["username"] == "admin"
        for u in data["users"]
    ):
        data["users"].append({
            "username": "admin",
            "password": hash_password("admin123"),
            "role": "admin"
        })

    return data


def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


data = load_data()
save_data()


# ======================================
# 4. SESSION
# ======================================

if "login" not in st.session_state:
    st.session_state.login = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""


def logout():
    st.session_state.login = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.rerun()


# ======================================
# 5. LOGIN DAN REGISTER
# ======================================

if not st.session_state.login:

    st.markdown(
        '<div class="main-title">🧺 SMART LAUNDRY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Solusi laundry modern, cepat, dan terpercaya.'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    tab1, tab2 = st.tabs([
        "🔐 Login",
        "📝 Daftar Akun"
    ])

    # LOGIN
    with tab1:

        st.subheader("Masuk ke Akun")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submit:

            user = next(
                (
                    u for u in data["users"]
                    if u["username"] == username
                    and u["password"] == hash_password(password)
                ),
                None
            )

            if user:

                st.session_state.login = True
                st.session_state.username = username
                st.session_state.role = user["role"]

                st.rerun()

            else:
                st.error("Username atau password salah!")

    # REGISTER
    with tab2:

        st.subheader("Buat Akun Member")

        with st.form("register_form"):

            new_username = st.text_input(
                "Buat Username"
            )

            new_password = st.text_input(
                "Buat Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Konfirmasi Password",
                type="password"
            )

            register = st.form_submit_button(
                "Daftar Sekarang",
                use_container_width=True
            )

        if register:

            if not new_username.strip() or not new_password:
                st.warning("Semua kolom harus diisi.")

            elif len(new_password) < 6:
                st.warning("Password minimal 6 karakter.")

            elif new_password != confirm_password:
                st.error("Konfirmasi password tidak cocok.")

            elif any(
                u["username"] == new_username.strip()
                for u in data["users"]
            ):
                st.error("Username sudah digunakan.")

            else:

                data["users"].append({
                    "username": new_username.strip(),
                    "password": hash_password(new_password),
                    "role": "member"
                })

                save_data()

                st.success(
                    "Pendaftaran berhasil! Silakan login."
                )

    st.info(
        "Akun Admin awal: username admin, "
        "password admin123. Ganti password sebelum "
        "digunakan secara nyata."
    )

    st.stop()


# ======================================
# 6. SIDEBAR
# ======================================

st.sidebar.title("🧺 SMART LAUNDRY")

st.sidebar.write(
    f"Pengguna: **{st.session_state.username}**"
)

st.sidebar.write(
    f"Role: **{st.session_state.role.upper()}**"
)

if st.session_state.role == "admin":

    menu = st.sidebar.radio(
        "Menu Admin",
        [
            "Dashboard",
            "Kelola Pesanan",
            "Data Member",
            "Pengaturan QRIS"
        ]
    )

else:

    menu = st.sidebar.radio(
        "Menu Member",
        [
            "Dashboard",
            "Pesan Laundry",
            "Riwayat Pesanan"
        ]
    )

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):
    logout()


# ======================================
# 7. DASHBOARD ADMIN
# ======================================

if st.session_state.role == "admin":

    if menu == "Dashboard":

        st.title("📊 Dashboard Admin")

        st.write(
            "Selamat datang di panel pengelolaan Smart Laundry."
        )

        total_order = len(data["orders"])

        total_member = len([
            u for u in data["users"]
            if u["role"] == "member"
        ])

        selesai = len([
            o for o in data["orders"]
            if o["status"] == "Selesai"
        ])

        pendapatan = sum(
            o["total"]
            for o in data["orders"]
            if o["payment_status"] == "Lunas"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Pesanan", total_order)
        c2.metric("Total Member", total_member)
        c3.metric("Laundry Selesai", selesai)

        c4.metric(
            "Pendapatan",
            f"Rp{pendapatan:,.0f}"
        )

        st.subheader("Pesanan Terbaru")

        if data["orders"]:

            for order in reversed(data["orders"][-5:]):

                with st.container(border=True):

                    st.write(
                        f"**{order['id']}** | "
                        f"{order['username']}"
                    )

                    st.write(
                        f"Total: Rp{order['total']:,.0f}"
                    )

                    st.write(
                        f"Status: {order['status']}"
                    )

                    st.write(
                        f"Pembayaran: {order['payment_status']}"
                    )

        else:
            st.info("Belum ada pesanan.")


    # ==================================
    # 8. KELOLA PESANAN
    # ==================================

    elif menu == "Kelola Pesanan":

        st.title("📦 Kelola Pesanan")

        if not data["orders"]:

            st.info("Belum ada pesanan.")

        else:

            for order in data["orders"]:

                with st.container(border=True):

                    st.subheader(order["id"])

                    st.write(
                        f"Member: {order['username']}"
                    )

                    st.write(
                        f"Berat: {order['weight']} kg"
                    )

                    st.write(
                        f"Layanan: {order['service']}"
                    )

                    st.write(
                        f"Total: Rp{order['total']:,.0f}"
                    )

                    st.write(
                        f"Metode pembayaran: {order['payment']}"
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        status_options = [
                            "Menunggu",
                            "Diproses",
                            "Dicuci",
                            "Dikeringkan",
                            "Selesai"
                        ]

                        new_status = st.selectbox(
                            "Status Laundry",
                            status_options,
                            index=status_options.index(
                                order["status"]
                            ),
                            key=f"status_{order['id']}"
                        )

                    with col2:

                        payment_options = [
                            "Belum Lunas",
                            "Menunggu Verifikasi",
                            "Lunas"
                        ]

                        new_payment = st.selectbox(
                            "Status Pembayaran",
                            payment_options,
                            index=payment_options.index(
                                order["payment_status"]
                            ),
                            key=f"payment_{order['id']}"
                        )

                    if st.button(
                        "Simpan Perubahan",
                        key=f"save_{order['id']}"
                    ):

                        order["status"] = new_status
                        order["payment_status"] = new_payment

                        save_data()

                        st.success(
                            "Pesanan berhasil diperbarui!"
                        )

                        st.rerun()


    # ==================================
    # 9. DATA MEMBER
    # ==================================

    elif menu == "Data Member":

        st.title("👥 Data Member")

        members = [
            u for u in data["users"]
            if u["role"] == "member"
        ]

        st.metric(
            "Jumlah Member",
            len(members)
        )

        if members:

            for member in members:
                st.write("👤", member["username"])

        else:
            st.info("Belum ada member terdaftar.")


    # ==================================
    # 10. PENGATURAN QRIS
    # ==================================

    elif menu == "Pengaturan QRIS":

        st.title("💳 Pengaturan Pembayaran QRIS")

        st.write(
            "Upload gambar QRIS milik usaha laundry."
        )

        uploaded_file = st.file_uploader(
            "Upload Foto QRIS",
            type=["png", "jpg", "jpeg"]
        )

        if uploaded_file:

            if st.button("Simpan QRIS"):

                QRIS_FILE.write_bytes(
                    uploaded_file.getvalue()
                )

                st.success(
                    "Foto QRIS berhasil disimpan!"
                )

                st.rerun()

        if QRIS_FILE.exists():

            st.subheader("QRIS Saat Ini")

            st.image(
                str(QRIS_FILE),
                caption="QRIS Smart Laundry",
                width=300
            )

        else:
            st.warning("Belum ada foto QRIS.")


# ======================================
# 11. DASHBOARD MEMBER
# ======================================

else:

    if menu == "Dashboard":

        st.title("🏠 Dashboard Member")

        st.write(
            f"Selamat datang, **{st.session_state.username}**!"
        )

        my_orders = [
            o for o in data["orders"]
            if o["username"] == st.session_state.username
        ]

        total = len(my_orders)

        selesai = len([
            o for o in my_orders
            if o["status"] == "Selesai"
        ])

        proses = len([
            o for o in my_orders
            if o["status"] != "Selesai"
        ])

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Pesanan", total)
        c2.metric("Sedang Diproses", proses)
        c3.metric("Selesai", selesai)

        st.subheader("Informasi Layanan")

        col1, col2 = st.columns(2)

        with col1:

            st.info(
                "**Laundry Reguler**\n\n"
                f"Rp{HARGA_REGULER:,}/kg\n\n"
                "Estimasi 2-3 hari."
            )

        with col2:

            st.info(
                "**Laundry Express**\n\n"
                f"Rp{HARGA_EXPRESS:,}/kg\n\n"
                "Estimasi 1 hari."
            )

        st.success(
            "Diskon 10% untuk transaksi minimal Rp50.000!"
        )


    # ==================================
    # 12. PESAN LAUNDRY
    # ==================================

    elif menu == "Pesan Laundry":

        st.title("🧺 Pemesanan Laundry")

        with st.form("order_form"):

            nama = st.text_input(
                "Nama Pelanggan",
                value=st.session_state.username
            )

            berat = st.number_input(
                "Berat Cucian (kg)",
                min_value=1.0,
                max_value=100.0,
                value=2.0,
                step=0.5
            )

            layanan = st.selectbox(
                "Pilih Layanan",
                ["Reguler", "Express"]
            )

            pembayaran = st.selectbox(
                "Metode Pembayaran",
                ["Tunai", "Transfer", "QRIS"]
            )

            submit_order = st.form_submit_button(
                "Buat Pesanan",
                use_container_width=True
            )

        harga = (
            HARGA_REGULER
            if layanan == "Reguler"
            else HARGA_EXPRESS
        )

        subtotal = berat * harga

        diskon = (
            subtotal * DISKON
            if subtotal >= MIN_DISKON
            else 0
        )

        total = subtotal - diskon

        st.divider()

        st.subheader("Rincian Harga")

        st.write(
            f"Harga per kg: Rp{harga:,.0f}"
        )

        st.write(
            f"Berat: {berat} kg"
        )

        st.write(
            f"Subtotal: Rp{subtotal:,.0f}"
        )

        st.write(
            f"Diskon: Rp{diskon:,.0f}"
        )

        st.markdown(
            f"### Total Pembayaran: Rp{total:,.0f}"
        )

        if submit_order:

            if not nama.strip():

                st.error(
                    "Nama pelanggan harus diisi."
                )

            else:

                order_id = (
                    "LDR"
                    + datetime.now().strftime("%y%m%d%H%M%S")
                    + secrets.token_hex(2).upper()
                )

                payment_status = (
                    "Menunggu Verifikasi"
                    if pembayaran == "QRIS"
                    else "Belum Lunas"
                )

                order = {
                    "id": order_id,
                    "username": st.session_state.username,
                    "nama": nama,
                    "weight": berat,
                    "service": layanan,
                    "payment": pembayaran,
                    "subtotal": subtotal,
                    "discount": diskon,
                    "total": total,
                    "status": "Menunggu",
                    "payment_status": payment_status,
                    "date": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    )
                }

                data["orders"].append(order)

                save_data()

                st.success(
                    f"Pesanan berhasil dibuat! ID: {order_id}"
                )

                if pembayaran == "QRIS":

                    if QRIS_FILE.exists():

                        st.subheader(
                            "Scan QRIS untuk Pembayaran"
                        )

                        st.image(
                            str(QRIS_FILE),
                            width=300
                        )

                        st.info(
                            "Lakukan pembayaran sesuai total "
                            "yang tertera. Status pembayaran "
                            "akan dikonfirmasi oleh admin."
                        )

                    else:

                        st.warning(
                            "QRIS belum diatur admin. "
                            "Silakan hubungi admin."
                        )

                elif pembayaran == "Transfer":

                    st.info(
                        "Silakan hubungi admin untuk "
                        "informasi rekening pembayaran."
                    )

                else:

                    st.info(
                        "Pembayaran tunai dilakukan "
                        "kepada petugas."
                    )


    # ==================================
    # 13. RIWAYAT PESANAN
    # ==================================

    elif menu == "Riwayat Pesanan":

        st.title("📋 Riwayat Pesanan")

        my_orders = [
            o for o in data["orders"]
            if o["username"] == st.session_state.username
        ]

        if my_orders:

            for order in reversed(my_orders):

                with st.container(border=True):

                    st.subheader(order["id"])

                    st.write(
                        f"Tanggal: {order['date']}"
                    )

                    st.write(
                        f"Layanan: {order['service']}"
                    )

                    st.write(
                        f"Berat: {order['weight']} kg"
                    )

                    st.write(
                        f"Pembayaran: {order['payment']}"
                    )

                    st.write(
                        f"Total: Rp{order['total']:,.0f}"
                    )

                    st.write(
                        f"Status Laundry: **{order['status']}**"
                    )

                    st.write(
                        f"Status Pembayaran: "
                        f"**{order['payment_status']}**"
                    )

        else:

            st.info(
                "Kamu belum mempunyai riwayat pesanan."
            )


# ======================================
# 14. FOOTER
# ======================================

st.divider()

st.markdown(
    """
    <center>
        <b>🧺 SMART LAUNDRY</b><br>
        Sistem Informasi Pengelolaan Jasa Laundry<br>
        © 2026 Smart Laundry
    </center>
    """,
    unsafe_allow_html=True
)
