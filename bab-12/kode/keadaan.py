"""Memeriksa pernyataan keadaan ponsel rekaan.

Pada ponsel sungguhan, kunci penanda tangan dijaga perangkat keras.
Di sini kunci itu hanya peubah di memori dan hilang setelah selesai.
"""
import json
import secrets

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

TAMBALAN_MINIMUM = "2026-10"
CARA = ec.ECDSA(hashes.SHA256())


class Ponsel:
    def __init__(self, nama, tambalan, terkunci=True):
        self.kunci = ec.generate_private_key(ec.SECP256R1())
        self.isi = {"ponsel": nama, "tambalan": tambalan,
                    "pemuat_awal_terkunci": terkunci}

    def nyatakan(self, nonce):
        data = json.dumps({**self.isi, "nonce": nonce}).encode()
        return data, self.kunci.sign(data, CARA)


def periksa(kunci_publik, data, tanda, nonce):
    try:
        kunci_publik.verify(tanda, data, CARA)
    except InvalidSignature:
        return "TOLAK: tanda tangan salah"
    isi = json.loads(data)
    if isi["nonce"] != nonce:
        return "TOLAK: pernyataan lama"
    if not isi["pemuat_awal_terkunci"]:
        return "TOLAK: pemuat awal terbuka"
    if isi["tambalan"] < TAMBALAN_MINIMUM:
        return "TOLAK: tambalan usang"
    return "IZINKAN"


def nonce_baru():
    return secrets.token_hex(8)


a = Ponsel("ponsel-11", "2026-12")
b = Ponsel("ponsel-12", "2026-03")
c = Ponsel("ponsel-13", "2026-12", terkunci=False)

n = nonce_baru()
data, tanda = a.nyatakan(n)
publik = a.kunci.public_key()
print("ponsel-11, asli        ", periksa(publik, data, tanda, n))
ubah = data.replace(b"2026-12", b"2027-01")
print("ponsel-11, isi diubah  ", periksa(publik, ubah, tanda, n))
n2 = nonce_baru()
print("ponsel-11, diputar lagi", periksa(publik, data, tanda, n2))
for p in (b, c):
    n = nonce_baru()
    hasil = periksa(p.kunci.public_key(), *p.nyatakan(n), n)
    print(f"{p.isi['ponsel']}, asli        ", hasil)
