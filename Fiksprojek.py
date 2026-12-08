import streamlit as st
from datetime import datetime
import time

# =========================
# PENGATURAN HALAMAN
# =========================
st.set_page_config(
    page_title="Smart Laundry",
    layout="centered"
)

# =========================
# INISIALISASI SESSION STATE
# =========================
if "orders" not in st.session_state:
    st.session_state.orders = [
        {
            "id": "ORD-001",
            "layanan": "Kiloan",
            "berat_atau_jumlah": 4,
            "satuan": "Kg",
            "total": 32000,
            "status_step": 2,  # 0: Dijemput, 1: Dicuci, 2: Dikeringkan, 3: Selesai
            "estimasi_menit": 25,
            "tanggal": "01 Des 2026, 13:30",
            "catatan": "Tanpa pewangi, Pisahkan baju putih"
        }
    ]

if "history" not in st.session_state:
    st.session_state.history = [
        {
            "id": "ORD-000",
            "layanan": "Kiloan",
            "berat_atau_jumlah": 3,
            "satuan": "Kg",
            "total": 24000,
            "tanggal": "25 Nov 2026, 10:15",
            "catatan": "Standar"
        }
    ]

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {
        "nama": "Budi Santoso",
        "no_hp": "0812-3456-7890",
        "alamat": "Jl. Contoh No. 10, Depok",
        "catatan_default": "Tanpa pewangi, Pisahkan baju putih"
    }

if "order_counter" not in st.session_state:
    st.session_state.order_counter = 2

if "active_page" not in st.session_state:
    st.session_state.active_page = "Beranda"

# Daftar Harga
HARGA_LAYANAN = {
    "Kiloan": {"harga": 8000, "satuan": "Kg", "estimasi": 120},
    "Satuan": {"harga": 15000, "satuan": "Pcs", "estimasi": 180},
    "Express": {"harga": 14000, "satuan": "Kg", "estimasi": 60}
}

STATUS_LIST = ["Dijemput", "Dicuci", "Dikeringkan", "Selesai"]

