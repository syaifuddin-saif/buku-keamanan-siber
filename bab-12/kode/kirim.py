"""Mengirim satu perintah ke perangkat gedung rekaan."""
import ipaddress
import os
import socket
import sys

if os.environ.get("RUANG") != "bab12":
    sys.exit("DITOLAK: jalankan lewat gedung.sh")
if len(sys.argv) < 3:
    sys.exit("Pakai: python3 kirim.py ALAMAT PERINTAH [NILAI]")
GEDUNG = ipaddress.ip_network("10.30.0.0/16")
try:
    tujuan = ipaddress.ip_address(sys.argv[1])
except ValueError:
    sys.exit("DITOLAK: alamat salah tulis")
if tujuan not in GEDUNG:
    sys.exit("DITOLAK: hanya untuk 10.30.0.0/16")
try:
    with socket.create_connection((str(tujuan), 5020), 1) as s:
        s.sendall(" ".join(sys.argv[2:]).encode("ascii") + b"\n")
        print(s.recv(64).decode().strip())
except OSError as e:
    print(f"buntu ({type(e).__name__})")
