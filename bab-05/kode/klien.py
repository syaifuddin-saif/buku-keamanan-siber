"""Klien sah yang memegang kunci bersama.

python3 klien.py lemah
python3 klien.py kuat
"""
import hmac
import os
import socket
import sys

from protokol import ALAMAT, JAWAB, baca_kunci, kirim, terima

if len(sys.argv) != 2 or sys.argv[1] not in JAWAB:
    sys.exit(__doc__)
jawab, kunci = JAWAB[sys.argv[1]], baca_kunci()
with socket.create_connection(ALAMAT, timeout=5) as s:
    f = s.makefile("rw", encoding="ascii")
    nk = os.urandom(16)
    kirim(f, nk.hex())
    ns, tag_server = terima(f)
    ns = bytes.fromhex(ns)
    if not hmac.compare_digest(
            tag_server, jawab(kunci, b"server", nk, ns)):
        sys.exit("Server tidak terbukti: sambungan diputus")
    print("Server terbukti memegang kunci")
    kirim(f, jawab(kunci, b"klien", nk, ns))
    print("Klien:", *terima(f))
