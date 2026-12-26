"""Server DNS peraga di loopback. Hanya menjawab isi zona.json."""
import json
import socket
import sys

import dns.flags
import dns.message
import dns.rcode
import dns.rdatatype
import dns.rrset

ALAMAT = ("127.0.0.1", 5310)


def rekaman_txt(teks):
    """Satu untai TXT paling panjang 255 byte, jadi teks dipotong."""
    return " ".join(f'"{teks[i:i + 250]}"'
                    for i in range(0, len(teks), 250))


def main():
    try:
        zona = json.load(open("zona.json"))
    except FileNotFoundError:
        sys.exit("zona.json belum ada. Jalankan buat-contoh.py dahulu")
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind(ALAMAT)
    except OSError:
        sys.exit("Port 5310 sudah dipakai. Server lama masih berjalan?")
    print("Menjawab di 127.0.0.1 port 5310", flush=True)
    while True:
        data, asal = s.recvfrom(4096)
        tanya = dns.message.from_wire(data)
        jawab = dns.message.make_response(tanya)
        jawab.flags |= dns.flags.AA
        q = tanya.question[0]
        nama = q.name.to_text(omit_final_dot=True).lower()
        if nama not in zona:
            jawab.set_rcode(dns.rcode.NXDOMAIN)
        elif q.rdtype == dns.rdatatype.TXT:
            jawab.answer.append(dns.rrset.from_text(
                q.name, 60, "IN", "TXT", rekaman_txt(zona[nama])))
        s.sendto(jawab.to_wire(), asal)


try:
    main()
except KeyboardInterrupt:
    print("\nServer dihentikan")