# =========================
# CSS CUSTOM
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #faf7ff;
}
h1, h2, h3 {
    color: #7d3c98;
}
.card {
    padding: 20px;
    border-radius: 15px;
    background-color: #ffffff;
    border-left: 6px solid #9b59b6;
    box-shadow: 0 4px 10px rgba(155, 89, 182, 0.1);
    margin-bottom: 15px;
}
.receipt-box {
    padding: 20px;
    border-radius: 10px;
    background-color: #ffffff;
    border: 2px dashed #9b59b6;
    font-family: monospace;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR (MENU 2, 3, 4 + KEMBALI KE BERANDA)
# =========================
with st.sidebar:
    st.title("Menu Smart Laundry")
    st.caption(f"Pelanggan: **{st.session_state.user_profile['nama']}**")
    st.divider()

    if st.button("Beranda", use_container_width=True):
        st.session_state.active_page = "Beranda"
        st.rerun()

    sidebar_menu = st.radio(
        "Fitur Lainnya",
        ["Lacak", "Riwayat", "Akun"],
        index=["Lacak", "Riwayat", "Akun"].index(st.session_state.active_page)
        if st.session_state.active_page in ["Lacak", "Riwayat", "Akun"] else 0
    )

    if sidebar_menu != st.session_state.active_page and st.session_state.active_page != "Beranda":
        st.session_state.active_page = sidebar_menu
        st.rerun()

    st.divider()
    st.write(f"**Pesanan Aktif:** {len(st.session_state.orders)}")
    st.write(f"**Total Riwayat:** {len(st.session_state.history)}")

# Sinkronkan pilihan sidebar saat pertama kali pindah dari Beranda
if st.session_state.active_page == "Beranda" and st.sidebar.button("Buka Menu Terpilih di Sidebar", key="sync_sidebar", use_container_width=True):
    st.session_state.active_page = sidebar_menu
    st.rerun()

menu = st.session_state.active_page

# =========================
# HEADER
# =========================
st.title("Smart Laundry")
st.write(f"Halo, **{st.session_state.user_profile['nama']}**! Selamat datang kembali")
st.divider()

# =========================
# 1. BERANDA (HALAMAN UTAMA)
# =========================
if menu == "Beranda":
    st.subheader("Layanan Kami")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Kiloan**\n\nRp8.000 / Kg\n\n*(Reguler 2 Jam)*")
    with col2:
        st.info("**Satuan**\n\nRp15.000 / Pcs\n\n*(Jas, Bedcover, dll)*")
    with col3:
        st.info("**Express**\n\nRp14.000 / Kg\n\n*(Kilat 1 Jam)*")

    # Form Pemesanan & Scan QR dalam Tabs
    tab_pesan, tab_qr = st.tabs(["Buat Pesanan Baru", "Scan QR Mesin Self-Service"])

    with tab_pesan:
        with st.form("form_pesanan"):
            layanan_dipilih = st.selectbox("Pilih Jenis Layanan", list(HARGA_LAYANAN.keys()))
            info_layanan = HARGA_LAYANAN[layanan_dipilih]

            jumlah = st.number_input(
                f"Estimasi Berat / Jumlah ({info_layanan['satuan']})",
                min_value=1, max_value=50, value=3
            )
            catatan = st.text_input(
                "Catatan Khusus",
                value=st.session_state.user_profile["catatan_default"]
            )

            estimasi_total = jumlah * info_layanan["harga"]
            st.write(f"**Estimasi Biaya:** Rp{estimasi_total:,}".replace(",", "."))

            submit_order = st.form_submit_button("Konfirmasi Pesanan", use_container_width=True)
            if submit_order:
                new_id = f"ORD-{st.session_state.order_counter:03d}"
                st.session_state.order_counter += 1
                st.session_state.orders.append({
                    "id": new_id,
                    "layanan": layanan_dipilih,
                    "berat_atau_jumlah": jumlah,
                    "satuan": info_layanan["satuan"],
                    "total": estimasi_total,
                    "status_step": 0,
                    "estimasi_menit": info_layanan["estimasi"],
                    "tanggal": datetime.now().strftime("%d %b %Y, %H:%M"),
                    "catatan": catatan
                })
                st.success(f"Pesanan **{new_id}** berhasil dibuat! Cek progres di menu Lacak.")
                time.sleep(1)
                st.rerun()

    with tab_qr:
        st.write("Masukkan kode yang tertera pada layar mesin cuci/pengering:")
        kode_mesin = st.text_input("Kode Mesin", placeholder="Contoh: MSN-04")
        if st.button("Hubungkan Mesin"):
            if kode_mesin:
                st.success(f"Terhubung ke **{kode_mesin.upper()}**! Mesin siap digunakan selama 45 menit.")
            else:
                st.warning("Silakan masukkan kode mesin terlebih dahulu.")

    # Ringkasan Status Cucian Aktif
    st.subheader("Status Cucian Aktif")
    if not st.session_state.orders:
        st.info("Tidak ada cucian yang sedang diproses saat ini.")
    else:
        for order in st.session_state.orders:
            step = order["status_step"]
            progress_val = int(((step + 1) / len(STATUS_LIST)) * 100)
            st.markdown(f"""
            <div class="card">
                <h4>{order['id']} • Laundry {order['layanan']} ({order['berat_atau_jumlah']} {order['satuan']})</h4>
                <p>Status: <b>{STATUS_LIST[step]}</b> | Sisa waktu: <b>{order['estimasi_menit']} menit</b></p>
            </div>
            """, unsafe_allow_html=True)
            st.progress(progress_val)

# =========================
# 2. LACAK (SIDEBAR)
# =========================
elif menu == "Lacak":
    st.subheader("Lacak Pesanan Aktif")

    if not st.session_state.orders:
        st.info("Belum ada pesanan aktif. Silakan buat pesanan di Beranda.")
    else:
        for idx, order in enumerate(st.session_state.orders):
            with st.container(border=True):
                st.markdown(f"### {order['id']} — Laundry {order['layanan']}")
                st.caption(f"Dipesan pada: {order['tanggal']}")

                step = order["status_step"]
                for i, status_name in enumerate(STATUS_LIST):
                    if i < step:
                        st.write(f"- {status_name} *(Selesai)*")
                    elif i == step:
                        st.write(f"- **{status_name}** *(Sedang berlangsung)*")
                    else:
                        st.write(f"- {status_name}")

                st.divider()
                c1, c2, c3 = st.columns(3)
                c1.metric("Sisa Waktu", f"{order['estimasi_menit']} mnt")
                c2.metric("Jumlah", f"{order['berat_atau_jumlah']} {order['satuan']}")
                c3.metric("Total Biaya", f"Rp{order['total']:,}".replace(",", "."))

                st.write(f"**Catatan:** {order['catatan']}")

                # Tombol simulasi update status
                if st.button(f"Simulasi Tahap Berikutnya ({order['id']})", key=f"sim_{order['id']}"):
                    if order["status_step"] < len(STATUS_LIST) - 2:
                        order["status_step"] += 1
                        order["estimasi_menit"] = max(10, order["estimasi_menit"] - 15)
                        st.rerun()
                    else:
                        completed_order = st.session_state.orders.pop(idx)
                        st.session_state.history.insert(0, completed_order)
                        st.success(f"Pesanan {completed_order['id']} telah selesai dan dipindahkan ke Riwayat!")
                        time.sleep(1)
                        st.rerun()

# =========================
# 3. RIWAYAT (SIDEBAR)
# =========================
elif menu == "Riwayat":
    st.subheader("Riwayat Pesanan Selesai")

    if not st.session_state.history:
        st.info("Belum ada riwayat pesanan.")
    else:
        for item in st.session_state.history:
            with st.container(border=True):
                col_info, col_btn = st.columns([2, 1])
                with col_info:
                    st.markdown(f"**{item['id']} — Laundry {item['layanan']}**")
                    st.write(f"{item['tanggal']} • {item['berat_atau_jumlah']} {item['satuan']}")
                    st.write(f"**Rp{item['total']:,}** - Selesai".replace(",", "."))

                with col_btn:
                    if st.button("Pesan Ulang", key=f"re_{item['id']}", use_container_width=True):
                        new_id = f"ORD-{st.session_state.order_counter:03d}"
                        st.session_state.order_counter += 1
                        st.session_state.orders.append({
                            "id": new_id,
                            "layanan": item["layanan"],
                            "berat_atau_jumlah": item["berat_atau_jumlah"],
                            "satuan": item["satuan"],
                            "total": item["total"],
                            "status_step": 0,
                            "estimasi_menit": HARGA_LAYANAN[item["layanan"]]["estimasi"],
                            "tanggal": datetime.now().strftime("%d %b %Y, %H:%M"),
                            "catatan": item["catatan"]
                        })
                        st.success(f"Dipesan ulang sebagai **{new_id}**!")

                with st.expander("Lihat Struk Digital"):
                    st.markdown(f"""
                    <div class="receipt-box">
                        <b>=== SMART LAUNDRY RECEIPT ===</b><br>
                        No. Order : {item['id']}<br>
                        Tanggal   : {item['tanggal']}<br>
                        Pelanggan : {st.session_state.user_profile['nama']}<br>
                        -----------------------------<br>
                        Layanan   : {item['layanan']}<br>
                        Jumlah    : {item['berat_atau_jumlah']} {item['satuan']}<br>
                        Catatan   : {item['catatan']}<br>
                        -----------------------------<br>
                        <b>TOTAL     : Rp{item['total']:,}</b><br>
                        Status    : LUNAS
                    </div>
                    """.replace(",", "."), unsafe_allow_html=True)

# =========================
# 4. AKUN (SIDEBAR)
# =========================
elif menu == "Akun":
    st.subheader("Profil & Preferensi")

    with st.form("form_akun"):
        nama = st.text_input("Nama Lengkap", value=st.session_state.user_profile["nama"])
        no_hp = st.text_input("Nomor WhatsApp", value=st.session_state.user_profile["no_hp"])
        alamat = st.text_area("Alamat Penjemputan", value=st.session_state.user_profile["alamat"])
        catatan_def = st.text_input("Catatan Cuci Default", value=st.session_state.user_profile["catatan_default"])

        if st.form_submit_button("Simpan Perubahan"):
            st.session_state.user_profile = {
                "nama": nama,
                "no_hp": no_hp,
                "alamat": alamat,
                "catatan_default": catatan_def
            }
            st.success("Profil berhasil diperbarui!")

    st.divider()
    st.subheader("Bantuan Pelanggan")
    if st.button("Hubungi Admin via WhatsApp"):
        st.info("Menghubungkan ke CS Smart Laundry (+62 811-0000-1234)...")
