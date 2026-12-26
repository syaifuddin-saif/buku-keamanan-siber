"""HMAC-SHA-256 untuk sebuah berkas.

python3 segel.py buat KUNCI BERKAS TAG
python3 segel.py periksa KUNCI BERKAS TAG
"""
import hashlib
import hmac
import sys


def baca(nama):
    with open(nama, "rb") as f:
        return f.read()


if len(sys.argv) != 5 or sys.argv[1] not in ("buat", "periksa"):
    sys.exit(__doc__)
kunci = bytes.fromhex(baca(sys.argv[2]).decode())
tag = hmac.new(kunci, baca(sys.argv[3]), hashlib.sha256).digest()

if sys.argv[1] == "buat":
    with open(sys.argv[4], "wb") as f:
        f.write(tag)
elif hmac.compare_digest(tag, baca(sys.argv[4])):
    print("Tag cocok: berkas boleh didekripsi")
else:
    sys.exit("Tag TIDAK cocok: berkas ditolak")
