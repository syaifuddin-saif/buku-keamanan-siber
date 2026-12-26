"""Pemeriksa SPF, DKIM, dan DMARC sebagai alat peraga.

Yang tidak diterapkan: mekanisme SPF selain ip4 dan all, hasil
temperror, tag psd, sp, np, dan t, keselarasan ketat, dan pelaporan.
"""
import ipaddress
import json
import sys
from email.parser import HeaderParser
from email.utils import parseaddr
from pathlib import Path

import dns.exception
import dns.resolver

import dkim_mini

tanya = dns.resolver.Resolver(configure=False)
tanya.nameservers, tanya.port = ["127.0.0.1"], 5310
tanya.lifetime = 2


def ambil_txt(nama):
    try:
        jawab = tanya.resolve(nama, "TXT")
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        return None
    return b"".join(jawab[0].strings).decode()


def spf(ip, domain):
    rekaman = ambil_txt(domain)
    if not rekaman or not rekaman.startswith("v=spf1"):
        return "none"
    for m in rekaman.split()[1:]:
        if m.startswith("ip4:"):
            if ipaddress.ip_address(ip) in ipaddress.ip_network(m[4:]):
                return "pass"
        elif m.endswith("all"):
            return {"-": "fail", "~": "softfail",
                    "?": "neutral"}.get(m[0], "pass")
    return "neutral"


def induk(domain):
    """Penelusuran pohon DNS: rekaman pada nama yang paling pendek."""
    hasil, label = (domain, None), domain.split(".")
    while label:
        nama = ".".join(label)
        rekaman = ambil_txt(f"_dmarc.{nama}")
        if rekaman and rekaman.startswith("v=DMARC1"):
            hasil = (nama, rekaman)
        label = label[1:]
    return hasil


def dmarc(dari, sah):
    """sah: domain yang lolos SPF atau DKIM."""
    organisasi, rekaman = induk(dari)
    if rekaman is None:
        return "none", "-"
    kebijakan = dkim_mini.tag(rekaman).get("p", "none")
    if any(induk(d)[0] == organisasi for d in sah):
        return "pass", kebijakan
    return "fail", kebijakan


def main():
    tabel = [f"{'surel':9}{'SPF':7}{'DKIM':7}{'DMARC':7}"
             f"{'kebijakan':12}permintaan pemilik domain"]
    for s in json.load(open("sesi.json")):
        teks = Path("contoh", s["nama"] + ".eml").read_bytes().decode()
        kepala = HeaderParser().parsestr(teks.replace("\r\n", "\n"))
        dari = parseaddr(kepala["From"])[1].rpartition("@")[2]
        amplop = s["amplop"].rpartition("@")[2]
        hasil_spf = spf(s["ip"], amplop)
        hasil_dkim, d = dkim_mini.periksa(teks, ambil_txt)
        sah = [x for x, h in ((amplop, hasil_spf), (d, hasil_dkim))
               if h == "pass"]
        hasil, kebijakan = dmarc(dari, sah)
        minta = "-" if hasil != "fail" else {
            "none": "tidak ada", "quarantine": "anggap mencurigakan",
            "reject": "tolak"}[kebijakan]
        tabel.append(f"{s['nama']:9}{hasil_spf:7}{hasil_dkim:7}"
                     f"{hasil:7}{kebijakan:12}{minta}")
    print("\n".join(tabel))


try:
    main()
except FileNotFoundError as e:
    sys.exit(f"{e.filename} belum ada. Jalankan buat-contoh.py dahulu")
except (dns.resolver.NoNameservers, dns.exception.Timeout):
    sys.exit("Server DNS tidak menjawab. Jalankan dns-lokal.py dahulu")
