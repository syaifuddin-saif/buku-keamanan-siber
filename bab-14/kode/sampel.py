"""Peluang sampel audit luput dari semua akun yang melanggar.

Dua ratus akun dan enam pelanggarannya rekaan.
"""
import hashlib
import random
import sys
from datetime import datetime
from math import comb

AKUN, LANGGAR, ULANG = 200, 6, 50_000
UKURAN = (10, 20, 40, 60, 100)


def luput(n):
    return comb(AKUN - LANGGAR, n) / comb(AKUN, n)


def simulasi(n, r):
    kena = sum(min(r.sample(range(AKUN), n)) >= LANGGAR
               for _ in range(ULANG))
    return kena / ULANG


def angka(x):
    return f"{x:.4f}".replace(".", ",")


def catat(nama):
    with open(nama, "rb") as f:
        sidik = hashlib.sha256(f.read()).hexdigest()
    waktu = datetime.now().astimezone().isoformat(timespec="seconds")
    print(waktu, nama)
    print(sidik)


if __name__ == "__main__":
    if sys.argv[1:] == ["peluang"]:
        r = random.Random(14)
        print("sampel  hitungan  simulasi")
        for n in UKURAN:
            print(f"{n:>6}{angka(luput(n)):>10}"
                  f"{angka(simulasi(n, r)):>10}")
    elif len(sys.argv) == 3 and sys.argv[1] == "catat":
        try:
            catat(sys.argv[2])
        except FileNotFoundError:
            sys.exit("Berkas tidak ditemukan")
    else:
        sys.exit("Pakai: python3 sampel.py peluang|catat BERKAS")
