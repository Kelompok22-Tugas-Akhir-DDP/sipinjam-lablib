from datetime import date
from typing import Any


BATAS_HARI_PINJAM = 3
DENDA_PER_HARI = 2000


class ItemPinjaman:
    """Class induk data barang (Buku / Alat Lab). Penanggung jawab: Aida."""

    def __init__(self, kode: str, nama: str, stok: int) -> None:
        self.kode = kode.strip()
        self.nama = nama.strip()
        self.stok = int(stok)

    def kurangi_stok(self, jumlah: int) -> bool:
        """Mengurangi stok item jika mencukupi. Penanggung jawab: Aida Afifah."""
        if jumlah <= 0 or self.stok < jumlah:
            return False
        self.stok -= jumlah
        return True

    def tambah_stok(self, jumlah: int) -> None:
        """Menambah stok item saat pengembalian. Penanggung jawab: Aida Afifah."""
        if jumlah > 0:
            self.stok += jumlah

    def info_ringkas(self) -> str:
        """Mengembalikan ringkasan informasi item. Penanggung jawab: Aida Afifah."""
        return f"[{self.kode}] {self.nama} (Stok: {self.stok})"

def validasi_data_item(nama: str, kategori: str, stok: int) -> tuple[bool, str]:
    """Memvalidasi input item baru (nama, kategori, stok). Penanggung jawab: Aida Afifah."""
    if not isinstance(nama, str) or not nama.strip():
        return False, "Nama item tidak boleh kosong."
    if kategori not in ("Buku", "Alat Lab"):
        return False, "Kategori harus 'Buku' atau 'Alat Lab'."
    try:
        stok_int = int(stok)
    except (TypeError, ValueError):
        return False, "Stok awal harus berupa angka bulat."
    if stok_int <= 0:
        return False, "Stok awal harus lebih besar dari 0."
    return True, "Data item valid."

class Buku(ItemPinjaman):
    """Class turunan ItemPinjaman untuk data buku. Penanggung jawab: Muhammad Dandi Sabil."""

    def _init_(self, kode: str, nama: str, stok: int, isbn: str, penerbit: str) -> None:
        super()._init_(kode, nama, stok)
        self.isbn = isbn.strip()
        self.penerbit = penerbit.strip()

    def info_ringkas(self) -> str:
        return (
            f"[{self.kode}] {self.nama} | Buku | ISBN: {self.isbn} | "
            f"Penerbit: {self.penerbit} | Stok: {self.stok}"
        )


class AlatLab(ItemPinjaman):
    """Class turunan ItemPinjaman untuk data alat lab. Penanggung jawab: Muhammad Dandi Sabil."""

    def _init_(self, kode: str, nama: str, stok: int, nomor_seri: str, kondisi: str) -> None:
        super()._init_(kode, nama, stok)
        self.nomor_seri = nomor_seri.strip()
        self.kondisi = kondisi.strip()

    def info_ringkas(self) -> str:
        return (
            f"[{self.kode}] {self.nama} | Alat Lab | Seri: {self.nomor_seri} | "
            f"Kondisi: {self.kondisi} | Stok: {self.stok}"
        )


def hitung_denda(tgl_pinjam: date, tgl_kembali: date) -> tuple[int, int]:
    """Menghitung selisih hari keterlambatan dan total denda. Penanggung jawab: Muhammad Dandi Sabil."""
    lama_pinjam = max(0, (tgl_kembali - tgl_pinjam).days)
    hari_terlambat = max(0, lama_pinjam - BATAS_HARI_PINJAM)
    denda = hari_terlambat * DENDA_PER_HARI
    return lama_pinjam, denda


