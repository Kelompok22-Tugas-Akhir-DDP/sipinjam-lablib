# SiPinjam LabLib

Aplikasi **Sistem Peminjaman Buku dan Alat Laboratorium** berbasis **Python** dan **Streamlit** yang disusun berdasarkan flowchart alur peminjaman, pengembalian, penambahan item, dan rekap transaksi.

## Struktur File
- `main.py` — File utama aplikasi Streamlit.
- `requirements.txt` — Daftar dependensi Python.
- `README.md` — Panduan instalasi dan menjalankan aplikasi.

## Cara Menjalankan (Bebas Error `ModuleNotFoundError`)

1. Ekstrak file ZIP, lalu buka folder tersebut di **VS Code** atau **PowerShell**.
2. Buat dan aktifkan *virtual environment* (disarankan agar tidak bentrok dengan paket global):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Pasang semua dependensi:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
4. Jalankan aplikasi:
   ```powershell
   python -m streamlit run main.py
   ```
