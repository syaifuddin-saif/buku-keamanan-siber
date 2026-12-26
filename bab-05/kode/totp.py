"""Kode sekali pakai berbasis waktu (TOTP, RFC 6238). Untuk belajar.

python3 totp.py uji            mencocokkan nilai uji RFC 6238
python3 totp.py kode DETIK     kode untuk satu waktu Unix
"""
import hashlib
import hmac
import sys

# Rahasia uji yang diterbitkan RFC 6238. Jangan dipakai di tempat lain.
RAHASIA = b"12345678901234567890"
UJI = {
    59: "94287082",
    1111111109: "07081804",
    1111111111: "14050471",
    1234567890: "89005924",
    2000000000: "69279037",
    20000000000: "65353130",
}


def totp(rahasia, detik, digit=8, langkah=30):
    pencacah = (detik // langkah).to_bytes(8, "big")
    h = hmac.new(rahasia, pencacah, hashlib.sha1).digest()
    awal = h[-1] & 0x0F
    angka = int.from_bytes(h[awal:awal + 4], "big") & 0x7FFFFFFF
    return str(angka % 10**digit).zfill(digit)


if __name__ == "__main__":
    if sys.argv[1:] == ["uji"]:
        for detik, harapan in UJI.items():
            kode = totp(RAHASIA, detik)
            ket = "cocok" if kode == harapan else "BERBEDA"
            print(f"{detik:>11}  {kode}  {ket}")
    elif len(sys.argv) == 3 and sys.argv[1] == "kode":
        print(totp(RAHASIA, int(sys.argv[2])))
    else:
        sys.exit(__doc__)
