"""Bagian kecil DKIM (RFC 6376): rsa-sha256 dan relaxed/relaxed saja.

Alat peraga. Tidak menerapkan tag l=, t=, x=, i=, dan ed25519-sha256.
"""
import base64
import hashlib
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def pisah(surel):
    """Memisahkan kepala menjadi pasangan (nama, nilai) dan isi."""
    kepala, _, isi = surel.partition("\r\n\r\n")
    baris = re.split(r"\r\n(?![ \t])", kepala)
    return [tuple(b.split(":", 1)) for b in baris], isi


def rapikan(nama, nilai):
    nilai = re.sub(r"[ \t]+", " ", nilai.replace("\r\n", ""))
    return f"{nama.lower().strip()}:{nilai.strip()}"


def hash_isi(isi):
    baris = [re.sub(r"[ \t]+", " ", b).rstrip(" ")
             for b in isi.split("\r\n")]
    while baris and not baris[-1]:
        baris.pop()
    rapi = "".join(b + "\r\n" for b in baris)
    return base64.b64encode(hashlib.sha256(rapi.encode()).digest())


def bahan(kepala, daftar, tanda):
    """Menyusun data yang ditandatangani; b= dikosongkan."""
    sisa, hasil = list(kepala), []
    for nama in daftar.split(":"):
        for i in range(len(sisa) - 1, -1, -1):
            if sisa[i][0].lower().strip() == nama.strip().lower():
                hasil.append(rapikan(*sisa.pop(i)))
                break
    kosong = re.sub(r"(\bb=)[^;]*$", r"\1", tanda)
    hasil.append(rapikan("DKIM-Signature", kosong))
    return "\r\n".join(hasil).encode()


def tandatangani(surel, d, s, kunci):
    kepala, isi = pisah(surel)
    h = "from:to:subject:date"
    tanda = (f" v=1; a=rsa-sha256; c=relaxed/relaxed; d={d}; s={s};\r\n"
             f" h={h}; bh={hash_isi(isi).decode()};\r\n b=")
    b = kunci.sign(bahan(kepala, h, tanda), padding.PKCS1v15(),
                   hashes.SHA256())
    b = base64.b64encode(b).decode()
    b = "\r\n ".join(b[i:i + 68] for i in range(0, len(b), 68))
    return f"DKIM-Signature:{tanda}{b}\r\n{surel}"


def tag(teks):
    """Membaca bentuk "nama=nilai; nama=nilai" menjadi kamus."""
    pasangan = (t.split("=", 1) for t in teks.split(";") if "=" in t)
    return {k.strip(): re.sub(r"\s+", "", v) for k, v in pasangan}


def periksa(surel, ambil_txt):
    """Mengembalikan (hasil, domain penanda tangan)."""
    kepala, isi = pisah(surel)
    tanda = next((v for n, v in kepala
                  if n.lower() == "dkim-signature"), None)
    if tanda is None:
        return "none", ""
    t = tag(tanda)
    rekaman = ambil_txt(f"{t['s']}._domainkey.{t['d']}")
    if not rekaman:
        return "permerror", t["d"]
    if t["bh"].encode() != hash_isi(isi):
        return "fail", t["d"]
    kunci = serialization.load_der_public_key(
        base64.b64decode(tag(rekaman)["p"]))
    try:
        kunci.verify(base64.b64decode(t["b"]),
                     bahan(kepala, t["h"], tanda),
                     padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature:
        return "fail", t["d"]
    return "pass", t["d"]
