"""Menimbang bukti rekaan terhadap beberapa dugaan.

Hasilnya bahan diskusi, bukan nama pelaku.
"""
import json
import sys


def hitung(bukti, d):
    nilai = [b[d] for b in bukti]
    return nilai.count(1), nilai.count(-1)


def tabel(judul, dugaan, bukti):
    print(f"{judul} ({len(bukti)} bukti)")
    print("  dugaan  cocok  bertentangan")
    for d in dugaan:
        cocok, lawan = hitung(bukti, d)
        print(f"  {d:<8}{cocok:>5}{lawan:>14}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Pakai: python3 timbang.py bukti.json")
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            kasus = json.load(f)
    except FileNotFoundError:
        sys.exit("Berkas tidak ditemukan")
    except json.JSONDecodeError as e:
        sys.exit(f"JSON rusak pada baris {e.lineno}")
    for d, arti in kasus["dugaan"].items():
        print(f"{d}: {arti}")
    print()
    tabel("Semua bukti", kasus["dugaan"], kasus["bukti"])
    kuat = [b for b in kasus["bukti"]
            if not b["mudah_dipalsukan"]]
    tabel("Tanpa yang mudah dipalsukan", kasus["dugaan"], kuat)
    print("Belum diketahui:")
    for b in kasus["belum_diketahui"]:
        print(f"  - {b}")
