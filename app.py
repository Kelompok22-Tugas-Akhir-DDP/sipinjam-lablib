from datetime import date
import streamlit as st
from logika import (
    BATAS_HARI_PINJAM,
    DENDA_PER_HARI,
    AlatLab,
    Buku,
    ItemPinjaman,
    buat_ringkasan_rekap,       # Penanggung jawab: Fahri Abrian Herdiansyah
    cari_transaksi_rekursif,    # Penanggung jawab: Fahri Abrian Herdiansyah
    hitung_denda,               # Penanggung jawab: Muhammad Dandi Sabil
    proses_peminjaman,          # Penanggung jawab: Muhammad Dandi Sabil
    proses_pengembalian,        # Penanggung jawab: Moch Fachrie
    siapkan_tabel_transaksi,    # Penanggung jawab: Moch Fachrie
    validasi_data_item,         # Penanggung jawab: Aida Afifah
)

# Penanggung jawab utama file: Moch Fachrie (UI Streamlit, session_state)


def init_session_state() -> None:
    """Menginisialisasi katalog_item, daftar_transaksi, dan counter ID."""
    if "katalog_item" not in st.session_state:
        st.session_state.katalog_item = {}
    if "daftar_transaksi" not in st.session_state:
        st.session_state.daftar_transaksi = []
    if "counter_item" not in st.session_state:
        st.session_state.counter_item = 1
    if "next_trx_num" not in st.session_state:
        st.session_state.next_trx_num = 1


def render_katalog(katalog_item: dict[str, ItemPinjaman]) -> None:
    """Menampilkan tabel katalog Buku dan Alat Lab di Streamlit."""
    st.subheader("Katalog Buku & Alat Laboratorium")
    if not katalog_item:
        st.info("Belum ada item di katalog. Silakan tambahkan item terlebih dahulu.")
        return

    data = []
    for kode, item in katalog_item.items():
        data.append({
            "Kode": item.kode,
            "Nama Item": item.nama,
            "Kategori": "Buku" if isinstance(item, Buku) else "Alat Lab",
            "Stok Tersedia": item.stok,
            "Info Ringkas": item.info_ringkas(),
        })
    st.dataframe(data, use_container_width=True)


def render_form_tambah_item() -> None:
    """Menampilkan form tambah item (termasuk field khusus Buku/Alat Lab)."""
    st.subheader("Tambah Item Baru")
    kategori = st.selectbox("Kategori Item", ["Buku", "Alat Lab"])

    with st.form("form_tambah_item", clear_on_submit=True):
        nama = st.text_input("Nama Item")
        stok = st.number_input("Stok Awal", min_value=1, step=1, value=1)

        if kategori == "Buku":
            isbn = st.text_input("Kode ISBN")
            penerbit = st.text_input("Penerbit")
        else:
            nomor_seri = st.text_input("Nomor Seri")
            kondisi = st.selectbox("Kondisi", ["Baik", "Cukup", "Perlu Perbaikan"])

        if st.form_submit_button("Simpan Item"):
            # Memanggil validasi_data_item() milik Aida Afifah
            valid, pesan = validasi_data_item(nama, kategori, stok)
            if not valid:
                st.error(pesan)
            else:
                prefix = "B" if kategori == "Buku" else "A"
                kode = f"{prefix}{st.session_state.counter_item:02d}"
                st.session_state.counter_item += 1

                if kategori == "Buku":
                    item_baru = Buku(kode, nama, int(stok), isbn, penerbit)
                else:
                    item_baru = AlatLab(kode, nama, int(stok), nomor_seri, kondisi)

                st.session_state.katalog_item[kode] = item_baru
                st.success(f"Item '{nama}' berhasil ditambahkan dengan kode {kode}.")


