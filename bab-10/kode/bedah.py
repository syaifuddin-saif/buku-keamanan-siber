"""Membaca satu berkas .eml sebagai teks tanpa membuka tautannya."""
import sys
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from urllib.parse import urlsplit


def domain(alamat):
    return parseaddr(alamat)[1].rpartition("@")[2].lower()


class Tautan(HTMLParser):
    """Mengumpulkan pasangan teks yang terlihat dan tujuan tautannya."""

    def __init__(self):
        super().__init__()
        self.daftar, self.tujuan = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.tujuan, self.teks = dict(attrs).get("href", ""), ""

    def handle_data(self, data):
        if self.tujuan is not None:
            self.teks += data.strip()

    def handle_endtag(self, tag):
        if tag == "a" and self.tujuan is not None:
            self.daftar.append((self.teks, self.tujuan))
            self.tujuan = None


def main():
    if len(sys.argv) != 2:
        sys.exit("Pakai: python3 bedah.py BERKAS.eml")
    try:
        with open(sys.argv[1], "rb") as f:
            surel = BytesParser(policy=policy.default).parse(f)
    except FileNotFoundError:
        sys.exit(f"Berkas tidak ditemukan: {sys.argv[1]}")
    if not surel["From"]:
        sys.exit("Bukan berkas surel: baris From: tidak ada")

    amplop = domain(surel["Return-Path"] or "")
    dari = domain(surel["From"])
    balas = domain(surel["Reply-To"] or surel["From"])
    print("Nama tampilan :", parseaddr(surel["From"])[0])
    print("Amplop        :", amplop or "(tidak ada)")
    print("From:         :", dari)
    print("Reply-To:     :", balas)

    tanda = []
    if amplop != dari:
        tanda.append("domain amplop berbeda dari From:")
    if balas != dari:
        tanda.append("balasan menuju domain lain")
    if "@" in parseaddr(surel["From"])[0]:
        tanda.append("nama tampilan memuat alamat surel")
    baca = Tautan()
    isi = surel.get_body(preferencelist=("html",))
    baca.feed(isi.get_content() if isi else "")
    for teks, tujuan in baca.daftar:
        host = urlsplit(tujuan).hostname or ""
        print("Teks tautan   :", teks)
        print("Tujuan tautan :", host)
        lihat = urlsplit(teks).hostname
        if lihat and lihat != host:
            tanda.append("teks tautan berbeda dari tujuannya")
        if "xn--" in host:
            tanda.append("tujuan memakai aksara di luar ASCII")
    print("Perlu diperiksa:")
    for t in tanda or ["tidak ada tanda dari pemeriksaan ini"]:
        print("  -", t)


main()
