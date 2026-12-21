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

 