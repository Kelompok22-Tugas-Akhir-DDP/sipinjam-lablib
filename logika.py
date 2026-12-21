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

    def __init__(self, kode: str, nama: str, stok: int, isbn: str, penerbit: str) -> None:
        pass

    def info_ringkas(self) -> str:
        """Mengembalikan detail buku termasuk ISBN dan penerbit. Penanggung jawab: Muhammad Dandi Sabil."""
        pass


class AlatLab(ItemPinjaman):
    """Class turunan ItemPinjaman untuk data alat lab. Penanggung jawab: Muhammad Dandi Sabil."""

    def __init__(self, kode: str, nama: str, stok: int, nomor_seri: str, kondisi: str) -> None:
        pass

    def info_ringkas(self) -> str:
        """Mengembalikan detail alat lab beserta nomor seri dan kondisi. Penanggung jawab: Muhammad Dandi Sabil."""
        pass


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
) -> tuple[bool, str, dict[str, Any] | None, int]:
    """Mengecek stok, mengurangi stok, dan membuat transaksi baru. Penanggung jawab: Muhammad Dandi Sabil."""
    pass


def hitung_denda(tgl_pinjam: date, tgl_kembali: date) -> tuple[int, int]:
    """Menghitung lama pinjam (hari) dan denda keterlambatan. Penanggung jawab: Muhammad Dandi Sabil."""
    pass


def proses_pengembalian(
    katalog_item: dict[str, ItemPinjaman],
    daftar_transaksi: list[dict[str, Any]],
    id_transaksi: str,
    tgl_kembali: date,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Memvalidasi transaksi, mengembalikan stok, dan menghitung denda. Penanggung jawab: Moch Fachrie."""
    pass


def siapkan_tabel_transaksi(daftar_transaksi: list[dict[str, Any]]) -> Any:
    """Mengubah daftar transaksi menjadi tabel siap tampil di Streamlit. Penanggung jawab: Moch Fachrie."""
    pass


def cari_transaksi_rekursif(
    data: list[dict[str, Any]],
    kata_kunci: str,
    filter_status: str = "Semua",
    index: int = 0,
    hasil: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Mencari dan menyaring transaksi secara rekursif. Penanggung jawab: Fahri Abrian Herdiansyah."""
    pass


def buat_ringkasan_rekap(hasil_rekap: list[dict[str, Any]]) -> tuple[int, int, int, tuple[int, int]]:
    """Menghitung metrik rekap dan ringkasan_filter (aktif, selesai). Penanggung jawab: Fahri Herdiansyah."""
    pass

 