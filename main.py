from datetime import date, timedelta
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="SiPinjam LabLib",
    page_icon="📚",
    layout="wide",
)

BATAS_HARI_PINJAM = 3
DENDA_PER_HARI = 2000


def init_data() -> None:
    """Inisialisasi data awal katalog stok (Buku & Alat Lab) dan transaksi."""
    if "katalog" not in st.session_state:
        st.session_state.katalog = [
            {"id": "ITM-01", "nama": "Dasar-Dasar Pemrograman Python", "kategori": "Buku", "stok": 8},
            {"id": "ITM-02", "nama": "Kalkulus Multivariabel", "kategori": "Buku", "stok": 5},
            {"id": "ITM-03", "nama": "Mikroskop Binokuler", "kategori": "Alat Lab", "stok": 4},
            {"id": "ITM-04", "nama": "Multimeter Digital", "kategori": "Alat Lab", "stok": 6},
        ]

    if "transaksi" not in st.session_state:
        today = date.today()
        st.session_state.transaksi = [
            {
                "id_transaksi": "TRX-1001",
                "nama_peminjam": "Alya Pratama",
                "nim": "230101001",
                "item_id": "ITM-01",
                "nama_item": "Dasar-Dasar Pemrograman Python",
                "kategori": "Buku",
                "jumlah": 1,
                "tgl_pinjam": today - timedelta(days=5),
                "tgl_kembali": None,
                "lama_pinjam": None,
                "denda": 0,
                "status": "Dipinjam",
            }
        ]
        # Kurangi stok awal sesuai transaksi aktif di atas
        for item in st.session_state.katalog:
            if item["id"] == "ITM-01":
                item["stok"] = max(0, item["stok"] - 1)

    if "next_item_num" not in st.session_state:
        st.session_state.next_item_num = 5

    if "next_trx_num" not in st.session_state:
        st.session_state.next_trx_num = 1002


def validasi_data_item(nama: str, kategori: str, stok: int) -> tuple[bool, str]:
    """Validasi input data item baru (Nama, Kategori, Stok)."""
    if not nama or not nama.strip():
        return False, "Nama item tidak boleh kosong."
    if kategori not in ("Buku", "Alat Lab"):
        return False, "Kategori harus berupa 'Buku' atau 'Alat Lab'."
    if stok is None or int(stok) <= 0:
        return False, "Stok awal harus lebih besar dari 0."
    return True, "Data item valid."


def proses_peminjaman(
    nama_peminjam: str,
    nim: str,
    item_id: str,
    jumlah: int,
    tgl_pinjam: date,
) -> tuple[bool, str, dict | None]:
    """Memproses peminjaman jika stok mencukupi dan mengurangi stok katalog."""
    if not nama_peminjam.strip() or not nim.strip():
        return False, "Nama peminjam dan NIM wajib diisi.", None

    target_item = next((i for i in st.session_state.katalog if i["id"] == item_id), None)
    if target_item is None:
        return False, "Item tidak ditemukan di katalog.", None

    if jumlah <= 0:
        return False, "Jumlah pinjam harus minimal 1.", None

    if target_item["stok"] < jumlah:
        return (
            False,
            f"Stok Habis / Kurang! Tersedia {target_item['stok']} unit untuk '{target_item['nama']}'.",
            None,
        )

    target_item["stok"] -= jumlah
    trx_id = f"TRX-{st.session_state.next_trx_num}"
    st.session_state.next_trx_num += 1

    struk = {
        "id_transaksi": trx_id,
        "nama_peminjam": nama_peminjam.strip(),
        "nim": nim.strip(),
        "item_id": target_item["id"],
        "nama_item": target_item["nama"],
        "kategori": target_item["kategori"],
        "jumlah": int(jumlah),
        "tgl_pinjam": tgl_pinjam,
        "tgl_kembali": None,
        "lama_pinjam": None,
        "denda": 0,
        "status": "Dipinjam",
    }
    st.session_state.transaksi.append(struk)
    return True, "Peminjaman berhasil diproses.", struk


def hitung_denda(tgl_pinjam: date, tgl_kembali: date) -> tuple[int, int]:
    """Menghitung lama pinjam (hari) dan denda jika melebihi batas 3 hari."""
    lama_pinjam = max(0, (tgl_kembali - tgl_pinjam).days)
    hari_terlambat = max(0, lama_pinjam - BATAS_HARI_PINJAM)
    denda = hari_terlambat * DENDA_PER_HARI
    return lama_pinjam, denda


