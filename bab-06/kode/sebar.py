"""Simulasi penyebaran worm: hanya angka di memori.

Program ini tidak membuka jaringan, tidak memindai alamat, dan
tidak menyalin berkas apa pun. "Komputer" hanyalah nomor urut.
"""
import argparse
import csv
import random

ALAMAT = 100_000      # banyaknya nomor yang mungkin dipilih
RENTAN = 2_000        # nomor 0 sampai 1.999 dianggap rentan
AWAL = 5              # jumlah yang terinfeksi pada menit ke-0


def simulasi(pindai, sebelum, laju, menit, benih):
    acak = random.Random(benih)
    rentan = set(range(RENTAN))
    # Tambalan yang dipasang sebelum wabah mengurangi sasaran.
    rentan -= set(acak.sample(range(AWAL, RENTAN),
                              round(sebelum * RENTAN)))
    sakit = set(range(AWAL))
    rentan -= sakit
    pernah = AWAL
    baris = [(0, len(sakit), pernah)]
    for m in range(1, menit + 1):
        baru = set()
        for _ in range(len(sakit) * pindai):
            tujuan = acak.randrange(ALAMAT)
            if tujuan in rentan:
                baru.add(tujuan)
        rentan -= baru
        sakit |= baru
        pernah += len(baru)
        # Penambalan saat wabah: sebagian komputer tiap menit.
        for kelompok in (rentan, sakit):
            for k in sorted(kelompok):
                if acak.random() < laju:
                    kelompok.discard(k)
        baris.append((m, len(sakit), pernah))
    return baris


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pindai", type=int, default=40,
                   help="nomor yang dicoba tiap komputer per menit")
    p.add_argument("--sebelum", type=float, default=0,
                   help="bagian yang ditambal sebelum wabah (0-1)")
    p.add_argument("--laju", type=float, default=0,
                   help="bagian yang ditambal tiap menit (0-1)")
    p.add_argument("--menit", type=int, default=30)
    p.add_argument("--benih", type=int, default=6)
    p.add_argument("--csv", help="simpan hasil ke berkas CSV")
    a = p.parse_args()
    if not (0 <= a.sebelum <= 0.99 and 0 <= a.laju <= 1):
        p.error("--sebelum harus 0-0.99 dan --laju harus 0-1")
    if not (0 <= a.pindai <= 200 and 1 <= a.menit <= 200):
        p.error("--pindai harus 0-200 dan --menit harus 1-200")
    hasil = simulasi(a.pindai, a.sebelum, a.laju, a.menit, a.benih)
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["menit", "terinfeksi", "pernah"])
            w.writerows(hasil)
    print("menit  terinfeksi  pernah")
    for m, s, n in hasil:
        if m % 5 == 0:
            print(f"{m:5}  {s:10}  {n:6}")
    print(f"Pernah terinfeksi: {hasil[-1][2]} dari {RENTAN}")


if __name__ == "__main__":
    main()