def proses_peminjaman(
    katalog_item: dict[str, ItemPinjaman],
    daftar_transaksi: list[dict[str, Any]],
    nama_peminjam: str,
    nim: str,
    kode_item: str,
    jumlah: int,
    tgl_pinjam: date,
    next_trx_num: int,
) -> tuple[bool, str, dict[str, Any] | None, int]:
    """Mengecek stok, mengurangi stok, dan menyimpan transaksi baru. Penanggung jawab: Muhammad Dandi Sabil."""
    if not isinstance(nama_peminjam, str) or not nama_peminjam.strip():
        return False, "Nama peminjam wajib diisi.", None, next_trx_num
    if not isinstance(nim, str) or not nim.strip():
        return False, "NIM wajib diisi.", None, next_trx_num

    item = katalog_item.get(kode_item)
    if item is None:
        return False, f"Item dengan kode '{kode_item}' tidak ditemukan.", None, next_trx_num

    try:
        jumlah_int = int(jumlah)
    except (TypeError, ValueError):
        return False, "Jumlah pinjam harus berupa angka bulat.", None, next_trx_num

    if jumlah_int <= 0:
        return False, "Jumlah pinjam harus minimal 1.", None, next_trx_num

    if not item.kurangi_stok(jumlah_int):
        return (
            False,
            f"Stok tidak mencukupi. Tersedia {item.stok} unit untuk '{item.nama}'.",
            None,
            next_trx_num,
        )

    kategori = "Buku" if isinstance(item, Buku) else "Alat Lab" if isinstance(item, AlatLab) else "Item"
    id_transaksi = f"TRX-{next_trx_num}"
    transaksi_baru = {
        "id_transaksi": id_transaksi,
        "nama_peminjam": nama_peminjam.strip(),
        "nim": nim.strip(),
        "kode_item": item.kode,
        "nama_item": item.nama,
        "kategori": kategori,
        "jumlah": jumlah_int,
        "tgl_pinjam": tgl_pinjam,
        "tgl_kembali": None,
        "lama_pinjam": None,
        "denda": 0,
        "status": "Dipinjam",
    }
    daftar_transaksi.append(transaksi_baru)
    return True, "Peminjaman berhasil diproses.", transaksi_baru, next_trx_num + 1


    def info_ringkas(self) -> str:
        return (
            f"[{self.kode}] {self.nama} | Alat Lab | Seri: {self.nomor_seri} | "
            f"Kondisi: {self.kondisi} | Stok: {self.stok}"
        )

    def validasi_data_item(nama: str, kategori: str, stok: int) -> tuple[bool, str]:
    """Memvalidasi input item baru (nama, kategori, stok). Penanggung jawab: Aida Afifah."""
    pass


def proses_peminjaman(
    katalog_item: dict[str, ItemPinjaman],
    daftar_transaksi: list[dict[str, Any]],
    nama_peminjam: str,
    nim: str,
    kode_item: str,
    jumlah: int,
    tgl_pinjam: date,
    next_trx_num: int,
)


import pandas as pd


