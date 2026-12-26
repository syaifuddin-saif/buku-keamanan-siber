"""Meniru gagasan angka pembanding; bukan implementasi Bluetooth.

Yang dihilangkan: radio, komitmen nilai acak, dan kunci turunan.
"""
import hashlib
import secrets
import sys

from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric import ec


def pasangan_kunci():
    k = ec.generate_private_key(ec.SECP256R1())
    b = k.public_key().public_bytes(
        s.Encoding.X962, s.PublicFormat.CompressedPoint)
    return k, b


def angka(publik_a, publik_b, acak_a, acak_b):
    """Enam digit yang bergantung pada kunci yang DITERIMA."""
    h = hashlib.sha256(publik_a + publik_b + acak_a + acak_b)
    return int.from_bytes(h.digest()[-4:], "big") % 10**6


def pasang(ada_penyela):
    ponsel, pub_ponsel = pasangan_kunci()
    kunci_pintu, pub_pintu = pasangan_kunci()
    acak = secrets.token_bytes(16), secrets.token_bytes(16)
    dilihat_ponsel, dilihat_pintu = pub_pintu, pub_ponsel
    if ada_penyela:
        penyela, pub_penyela = pasangan_kunci()
        dilihat_ponsel = dilihat_pintu = pub_penyela
    di_ponsel = angka(pub_ponsel, dilihat_ponsel, *acak)
    di_pintu = angka(dilihat_pintu, pub_pintu, *acak)
    if ada_penyela:
        satu = ponsel.exchange(ec.ECDH(), penyela.public_key())
        dua = penyela.exchange(ec.ECDH(), ponsel.public_key())
        print("  penyela berbagi kunci dengan ponsel:",
              satu == dua)
    return di_ponsel, di_pintu


modus = sys.argv[1] if len(sys.argv) == 2 else ""
if modus == "pasang":
    for judul, ada in (("tanpa penyela", False), ("ada penyela", True)):
        print(judul)
        x, y = pasang(ada)
        print(f"  angka di ponsel {x:06d}, di kunci pintu {y:06d}")
        print("  tanpa pemeriksaan : diterima")
        print("  angka pembanding  :",
              "diterima" if x == y else "DITOLAK")
elif modus == "peluang":
    p = 1 / 10**6
    print("percobaan  peluang lolos paling sedikit sekali")
    for n in (1, 100, 10_000):
        print(f"{n:>9}  {1 - (1 - p) ** n:.6%}")
else:
    sys.exit("Pakai: python3 pasangan.py pasang|peluang")