def proses_pengembalian(id_transaksi: str, tgl_kembali: date) -> tuple[bool, str, dict | None]:
    """Mengembalikan stok item, menghitung denda, dan memperbarui status transaksi."""
    trx = next(
        (t for t in st.session_state.transaksi if t["id_transaksi"].upper() == id_transaksi.strip().upper()),
        None,
    )
    if trx is None:
        return False, f"ID Transaksi '{id_transaksi}' tidak ditemukan.", None

    if trx["status"] == "Dikembalikan":
        return False, f"Transaksi '{trx['id_transaksi']}' sudah berstatus Dikembalikan.", None

    if tgl_kembali < trx["tgl_pinjam"]:
        return False, "Tanggal kembali tidak boleh lebih awal dari tanggal pinjam.", None

    lama_pinjam, denda = hitung_denda(trx["tgl_pinjam"], tgl_kembali)

    for item in st.session_state.katalog:
        if item["id"] == trx["item_id"]:
            item["stok"] += trx["jumlah"]
            break

    trx["tgl_kembali"] = tgl_kembali
    trx["lama_pinjam"] = lama_pinjam
    trx["denda"] = denda
    trx["status"] = "Dikembalikan"

    return True, "Pengembalian berhasil diproses.", trx


def cari_transaksi_rekursif(
    data: list[dict],
    kata_kunci: str,
    filter_status: str = "Semua",
    index: int = 0,
    hasil: list[dict] | None = None,
) -> list[dict]:
    """Mencari dan merekap data transaksi secara rekursif berdasarkan kata kunci dan status."""
    if hasil is None:
        hasil = []
    if index >= len(data):
        return hasil

    row = data[index]
    kw = kata_kunci.strip().lower()
    cocok_status = filter_status == "Semua" or row["status"] == filter_status
    cocok_kw = (
        not kw
        or kw in row["id_transaksi"].lower()
        or kw in row["nama_peminjam"].lower()
        or kw in row["nim"].lower()
        or kw in row["nama_item"].lower()
        or kw in row["kategori"].lower()
    )

    if cocok_status and cocok_kw:
        hasil.append(row)

    return cari_transaksi_rekursif(data, kata_kunci, filter_status, index + 1, hasil)


