"""Membuat dan merusak berkas rekaan untuk Praktik 6.4.

Program hanya menulis ke empat nama berkas tetap di folder kerja/
dan berhenti jika folder itu tidak dibuat oleh program ini.
"""
import os
import sys
from pathlib import Path

FOLDER = Path("kerja")
TANDA = FOLDER / ".praktik-6-4"
ISI = {
    "nilai.csv": "nim,nilai\n0147,B\n0152,A\n0160,C\n",
    "jadwal.txt": "Senin 08.00 IF201 Ruang 3\n",
    "surat.txt": "Undangan rapat program studi (rekaan)\n",
    "catatan.txt": "Daftar pertanyaan untuk asisten (rekaan)\n",
}


def berhenti(pesan):
    sys.exit("DITOLAK: " + pesan)


def periksa_folder():
    if FOLDER.is_symlink() or not TANDA.is_file():
        berhenti("folder kerja/ bukan buatan praktik ini")
    for nama in ISI:
        if (FOLDER / nama).is_symlink():
            berhenti(f"{nama} adalah tautan")


def buat():
    if FOLDER.exists() or FOLDER.is_symlink():
        berhenti("kerja/ sudah ada")
    FOLDER.mkdir()
    TANDA.touch()
    for nama, isi in ISI.items():
        (FOLDER / nama).write_text(isi)
    print(f"Dibuat: {len(ISI)} berkas")


def rusak():
    periksa_folder()
    for nama in ISI:
        # Isi diganti data acak; tidak ada kunci untuk membalikkannya.
        (FOLDER / nama).write_bytes(os.urandom(64))
    print(f"Dirusak: {len(ISI)} berkas")


def ubah():
    periksa_folder()
    with open(FOLDER / "nilai.csv", "a") as f:
        f.write("0171,B\n")
    print("Ditambah: satu baris pada nilai.csv")


PERINTAH = {"buat": buat, "ubah": ubah, "rusak": rusak}
if len(sys.argv) != 2 or sys.argv[1] not in PERINTAH:
    sys.exit("Pemakaian: python3 berkas.py buat|ubah|rusak")
if Path.cwd().name != "bab6":
    berhenti("jalankan dari folder bab6")
PERINTAH[sys.argv[1]]()
