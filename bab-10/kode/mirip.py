"""Menilai daftar domain terhadap daftar domain yang dikenal."""
import sys

import idna


def jarak(a, b):
    """Jumlah minimal huruf yang ditambah, dihapus, atau diganti."""
    baris = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        lama, baris[0] = baris[0], i
        for j, y in enumerate(b, 1):
            lama, baris[j] = baris[j], min(
                baris[j] + 1, baris[j - 1] + 1, lama + (x != y))
    return baris[-1]


def nilai(nama, dikenal):
    if nama in dikenal:
        return "dikenal"
    for d in dikenal:
        if nama.startswith(d + "."):
            return f"{d} hanya awalan"
    dekat = min(dikenal, key=lambda d: jarak(nama, d))
    n = jarak(nama, dekat)
    if n <= 2:
        return f"mirip {dekat}, jarak {n}"
    return "tidak mirip"


def main():
    if len(sys.argv) != 3:
        sys.exit("Pakai: python3 mirip.py DAFTAR DIKENAL")
    try:
        nama, dikenal = (open(f, encoding="utf-8").read().split()
                         for f in sys.argv[1:])
    except FileNotFoundError as e:
        sys.exit(f"Berkas tidak ditemukan: {e.filename}")
    for n in nama:
        ascii_ = idna.encode(n).decode()
        print(n)
        if ascii_ != n:
            print("    bentuk ASCII:", ascii_)
        print("    penilaian   :", nilai(n, dikenal))


main()