def render_form_peminjaman() -> None:
    """Menampilkan form pencatatan peminjaman."""
    st.subheader("Catat Peminjaman")
    if not st.session_state.katalog_item:
        st.warning("Katalog masih kosong. Tambahkan item sebelum meminjam.")
        return

    with st.form("form_peminjaman", clear_on_submit=True):
        nama_peminjam = st.text_input("Nama Peminjam")
        nim = st.text_input("NIM")
        kode_item = st.selectbox("Pilih Item", list(st.session_state.katalog_item.keys()))
        jumlah = st.number_input("Jumlah Pinjam", min_value=1, step=1, value=1)
        tgl_pinjam = st.date_input("Tanggal Pinjam", value=date.today())

        if st.form_submit_button("Proses Peminjaman"):
            # Memanggil proses_peminjaman() milik Muhammad Dandi Sabil
            berhasil, pesan, transaksi, next_num = proses_peminjaman(
                st.session_state.katalog_item,
                st.session_state.daftar_transaksi,
                nama_peminjam,
                nim,
                kode_item,
                int(jumlah),
                tgl_pinjam,
                st.session_state.next_trx_num,
            )
            st.session_state.next_trx_num = next_num
            if berhasil and transaksi:
                st.success(f"{pesan} ID Transaksi: **{transaksi['id_transaksi']}**")
            else:
                st.error(pesan)


def render_form_pengembalian() -> None:
    """Menampilkan form pengembalian dan perhitungan denda."""
    st.subheader("Pengembalian & Hitung Denda")
    st.caption(
        f"Batas pinjam: {BATAS_HARI_PINJAM} hari | "
        f"Denda keterlambatan: Rp{DENDA_PER_HARI:,}/hari"
    )

    with st.form("form_pengembalian", clear_on_submit=True):
        id_transaksi = st.text_input("ID Transaksi (contoh: TRX-1)")
        tgl_kembali = st.date_input("Tanggal Pengembalian", value=date.today())

        if st.form_submit_button("Proses Pengembalian"):
            # Memanggil proses_pengembalian() milik Moch Fachrie
            berhasil, pesan, transaksi = proses_pengembalian(
                st.session_state.katalog_item,
                st.session_state.daftar_transaksi,
                id_transaksi,
                tgl_kembali,
            )
            if berhasil and transaksi:
                st.success(pesan)
                if transaksi["denda"] > 0:
                    st.warning(
                        f"Terlambat ({transaksi['lama_pinjam']} hari). "
                        f"Total denda: Rp{transaksi['denda']:,}"
                    )
            else:
                st.error(pesan)


def render_rekap_dan_pencarian() -> None:
    """Menampilkan rekap metrik, filter, dan pencarian rekursif."""
    st.subheader("Rekap & Pencarian Transaksi")

    keyword = st.text_input("Cari Nama / NIM / ID / Kode Item")
    status_filter = st.selectbox("Filter Status", ["Semua", "Dipinjam", "Dikembalikan"])

    # Memanggil cari_transaksi_rekursif() & buat_ringkasan_rekap() milik Fahri Abrian Herdiansyah
    hasil = cari_transaksi_rekursif(
        st.session_state.daftar_transaksi, keyword, status_filter
    )
    jml_trx, total_unit, total_denda, (jml_dipinjam, jml_kembali) = buat_ringkasan_rekap(hasil)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Transaksi", jml_trx)
    col2.metric("Total Unit", total_unit)
    col3.metric("Total Denda", f"Rp{total_denda:,}")
    col4.metric("Dipinjam", jml_dipinjam)
    col5.metric("Dikembalikan", jml_kembali)

    # Memanggil siapkan_tabel_transaksi() milik Moch Fachrie
    df = siapkan_tabel_transaksi(hasil)
    st.dataframe(df, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="SiPinjam LabLib", layout="wide")
    st.title("SiPinjam LabLib")
    st.write("Aplikasi Pencatatan Peminjaman Buku dan Alat Laboratorium")

    init_session_state()

    tab1, tab2, tab3, tab4 = st.tabs([
        "Katalog & Tambah Item",
        "Peminjaman",
        "Pengembalian",
        "Rekap & Pencarian",
    ])
    with tab1:
        render_katalog(st.session_state.katalog_item)
        st.divider()
        render_form_tambah_item()
    with tab2:
        render_form_peminjaman()
    with tab3:
        render_form_pengembalian()
    with tab4:
        render_rekap_dan_pencarian()


if __name__ == "__main__":
    main()