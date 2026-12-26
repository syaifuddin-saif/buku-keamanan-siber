"""Memetakan kewajiban ke bukti, tenggat, dan masa simpan.

Pasal diperiksa penulis pada 26 Desember 2026. Program ini alat
belajar, bukan penentu kepatuhan.
"""
import csv
import sys
from datetime import date, datetime, timedelta

HARI_INI = date(2027, 1, 15)
UMUR_BUKTI = 365
MASA_SIMPAN = 90
HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu",
        "Minggu")


def baca(nama):
    with open(nama, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def umur(teks):
    return (HARI_INI - date.fromisoformat(teks)).days


def nilai(b):
    if not b["bukti"]:
        return "TIDAK ADA"
    return "LAMA" if umur(b["tanggal"]) > UMUR_BUKTI else "ada"


def bukti():
    for b in baca("kewajiban.csv"):
        print(f"{b['dasar']:<23}{b['kendali']:<28}{nilai(b)}")


def tenggat(teks):
    mulai = datetime.fromisoformat(teks)
    for nama, jam in (("mulai", 0), ("1 x 24 jam", 24),
                      ("3 x 24 jam", 72)):
        t = mulai + timedelta(hours=jam)
        print(f"{nama:<12}{HARI[t.weekday()]:<8}{t:%d-%m-%Y %H.%M}")


def simpan():
    for b in baca("log.csv"):
        n = umur(b["tanggal"])
        if n <= MASA_SIMPAN:
            sikap = "simpan"
        elif b["ditahan"]:
            sikap = f"tahan: {b['ditahan']}"
        else:
            sikap = "HAPUS"
        print(f"{b['berkas']:<20}{n:>4} hari  {sikap}")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["bukti"]:
            bukti()
        elif sys.argv[1:] == ["simpan"]:
            simpan()
        elif len(sys.argv) == 3 and sys.argv[1] == "tenggat":
            tenggat(sys.argv[2])
        else:
            sys.exit("Pakai: python3 petakan.py "
                     "bukti|simpan|tenggat WAKTU")
    except FileNotFoundError as e:
        sys.exit(f"{e.filename} tidak ditemukan")
    except ValueError:
        sys.exit("Tulis tanggal seperti 2027-01-06T16:20")