def proses_pengembalian(
    katalog_item: dict[str, ItemPinjaman],
    daftar_transaksi: list[dict[str, Any]],
    id_transaksi: str,
    tgl_kembali: date,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Memvalidasi transaksi, mengembalikan stok, dan menghitung denda. Penanggung jawab: Moch Fachrie."""
    if not isinstance(id_transaksi, str) or not id_transaksi.strip():
        return False, "ID transaksi wajib diisi.", None

    target_id = id_transaksi.strip().upper()
    transaksi = next(
        (t for t in daftar_transaksi if str(t.get("id_transaksi", "")).upper() == target_id),
        None,
    )
    if transaksi is None:
        return False, f"ID Transaksi '{id_transaksi}' tidak ditemukan.", None

    if transaksi.get("status") == "Dikembalikan":
        return False, f"Transaksi '{transaksi['id_transaksi']}' sudah berstatus Dikembalikan.", None

    tgl_pinjam = transaksi.get("tgl_pinjam")
    if isinstance(tgl_pinjam, date) and tgl_kembali < tgl_pinjam:
        return False, "Tanggal kembali tidak boleh lebih awal dari tanggal pinjam.", None

    lama_pinjam, denda = hitung_denda(tgl_pinjam, tgl_kembali)

    kode_item = transaksi.get("kode_item") or transaksi.get("item_id")
    item = katalog_item.get(kode_item) if kode_item else None
    jumlah = int(transaksi.get("jumlah", 0))
    if item is not None and jumlah > 0:
        item.tambah_stok(jumlah)

    transaksi["tgl_kembali"] = tgl_kembali
    transaksi["lama_pinjam"] = lama_pinjam
    transaksi["denda"] = denda
    transaksi["status"] = "Dikembalikan"

    return True, "Pengembalian berhasil diproses.", transaksi


def siapkan_tabel_transaksi(daftar_transaksi: list[dict[str, Any]]) -> pd.DataFrame:
    """Mengubah daftar transaksi menjadi tabel siap tampil di Streamlit. Penanggung jawab: Moch Fachrie."""
    kolom_tampil = [
        "ID Transaksi",
        "Nama Peminjam",
        "NIM",
        "Kode Item",
        "Nama Item",
        "Kategori",
        "Jumlah",
        "Tgl Pinjam",
        "Tgl Kembali",
        "Lama Pinjam (Hari)",
        "Denda (Rp)",
        "Status",
    ]
    if not daftar_transaksi:
        return pd.DataFrame(columns=kolom_tampil)

    baris = []
    for t in daftar_transaksi:
        baris.append(
            {
                "ID Transaksi": t.get("id_transaksi", ""),
                "Nama Peminjam": t.get("nama_peminjam", ""),
                "NIM": t.get("nim", ""),
                "Kode Item": t.get("kode_item") or t.get("item_id", ""),
                "Nama Item": t.get("nama_item", ""),
                "Kategori": t.get("kategori", ""),
                "Jumlah": t.get("jumlah", 0),
                "Tgl Pinjam": t.get("tgl_pinjam"),
                "Tgl Kembali": t.get("tgl_kembali"),
                "Lama Pinjam (Hari)": t.get("lama_pinjam"),
                "Denda (Rp)": t.get("denda", 0),
                "Status": t.get("status", ""),
            }
        )

    return pd.DataFrame(baris, columns=kolom_tampil)

def cari_transaksi_rekursif(
    data: list[dict[str, Any]],
    kata_kunci: str,
    filter_status: str = "Semua",
    index: int = 0,
    hasil: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Mencari dan menyaring transaksi secara rekursif. Penanggung jawab: Fahri Abrian Herdiansyah."""
    if hasil is None:
        hasil = []
    if index >= len(data):
        return hasil

    row = data[index]
    kw = (kata_kunci or "").strip().lower()

    status_row = str(row.get("status", ""))
    cocok_status = (
        filter_status == "Semua"
        or status_row.lower() == str(filter_status).lower()
    )

    bidang_teks = [
        str(row.get("id_transaksi", "")),
        str(row.get("nama_peminjam", "")),
        str(row.get("nim", "")),
        str(row.get("kode_item") or row.get("item_id", "")),
        str(row.get("nama_item", "")),
        str(row.get("kategori", "")),
    ]
    cocok_kw = not kw or any(kw in teks.lower() for teks in bidang_teks)

    if cocok_status and cocok_kw:
        hasil.append(row)

    return cari_transaksi_rekursif(data, kata_kunci, filter_status, index + 1, hasil)


def buat_ringkasan_rekap(
    hasil_rekap: list[dict[str, Any]],
) -> tuple[int, int, int, tuple[int, int]]:
    """Menghitung metrik rekap dan ringkasan_filter (dipinjam, dikembalikan). Penanggung jawab: Fahri Abrian Herdiansyah."""
    jumlah_transaksi = len(hasil_rekap)
    total_unit = sum(int(row.get("jumlah", 0)) for row in hasil_rekap)
    total_denda = sum(int(row.get("denda", 0)) for row in hasil_rekap)

    jumlah_dipinjam = sum(
        1 for row in hasil_rekap if str(row.get("status", "")).lower() == "dipinjam"
    )
    jumlah_kembali = sum(
        1
        for row in hasil_rekap
        if str(row.get("status", "")).lower() in ("dikembalikan", "kembali", "selesai")
    )
    ringkasan_filter: tuple[int, int] = (jumlah_dipinjam, jumlah_kembali)

    return jumlah_transaksi, total_unit, total_denda, ringkasan_filter