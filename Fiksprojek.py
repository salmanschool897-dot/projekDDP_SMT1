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
            # st.rerun()  <-- hapus atau jadikan komentar seperti ini
