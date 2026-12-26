"""Membungkus pesan dengan tiga lapisan enkripsi, di memori saja.

Ini alat peraga, bukan implementasi Tor. Pembentukan sirkuit,
pemilihan simpul, dan autentikasi simpul tidak ada di sini.
"""
import os
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import (
    Cipher, algorithms, modes)
from cryptography.hazmat.primitives.ciphers.aead import (
    ChaCha20Poly1305)

JALUR = ["masuk", "tengah", "keluar"]
PESAN = b"evaluasi.example|nilai=4"
UKURAN_SEL = 512


def bungkus(kunci, pesan):
    nonce = os.urandom(12)
    sandi = ChaCha20Poly1305(kunci)
    return nonce + sandi.encrypt(nonce, pesan, None)


def buka(kunci, paket):
    sandi = ChaCha20Poly1305(kunci)
    return sandi.decrypt(paket[:12], paket[12:], None)


def amplop(kunci):
    paket = bungkus(kunci["keluar"], PESAN)
    paket = bungkus(kunci["tengah"], b"keluar|" + paket)
    paket = bungkus(kunci["masuk"], b"tengah|" + paket)
    try:
        buka(kunci["tengah"], paket)
    except InvalidTag:
        print("Simpul tengah mencoba lapisan luar: InvalidTag\n")
    asal = "klien"
    for nama in JALUR:
        terima = len(paket)
        ke, paket = buka(kunci[nama], paket).split(b"|", 1)
        isi = paket.decode() if nama == "keluar" else "tersandi"
        print(f"{nama:<7} menerima {terima:>3} byte dari {asal:<7}"
              f"ke {ke.decode():<17}isi {isi}")
        asal = nama


def lapisi(kunci, nonce, sel):
    c = Cipher(algorithms.AES(kunci), modes.CTR(nonce)).encryptor()
    return c.update(sel)


def sel_tetap(kunci):
    """Seperti sel: ukurannya sama di setiap simpul."""
    nonce = {n: os.urandom(16) for n in JALUR}
    sel = len(PESAN).to_bytes(2, "big") + PESAN
    sel += os.urandom(UKURAN_SEL - len(sel))
    for nama in reversed(JALUR):
        sel = lapisi(kunci[nama], nonce[nama], sel)
    for nama in JALUR:
        terima = len(sel)
        sel = lapisi(kunci[nama], nonce[nama], sel)
        terbaca = "terbaca" if PESAN in sel else "acak"
        print(f"{nama:<7} menerima {terima} byte, "
              f"meneruskan {len(sel)} byte, isi {terbaca}")


if __name__ == "__main__":
    kunci = {n: os.urandom(32) for n in JALUR}
    modus = sys.argv[1] if len(sys.argv) == 2 else ""
    if modus == "amplop":
        amplop(kunci)
    elif modus == "sel":
        sel_tetap(kunci)
    else:
        sys.exit("Pakai: python3 lapis.py amplop|sel")
