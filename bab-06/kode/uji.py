"""Menguji masuk.py dengan masukan yang benar, salah, dan acak."""
import random
import string

from masuk import AKUN, periksa

acak = random.Random(6)
HURUF = string.ascii_lowercase + string.digits + "- "
gagal = 0

for nama, sandi in AKUN.items():
    gagal += not periksa(nama, sandi)
    gagal += periksa(nama, sandi + "x")
    gagal += periksa("tidakada", sandi)
print("Uji biasa : 6 masukan")

JUMLAH = 200_000
for _ in range(JUMLAH):
    s = "".join(acak.choices(HURUF, k=acak.randint(1, 20)))
    gagal += periksa("tidakada", s)
print(f"Uji acak  : {JUMLAH} masukan")
print("LULUS" if gagal == 0 else f"GAGAL: {gagal}")
