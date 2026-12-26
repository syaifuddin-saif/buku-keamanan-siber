"""Mengirim satu paket ACK yang tidak didahului koneksi apa pun.

Program hanya berjalan di zona luar buatan zona.sh.
"""
import socket
import sys

if {nama for _, nama in socket.if_nameindex()} != {"lo", "luar-s"}:
    sys.exit("DITOLAK: jalankan lewat zona.sh")

from scapy.all import IP, TCP, sr1  # noqa: E402

paket = IP(src="198.51.100.2", dst="203.0.113.50") / TCP(
    sport=80, dport=5432, flags="A", seq=1, ack=1)
jawab = sr1(paket, timeout=2, verbose=0)
print("ACK tak diundang ke 203.0.113.50 port 5432:", end=" ")
if jawab is None:
    print("tidak ada jawaban")
else:
    print("dijawab dengan penanda", jawab[TCP].flags)
