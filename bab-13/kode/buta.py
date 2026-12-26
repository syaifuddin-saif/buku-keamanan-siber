"""Tanda tangan buta RSA tanpa pengisian baku, untuk belajar saja.

TIDAK AMAN untuk sistem nyata. Skema bakunya ada pada RFC 9474.
"""
import hashlib
import random
import secrets
import sys

from cryptography.hazmat.primitives.asymmetric import rsa

MAHASISWA = ["M1", "M2", "M3", "M4", "M5"]


def butakan(x, r, e, n):
    return x * pow(r, e, n) % n


def buka(s_buta, r, n):
    return s_buta * pow(r, -1, n) % n


def kecil():
    n, e, d, x, r = 33, 3, 7, 5, 2
    b = butakan(x, r, e, n)
    s_buta = pow(b, d, n)
    s = buka(s_buta, r, n)
    print(f"n={n} e={e} d={d}, token {x}, faktor pembuta {r}")
    print(f"penerbit melihat {b} dan mengirim {s_buta}")
    print(f"tanda tangan {s}, diperiksa menjadi {pow(s, e, n)}")
    print(f"\nToken yang mungkin di balik angka {b}:")
    for x in (2, 4, 5, 8, 10):
        r = pow(b * pow(x, -1, n), d, n)
        print(f"  token {x:>2} dengan faktor {r:>2} "
              f"menghasilkan {butakan(x, r, e, n)}")


class Penerbit:
    def __init__(self):
        k = rsa.generate_private_key(65537, 2048)
        umum = k.public_key().public_numbers()
        self.n, self.e = umum.n, umum.e
        self._d = k.private_numbers().d
        self.sudah, self.catatan = set(), []

    def tanda_tangani(self, nama, nilai):
        if nama in self.sudah:
            return None
        self.sudah.add(nama)
        self.catatan.append(nilai)
        return pow(nilai, self._d, self.n)


class Kotak:
    def __init__(self, n, e):
        self.n, self.e, self.terpakai = n, e, set()

    def terima(self, x, s):
        if pow(s, self.e, self.n) != x:
            return "DITOLAK: tanda tangan salah"
        if x in self.terpakai:
            return "DITOLAK: token sudah dipakai"
        self.terpakai.add(x)
        return "diterima"


def putaran(buta):
    p = Penerbit()
    kotak, setor = Kotak(p.n, p.e), []
    for nama in MAHASISWA:
        acak = secrets.token_bytes(32)
        x = int.from_bytes(hashlib.sha256(acak).digest(), "big")
        r = secrets.randbelow(p.n - 2) + 2 if buta else 1
        s = p.tanda_tangani(nama, butakan(x, r, p.e, p.n))
        setor.append((x, buka(s, r, p.n)))
    secrets.SystemRandom().shuffle(setor)
    hasil = [kotak.terima(x, s) for x, s in setor]
    tertaut = sum(x in p.catatan for x, _ in setor)
    print(f"{'buta' if buta else 'biasa':<6}"
          f"sah {hasil.count('diterima')} dari 5, "
          f"tertaut {tertaut} dari 5")
    return p, kotak, setor


def token():
    putaran(buta=False)
    p, kotak, setor = putaran(buta=True)
    x, s = setor[0]
    print("\ntoken pertama dipakai lagi :", kotak.terima(x, s))
    print("token karangan             :", kotak.terima(x + 1, s))
    lagi = p.tanda_tangani("M1", x)
    print("M1 meminta token kedua     :",
          "DITOLAK penerbit" if lagi is None else "diberi")


def amplop(ulang=200_000, untung=2_000_000 - 1):
    r = random.Random(13)
    print("amplop  hitungan  simulasi  hukuman impas")
    for n in (10, 100, 1000):
        # Amplop curang ada di satu tempat; bank menyisakan satu.
        lolos = sum(r.randrange(n) == 0 for _ in range(ulang))
        impas = f"{untung / (n - 1):,.0f}".replace(",", ".")
        print(f"{n:>6}{1 / n:>10.4f}{lolos / ulang:>10.4f}"
              f"{impas:>15}")


if __name__ == "__main__":
    pilihan = {"kecil": kecil, "token": token, "amplop": amplop}
    if len(sys.argv) != 2 or sys.argv[1] not in pilihan:
        sys.exit("Pakai: python3 buta.py kecil|token|amplop")
    pilihan[sys.argv[1]]()
