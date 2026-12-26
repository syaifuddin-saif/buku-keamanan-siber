"""XOR antarberkas. Hanya untuk belajar, bukan untuk data nyata.

python3 xor.py kunci BERKAS JUMLAH    membuat byte acak
python3 xor.py xor A B HASIL          menghitung A XOR B
"""
import os
import sys


def xor(a, b):
    if len(a) != len(b):
        sys.exit(f"Panjang berbeda: {len(a)} dan {len(b)} byte")
    return bytes(x ^ y for x, y in zip(a, b))


def baca(nama):
    with open(nama, "rb") as f:
        return f.read()


def tulis(nama, data):
    with open(nama, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "kunci":
        tulis(sys.argv[2], os.urandom(int(sys.argv[3])))
    elif len(sys.argv) == 5 and sys.argv[1] == "xor":
        tulis(sys.argv[4], xor(baca(sys.argv[2]), baca(sys.argv[3])))
    else:
        sys.exit(__doc__)
