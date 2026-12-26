# Detektor peraga untuk Praktik 9.3, dijalankan oleh ips.sh.
# Pakai: python3 detektor.py ATURAN amati|blokir
import json
import socket
import subprocess
import sys
from collections import Counter

if [n for _, n in socket.if_nameindex()] != ["lo"]:
    sys.exit("DITOLAK: jalankan lewat ips.sh")
aturan = json.load(open(sys.argv[1]))
hitung = Counter()
for baris in open("kejadian.log"):
    jenis, ip = baris.split()
    if jenis in aturan["pemicu"]:
        hitung[ip] += 1
for ip, n in sorted(hitung.items()):
    if n < aturan["ambang"]:
        print(f"  {ip}: {n} kejadian, di bawah ambang")
    elif ip in aturan["kecuali"]:
        print(f"  {ip}: {n} kejadian, dikecualikan; laporkan")
    elif sys.argv[2] == "amati":
        print(f"  {ip}: {n} kejadian, AKAN diblokir")
    else:
        unsur = "{ %s timeout %ds }" % (ip, aturan["detik"])
        subprocess.run(["nft", "add", "element", "inet", "jaga",
                        "tolak", unsur], check=True)
        print(f"  {ip}: {n} kejadian, DIBLOKIR {aturan['detik']} dt")
