from itertools import product

ANCAMAN = ["kerahasiaan", "integritas", "ketersediaan"]
ASET = ["perangkat keras", "perangkat lunak", "informasi"]
PELAKU = ["orang dalam", "orang luar", "gabungan"]

if __name__ == "__main__":
    for nomor, daun in enumerate(product(ANCAMAN, ASET, PELAKU), start=1):
        print(nomor, *daun, sep=",")
