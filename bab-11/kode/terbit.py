"""Menerbitkan token rekaan. Kunci privatnya hanya ada di memori."""
import os
import time

import jwt
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric import ec

os.makedirs("kerja", exist_ok=True)
kunci = ec.generate_private_key(ec.SECP256R1())
with open("kerja/publik.pem", "wb") as f:
    f.write(kunci.public_key().public_bytes(
        s.Encoding.PEM, s.PublicFormat.SubjectPublicKeyInfo))
kini = int(time.time())


def terbit(berkas, nama, perangkat, untuk="kampus", umur=3600):
    isi = {"iss": "masuk.example", "sub": nama, "aud": untuk,
           "exp": kini + umur, "perangkat": perangkat}
    with open(f"kerja/{berkas}.token", "w") as f:
        f.write(jwt.encode(isi, kunci, algorithm="ES256"))


terbit("hendra", "hendra", "laptop-07")
terbit("wulan", "wulan", "laptop-12")
terbit("usang", "hendra", "laptop-31")
terbit("lain", "hendra", "laptop-07", untuk="toko")
terbit("lama", "hendra", "laptop-07", umur=-60)
print("5 token dan 1 kunci publik tersimpan di folder kerja")
