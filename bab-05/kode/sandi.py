"""Membandingkan cara menyimpan kata sandi. Hanya untuk belajar.

python3 sandi.py simpan CARA AKUN HASIL    CARA: polos, salt, scrypt
python3 sandi.py masuk HASIL NAMA SANDI
python3 sandi.py tebak HASIL DAFTAR_KATA
python3 sandi.py ukur
"""
import hashlib
import hmac
import os
import sys
import time


def hitung(cara, sandi, salt):
    data = sandi.encode()
    if cara == "polos":
        return hashlib.sha256(data).digest()
    if cara == "salt":
        return hashlib.sha256(salt + data).digest()
    if cara == "scrypt":
        return hashlib.scrypt(data, salt=salt, n=2**14, r=8, p=5,
                              maxmem=2**26, dklen=32)
    sys.exit(f"Cara tidak dikenal: {cara}")


def baris(nama):
    with open(nama, encoding="utf-8") as f:
        return [b.rstrip("\n") for b in f if b.strip()]


def simpan(cara, akun, hasil):
    with open(hasil, "w", encoding="utf-8") as f:
        for b in baris(akun):
            nama, sandi = b.split(":", 1)
            salt = b"" if cara == "polos" else os.urandom(16)
            nilai = hitung(cara, sandi, salt)
            f.write(f"{nama}:{cara}:{salt.hex()}:{nilai.hex()}\n")


def masuk(hasil, nama, sandi):
    for b in baris(hasil):
        n, cara, salt, nilai = b.split(":")
        if n == nama:
            uji = hitung(cara, sandi, bytes.fromhex(salt))
            return hmac.compare_digest(uji, bytes.fromhex(nilai))
    return False


def tebak(hasil, daftar):
    """Meniru pencuri basis data yang menebak dari daftar pendek."""
    kata, simpanan, jumlah = baris(daftar), {}, 0
    hitung("polos", "pemanasan", b"")
    mulai = time.perf_counter()
    for b in baris(hasil):
        nama, cara, salt, nilai = b.split(":")
        temuan = "-"
        for k in kata:
            # Hasil dipakai ulang jika salt dan katanya sama.
            if (salt, k) not in simpanan:
                h = hitung(cara, k, bytes.fromhex(salt))
                simpanan[salt, k] = h.hex()
                jumlah += 1
            if simpanan[salt, k] == nilai:
                temuan = k
        print(f"{nama:8} {temuan}")
    lama = (time.perf_counter() - mulai) * 1000
    print(f"{jumlah} perhitungan, {lama:.2f} milidetik")


def ukur():
    ulang = {"polos": 100000, "salt": 100000, "scrypt": 20}
    for cara, n in ulang.items():
        mulai = time.perf_counter()
        for _ in range(n):
            hitung(cara, "rahasia123", b"0123456789abcdef")
        rata = (time.perf_counter() - mulai) / n
        print(f"{cara:7} {rata * 1000:10.5f} milidetik per tebakan")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == "simpan":
        simpan(*a[1:])
    elif len(a) == 4 and a[0] == "masuk":
        print("Diterima" if masuk(*a[1:]) else "Ditolak")
    elif len(a) == 3 and a[0] == "tebak":
        tebak(*a[1:])
    elif a == ["ukur"]:
        ukur()
    else:
        sys.exit(__doc__)
