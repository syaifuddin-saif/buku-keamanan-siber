"""Membandingkan kebijakan rekaan dengan kerangka rekaan A sampai D.

Pada baris persetujuan, 1 berarti hanya akses kritis dan 2 berarti
semua akses. Nilainya bukan milik kerangka atau peraturan nyata.
"""
import csv
import sys

KERANGKA = "ABCD"


def kurang(nilai, minta, arah):
    if arah == "min":
        return nilai < minta
    return nilai > minta


def baca(nama):
    with open(nama, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def bandingkan(baris, versi, pakai_arah=True):
    for k in KERANGKA:
        celah = []
        for b in baris:
            arah = b["arah"] if pakai_arah else "min"
            if kurang(int(b[versi]), int(b[k]), arah):
                celah.append(f"{b['aturan']} {b[versi]}/{b[k]}")
        print(f"{k}: {len(celah)}  {'; '.join(celah) or '-'}")


if __name__ == "__main__":
    modus = sys.argv[1] if len(sys.argv) == 2 else ""
    if modus not in ("lama", "baru", "tanpa-arah"):
        sys.exit("Pakai: python3 kesenjangan.py lama|baru|tanpa-arah")
    try:
        baris = baca("aturan.csv")
    except FileNotFoundError:
        sys.exit("aturan.csv tidak ditemukan")
    print(f"kesenjangan kebijakan ({modus}): berlaku/diminta")
    try:
        bandingkan(baris, "baru" if modus == "baru" else "lama",
                   modus != "tanpa-arah")
    except ValueError:
        sys.exit("aturan.csv memuat nilai yang bukan angka")
