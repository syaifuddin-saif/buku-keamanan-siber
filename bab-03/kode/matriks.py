import csv
from collections import Counter

# Aturan penggabungan pada Tabel 3.2: (peluang, dampak) -> risiko
ATURAN = {
    ("rendah", "rendah"): "rendah",
    ("rendah", "sedang"): "rendah",
    ("rendah", "tinggi"): "sedang",
    ("sedang", "rendah"): "rendah",
    ("sedang", "sedang"): "sedang",
    ("sedang", "tinggi"): "tinggi",
    ("tinggi", "rendah"): "sedang",
    ("tinggi", "sedang"): "tinggi",
    ("tinggi", "tinggi"): "tinggi",
}
PELUANG = {"rendah": 1, "sedang": 2, "tinggi": 3}
SKALA_1 = {"rendah": 1, "sedang": 2, "tinggi": 3}
SKALA_2 = {"rendah": 1, "sedang": 3, "tinggi": 9}

with open("risiko.csv", newline="") as berkas:
    sel = list(csv.DictReader(berkas))

print("Jumlah sel:", len(sel))
hitung = Counter(ATURAN[s["peluang"], s["dampak"]] for s in sel)
print("Tinggi:", hitung["tinggi"], " Sedang:", hitung["sedang"],
      " Rendah:", hitung["rendah"])
print("\nSel berisiko tinggi:")
for s in sel:
    if ATURAN[s["peluang"], s["dampak"]] == "tinggi":
        print(" ", s["aset"], "-", s["ancaman"])

print("\nPeluang  Dampak   Skala 1-2-3  Skala 1-3-9")
for p, d in [("sedang", "sedang"), ("rendah", "tinggi")]:
    skor_1 = PELUANG[p] * SKALA_1[d]
    skor_2 = PELUANG[p] * SKALA_2[d]
    print(f"{p:<8} {d:<8} {skor_1:<12} {skor_2}")
