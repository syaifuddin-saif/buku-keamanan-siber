"""Klien FTP: meminta daftar isi dalam mode aktif atau pasif."""
import ftplib
import sys

mode = sys.argv[1]
klien = ftplib.FTP("198.51.100.2", timeout=3)
klien.login("tamu", "rekaan")
klien.set_pasv(mode == "pasif")
try:
    baris = []
    klien.retrlines("LIST", baris.append)
    print(f"mode {mode}: BERHASIL, isi: {baris[0]}")
except (OSError, ftplib.Error) as galat:
    print(f"mode {mode}: GAGAL, {galat}")
