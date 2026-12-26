"""Menggeser tebakan kata pada hasil XOR dua ciphertext.

python3 tebak.py BERKAS "tebakan"
"""
import sys

from xor import baca, xor

BIASA = set(b"abcdefghijklmnopqrstuvwxyz"
            b"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,")

if len(sys.argv) != 3:
    sys.exit(__doc__)
gabung = baca(sys.argv[1])
tebakan = sys.argv[2].encode()

for i in range(len(gabung) - len(tebakan) + 1):
    potong = gabung[i:i + len(tebakan)]
    hasil = xor(potong, tebakan)
    if all(b in BIASA for b in hasil):
        print(f"posisi {i:2}: {hasil.decode()!r}")
