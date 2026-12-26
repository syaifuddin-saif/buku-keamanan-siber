import csv
from collections import Counter

KELOMPOK = {"perangkat keras", "perangkat lunak",
            "informasi", "infrastruktur"}
NILAI = {"rendah", "sedang", "tinggi"}

with open("aset.csv", newline="") as berkas:
    aset = list(csv.DictReader(berkas))

for a in aset:
    if None in a.values() or "" in a.values():
        print("Belum lengkap:", a["id"])
    if a["kelompok"] not in KELOMPOK or a["kepentingan"] not in NILAI:
        print("Isian tidak dikenal:", a["id"])

jumlah = Counter(a["kelompok"] for a in aset)
print("Jumlah aset:", len(aset))
for k in sorted(KELOMPOK):
    print(f"  {k:<16} {jumlah[k]}")
