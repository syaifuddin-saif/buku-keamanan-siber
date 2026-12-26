"""Menghitung jawaban yang menjadi satu-satunya di kelompoknya.

Seluruh jawaban dibuat acak oleh program ini. Tidak ada mahasiswa
sungguhan di dalamnya.
"""
import random
import sys
from collections import Counter

KOLOM = ["kelas", "angkatan", "waktu", "jalur"]


def data():
    r = random.Random(13)
    for i in range(120):
        yield {"kelas": "ABCD"[i // 30],
               "angkatan": r.choices([2022, 2023, 2024, 2025],
                                     [1, 2, 5, 2])[0],
               "waktu": r.choice(["pagi", "siang", "malam"]),
               "jalur": r.choices(["reguler", "pindahan"],
                                  [9, 1])[0]}


def kelompok(baris, kolom):
    return Counter(tuple(b[k] for k in kolom) for b in baris)


def ringkas(b):
    """Angkatan digabung, sedangkan waktu dan jalur dihapus."""
    tua = b["angkatan"] < 2024
    return {"kelas": b["kelas"],
            "angkatan": "2022-2023" if tua else "2024-2025"}


def laporkan(baris, kolom):
    c = kelompok(baris, kolom)
    satu = sum(v == 1 for v in c.values())
    print(f"{', '.join(kolom):<33}{satu:>7}{min(c.values()):>10}")


if __name__ == "__main__":
    baris = list(data())
    modus = sys.argv[1] if len(sys.argv) == 2 else ""
    if modus not in ("asli", "ringkas"):
        sys.exit("Pakai: python3 tunggal.py asli|ringkas")
    print(f"{'kolom yang digabungkan':<33}tunggal  terkecil")
    if modus == "asli":
        for k in range(1, 5):
            laporkan(baris, KOLOM[:k])
        c = kelompok(baris, KOLOM)
        print("contoh:", *next(k for k, v in c.items() if v == 1))
    else:
        laporkan([ringkas(b) for b in baris], KOLOM[:2])
