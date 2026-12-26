"""Meniru gagasan autentikasi seluler; bukan implementasi 3GPP.

Yang dihilangkan: radio, enkripsi, kunci turunan, dan pesan lain.
Semua kunci dibuat acak setiap kali program dijalankan.
"""
import hashlib
import hmac
import secrets

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

IDENTITAS = "001010000000001"  # nomor rekaan, 001-01 = jaringan uji


def bukti(kunci, *bagian):
    pesan = b"|".join(bagian)
    return hmac.new(kunci, pesan, hashlib.sha256).digest()[:8]


def samarkan(publik_operator):
    """Menyembunyikan identitas dengan kunci publik operator."""
    sekali = x25519.X25519PrivateKey.generate()
    kunci = hashlib.sha256(sekali.exchange(publik_operator)).digest()
    kotak = ChaCha20Poly1305(kunci)
    return kotak.encrypt(bytes(12), IDENTITAS.encode(), None).hex()


class Menara:
    def __init__(self, generasi, kunci, urut):
        self.generasi, self.kunci, self.urut = generasi, kunci, urut

    def tantang(self):
        acak, urut = secrets.token_bytes(16), str(self.urut).encode()
        return acak, urut, bukti(self.kunci, b"jaringan", acak, urut)


class Ponsel:
    def __init__(self, kunci, izin_2g):
        self.kunci, self.izin_2g, self.urut = kunci, izin_2g, 5

    def sambung(self, menara, operator):
        g = menara.generasi
        if g == 2 and not self.izin_2g:
            return "tidak dikirim", "TOLAK: 2G dimatikan"
        kirim = samarkan(operator)[:12] + "..." if g == 5 else IDENTITAS
        acak, urut, tanda = menara.tantang()
        if g == 2:
            return kirim, "TERSAMBUNG: menara tidak diperiksa"
        harap = bukti(self.kunci, b"jaringan", acak, urut)
        if not hmac.compare_digest(tanda, harap):
            return kirim, "TOLAK: bukti jaringan salah"
        if int(urut) <= self.urut:
            return kirim, "TOLAK: tantangan lama"
        self.urut = int(urut)
        return kirim, "TERSAMBUNG: menara terbukti sah"


sah, asing = secrets.token_bytes(16), secrets.token_bytes(16)
operator = x25519.X25519PrivateKey.generate().public_key()
ponsel = Ponsel(sah, izin_2g=True)
aman = Ponsel(sah, izin_2g=False)
UJI = [
    ("4G sah", ponsel, Menara(4, sah, 6)),
    ("4G palsu", ponsel, Menara(4, asing, 9)),
    ("4G, tantangan lama", ponsel, Menara(4, sah, 6)),
    ("5G palsu", ponsel, Menara(5, asing, 9)),
    ("2G palsu, 2G aktif", ponsel, Menara(2, asing, 9)),
    ("2G palsu, 2G mati", aman, Menara(2, asing, 9)),
]
print(f"{'menara':<20}{'identitas terkirim':<20}hasil")
for nama, p, m in UJI:
    kirim, hasil = p.sambung(m, operator)
    print(f"{nama:<20}{kirim:<20}{hasil}")
