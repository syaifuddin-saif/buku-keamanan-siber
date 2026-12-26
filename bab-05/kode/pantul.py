"""Serangan refleksi terhadap server.py di komputer sendiri.

Program ini tidak membaca bersama.key.
"""
import os
import socket

from protokol import ALAMAT, kirim, terima


def buka(tantangan):
    s = socket.create_connection(ALAMAT, timeout=5)
    f = s.makefile("rw", encoding="ascii")
    kirim(f, tantangan)
    ns, jawaban = terima(f)
    return s, f, ns, jawaban


# Sesi 1: server memberi tantangan yang tidak dapat kita jawab.
s1, f1, ns1, _ = buka(os.urandom(16).hex())
print("Sesi 1, tantangan server :", ns1)
# Sesi 2: tantangan itu dipantulkan agar dijawab server sendiri.
s2, f2, _, pinjaman = buka(ns1)
print("Sesi 2, jawaban server   :", pinjaman[:32] + "...")
s2.close()
# Kembali ke sesi 1 dengan jawaban pinjaman.
kirim(f1, pinjaman)
print("Sesi 1, keputusan server :", *terima(f1))
s1.close()
