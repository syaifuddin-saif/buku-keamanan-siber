"""Meng-XOR satu byte pada berkas tanpa memerlukan kunci.

python3 ubah.py MASUK KELUAR POSISI SELISIH
"""
import sys

if len(sys.argv) != 5:
    sys.exit(__doc__)
with open(sys.argv[1], "rb") as f:
    data = bytearray(f.read())
data[int(sys.argv[3])] ^= int(sys.argv[4], 16)
with open(sys.argv[2], "wb") as f:
    f.write(data)
