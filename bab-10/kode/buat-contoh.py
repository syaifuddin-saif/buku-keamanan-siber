"""Membuat enam surel rekaan dan rekaman DNS-nya, tanpa mengirimnya."""
import base64
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from dkim_mini import tandatangani

ZONA = {
    "labmitra.example": "v=spf1 ip4:198.51.100.25 -all",
    "pantul.labmitra.example": "v=spf1 ip4:198.51.100.25 -all",
    "_dmarc.labmitra.example": "v=DMARC1; p=quarantine",
    "surat-cepat.example": "v=spf1 ip4:198.51.100.200 -all",
    "labmltra.example": "v=spf1 ip4:198.51.100.210 -all",
    "_dmarc.labmltra.example": "v=DMARC1; p=reject",
    "milis.example": "v=spf1 ip4:198.51.100.61 -all",
    "alumni.example": "v=spf1 ip4:198.51.100.60 -all",
    "kampus.example": "v=spf1 ip4:192.0.2.25 -all",
    "_dmarc.kampus.example": "v=DMARC1; p=none",
}


def kunci_baru(domain):
    """Kunci privat hanya ada di memori; hanya kunci publik disimpan."""
    kunci = rsa.generate_private_key(public_exponent=65537,
                                     key_size=2048)
    publik = kunci.public_key().public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo)
    p = base64.b64encode(publik).decode()
    ZONA[f"s1._domainkey.{domain}"] = f"v=DKIM1; k=rsa; p={p}"
    return kunci


def surel(dari, perihal, isi):
    return (f"From: {dari}\r\nTo: keuangan@kampus.example\r\n"
            f"Subject: {perihal}\r\n"
            "Date: Tue, 13 Oct 2026 08:40:00 +0700\r\n\r\n"
            f"(Surel rekaan.) {isi}\r\n")


def main():
    asli, mirip = map(kunci_baru, ("labmitra.example",
                                   "labmltra.example"))
    sah = tandatangani(
        surel("tagihan@labmitra.example", "Tagihan Oktober",
              "Tagihan terlampir pada portal."),
        "labmitra.example", "s1", asli)
    contoh = [
        ("sah", "198.51.100.25", "pantul@pantul.labmitra.example", sah),
        ("palsu", "198.51.100.200", "kirim@surat-cepat.example",
         surel("tagihan@labmitra.example", "Rekening baru",
               "Rekening kami berubah.")),
        ("terusan", "198.51.100.60", "pantul@pantul.labmitra.example",
         sah),
        ("milis", "198.51.100.61", "pantul@milis.example",
         sah + "-- \r\nDikirim lewat milis pengadaan\r\n"),
        ("mirip", "198.51.100.210", "pantul@labmltra.example",
         tandatangani(surel("tagihan@labmltra.example",
                            "Pembaruan rekening pembayaran",
                            "Rekening kami berubah."),
                      "labmltra.example", "s1", mirip)),
        ("pantau", "198.51.100.200", "kirim@surat-cepat.example",
         surel("rektorat@kampus.example", "Undangan",
               "Mohon hadir besok.")),
    ]
    folder = Path("contoh")
    folder.mkdir(exist_ok=True)
    sesi = []
    for nama, ip, amplop, teks in contoh:
        (folder / f"{nama}.eml").write_bytes(teks.encode())
        sesi.append({"nama": nama, "ip": ip, "amplop": amplop})
    Path("sesi.json").write_text(json.dumps(sesi, indent=1) + "\n")
    Path("zona.json").write_text(json.dumps(ZONA, indent=1) + "\n")
    print(f"{len(sesi)} surel di folder contoh, "
          f"{len(ZONA)} rekaman di zona.json")


main()
