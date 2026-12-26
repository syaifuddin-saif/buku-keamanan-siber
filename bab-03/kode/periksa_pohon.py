from collections import Counter
from itertools import product
from pohon import ANCAMAN, ASET, PELAKU

with open("daun.csv") as berkas:
    baris = [b.strip().split(",") for b in berkas if b.strip()]
ada = Counter(tuple(b[1:]) for b in baris)

harus = set(product(ANCAMAN, ASET, PELAKU))
print("Baris:", sum(ada.values()), " Seharusnya:", len(harus))
print("Hilang:", sorted(harus - set(ada)))
print("Ganda:", [d for d, n in ada.items() if n > 1])
print("Tidak dikenal:", sorted(set(ada) - harus))