def tampilkan_katalog() -> None:
    st.subheader("📦 Katalog Stok (Buku & Alat Lab)")
    if st.session_state.katalog:
        df_katalog = pd.DataFrame(st.session_state.katalog)
        df_katalog.columns = ["ID Item", "Nama Item", "Kategori", "Stok Tersedia"]
        st.dataframe(df_katalog, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data item di katalog.")


def main() -> None:
    init_data()

    st.title("📚 SiPinjam LabLib")
    st.caption("Sistem Peminjaman Buku dan Alat Laboratorium")

    tampilkan_katalog()
    st.divider()

    menu = st.radio(
        "Pilih Menu Aksi",
        ["Tambah Item", "Pinjam", "Kembali", "Rekap", "Selesai"],
        horizontal=True,
    )

    if menu == "Tambah Item":
        st.header("➕ Tambah Item Baru")
        with st.form("form_tambah_item"):
            nama = st.text_input("Nama Item", placeholder="Contoh: Kimia Organik Dasar / Gelas Ukur 250ml")
            kategori = st.selectbox("Kategori", ["Buku", "Alat Lab"])
            stok = st.number_input("Stok Awal", min_value=0, step=1, value=1)
            submitted = st.form_submit_button("Simpan Item")

        if submitted:
            valid, pesan = validasi_data_item(nama, kategori, stok)
            if not valid:
                st.error(f"Error: {pesan}")
            else:
                item_baru = {
                    "id": f"ITM-{st.session_state.next_item_num:02d}",
                    "nama": nama.strip(),
                    "kategori": kategori,
                    "stok": int(stok),
                }
                st.session_state.next_item_num += 1
                st.session_state.katalog.append(item_baru)
                st.success(f"Berhasil! Item '{item_baru['nama']}' ({item_baru['id']}) ditambahkan ke katalog.")
                tampilkan_katalog()

    elif menu == "Pinjam":
        st.header("📤 Form Peminjaman")
        pilihan_item = {
            f"{i['id']} - {i['nama']} [{i['kategori']}] (Stok: {i['stok']})": i["id"]
            for i in st.session_state.katalog
        }

        with st.form("form_pinjam"):
            nama_peminjam = st.text_input("Nama Peminjam")
            nim = st.text_input("NIM")
            label_item = st.selectbox("Pilih Item", list(pilihan_item.keys()))
            jumlah = st.number_input("Jumlah Pinjam", min_value=1, step=1, value=1)
            tgl_pinjam = st.date_input("Tanggal Pinjam", value=date.today())
            submitted = st.form_submit_button("Proses Peminjaman")

        if submitted:
            item_id = pilihan_item[label_item]
            sukses, pesan, struk = proses_peminjaman(nama_peminjam, nim, item_id, int(jumlah), tgl_pinjam)
            if not sukses:
                st.error(pesan)
            else:
                st.success(pesan)
                st.subheader("🧾 Struk Bukti Peminjaman")
                st.json(
                    {
                        "ID Transaksi": struk["id_transaksi"],
                        "Nama Peminjam": struk["nama_peminjam"],
                        "NIM": struk["nim"],
                        "Item": f"{struk['nama_item']} ({struk['kategori']})",
                        "Jumlah": struk["jumlah"],
                        "Tanggal Pinjam": str(struk["tgl_pinjam"]),
                        "Batas Pinjam Tanpa Denda": f"{BATAS_HARI_PINJAM} hari",
                        "Status": struk["status"],
                    }
                )
                tampilkan_katalog()

    elif menu == "Kembali":
        st.header("📥 Form Pengembalian")
        transaksi_aktif = [
            f"{t['id_transaksi']} - {t['nama_peminjam']} ({t['nama_item']}, x{t['jumlah']}, Pinjam: {t['tgl_pinjam']})"
            for t in st.session_state.transaksi
            if t["status"] == "Dipinjam"
        ]

        with st.form("form_kembali"):
            if transaksi_aktif:
                st.caption("Transaksi sedang dipinjam: " + " | ".join(transaksi_aktif))
            id_transaksi = st.text_input("ID Transaksi", placeholder="Contoh: TRX-1001")
            tgl_kembali = st.date_input("Tanggal Kembali", value=date.today())
            submitted = st.form_submit_button("Proses Pengembalian")

        if submitted:
            sukses, pesan, trx = proses_pengembalian(id_transaksi, tgl_kembali)
            if not sukses:
                st.error(pesan)
            else:
                st.success(pesan)
                st.subheader("📋 Status & Rincian Denda")
                col1, col2, col3 = st.columns(3)
                col1.metric("Lama Pinjam", f"{trx['lama_pinjam']} hari")
                col2.metric("Denda (>3 hari)", f"Rp {trx['denda']:,}".replace(",", "."))
                col3.metric("Status", trx["status"])
                st.write(
                    f"**ID Transaksi:** {trx['id_transaksi']} | **Peminjam:** {trx['nama_peminjam']} ({trx['nim']}) | "
                    f"**Item:** {trx['nama_item']} (x{trx['jumlah']}) | **Tanggal Kembali:** {trx['tgl_kembali']}"
                )
                tampilkan_katalog()

    elif menu == "Rekap":
        st.header("📊 Rekap Data Transaksi")
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            kata_kunci = st.text_input("Filter / Kata Kunci Pencarian", placeholder="Cari ID, Nama, NIM, atau Item...")
        with col_f2:
            filter_status = st.selectbox("Filter Status", ["Semua", "Dipinjam", "Dikembalikan"])

        hasil_rekap = cari_transaksi_rekursif(
            st.session_state.transaksi,
            kata_kunci=kata_kunci,
            filter_status=filter_status,
        )

        total_transaksi = len(hasil_rekap)
        total_unit_dipinjam = sum(t["jumlah"] for t in hasil_rekap)
        total_denda = sum(t["denda"] for t in hasil_rekap)

        m1, m2, m3 = st.columns(3)
        m1.metric("Jumlah Transaksi", total_transaksi)
        m2.metric("Total Unit Item", total_unit_dipinjam)
        m3.metric("Total Denda", f"Rp {total_denda:,}".replace(",", "."))

        if hasil_rekap:
            df_rekap = pd.DataFrame(hasil_rekap)
            df_rekap = df_rekap[
                [
                    "id_transaksi",
                    "nama_peminjam",
                    "nim",
                    "nama_item",
                    "kategori",
                    "jumlah",
                    "tgl_pinjam",
                    "tgl_kembali",
                    "lama_pinjam",
                    "denda",
                    "status",
                ]
            ]
            df_rekap.columns = [
                "ID Transaksi",
                "Nama Peminjam",
                "NIM",
                "Nama Item",
                "Kategori",
                "Jumlah",
                "Tgl Pinjam",
                "Tgl Kembali",
                "Lama Pinjam (Hari)",
                "Denda (Rp)",
                "Status",
            ]
            st.dataframe(df_rekap, use_container_width=True, hide_index=True)
        else:
            st.warning("Tidak ada data transaksi yang sesuai dengan filter.")

    elif menu == "Selesai":
        st.header("✅ Sesi Selesai")
        st.info("Terima kasih telah menggunakan **SiPinjam LabLib**. Pilih menu lain di atas jika ingin melanjutkan transaksi.")


if __name__ == "__main__":
    main()
