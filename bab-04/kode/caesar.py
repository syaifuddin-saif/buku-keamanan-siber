"""Sandi Caesar untuk belajar.

python3 caesar.py geser N BERKAS     menggeser huruf sejauh N
python3 caesar.py semua BERKAS       mencoba ke-25 kunci
python3 caesar.py frekuensi BERKAS   menebak kunci dari frekuensi
python3 caesar.py ukur BERKAS        mengukur ketepatan tebakan
"""
import sys
from collections import Counter

ABJAD = "abcdefghijklmnopqrstuvwxyz"


def geser(teks, n):
    tabel = str.maketrans(
        ABJAD + ABJAD.upper(),
        ABJAD[n % 26:] + ABJAD[:n % 26]
        + (ABJAD[n % 26:] + ABJAD[:n % 26]).upper())
    return teks.translate(tabel)


def huruf(teks):
    return [h for h in teks.lower() if h in ABJAD]


def bagian(teks):
    isi = huruf(teks)
    jumlah = Counter(isi)
    return {h: jumlah[h] / len(isi) for h in ABJAD}


def jarak(teks, acuan):
    isi = huruf(teks)
    jumlah = Counter(isi)
    total = 0
    for h in ABJAD:
        # Batas bawah mencegah pembagian dengan nol.
        harapan = max(acuan[h], 0.0005) * len(isi)
        total += (jumlah[h] - harapan) ** 2 / harapan
    return total


def tebak(sandi, acuan):
    nilai = {n: jarak(geser(sandi, -n), acuan) for n in range(26)}
    return min(nilai, key=nilai.get)


def baca(nama):
    with open(nama, encoding="utf-8") as f:
        return f.read()


def ukur(teks, acuan):
    isi = "".join(huruf(teks))
    print("huruf  potongan  tepat")
    for panjang in (5, 10, 20, 40, 80, 160):
        awal = range(0, len(isi) - panjang + 1, 5)
        tepat = sum(tebak(geser(isi[i:i + panjang], 3), acuan) == 3
                    for i in awal)
        print(f"{panjang:5}  {len(awal):8}  {tepat / len(awal):5.0%}")


if __name__ == "__main__":
    arg = sys.argv[1:]
    if len(arg) == 3 and arg[0] == "geser":
        print(geser(baca(arg[2]), int(arg[1])), end="")
    elif len(arg) == 2 and arg[0] == "semua":
        baris = baca(arg[1]).splitlines()[0][:50]
        for n in range(1, 26):
            print(f"{n:2}  {geser(baris, -n)}")
    elif len(arg) == 2 and arg[0] == "frekuensi":
        acuan = bagian(baca("acuan.txt"))
        sandi = baca(arg[1])
        n = tebak(sandi, acuan)
        print(f"{len(huruf(sandi))} huruf, tebakan kunci {n}")
        print(geser(sandi, -n).splitlines()[0][:60])
    elif len(arg) == 2 and arg[0] == "ukur":
        ukur(baca(arg[1]), bagian(baca("acuan.txt")))
    else:
        sys.exit(__doc__)
