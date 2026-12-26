"""Titik keputusan peraga. Setiap permintaan dinilai dari awal."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

import jwt

PORT = int(sys.argv[1])
with open("kerja/publik.pem") as f:
    KUNCI = f.read()


def baca(nama):
    with open(nama) as f:
        return json.load(f)


def putuskan(token, jalur):
    """Mengembalikan (nama, alasan); alasan 'izin' berarti boleh."""
    try:
        isi = jwt.decode(
            token, KUNCI, algorithms=["ES256"], audience="kampus",
            issuer="masuk.example",
            options={"require": ["exp", "aud", "iss", "sub"]})
    except jwt.PyJWTError as e:
        return "-", type(e).__name__
    nama = isi["sub"]
    if baca("perangkat.json").get(isi.get("perangkat")) != "patuh":
        return nama, "perangkat tidak patuh"
    aturan = baca("kebijakan.json")
    peran = set(aturan["pengguna"].get(nama, []))
    if not peran & set(aturan["sumber"].get(jalur, [])):
        return nama, "peran tidak berhak"
    return nama, "izin"


class Titik(BaseHTTPRequestHandler):
    def do_GET(self):
        kepala = self.headers.get("Authorization", "")
        jalur = self.headers.get("X-Jalur", "")
        try:
            token = kepala.removeprefix("Bearer ")
            nama, alasan = putuskan(token, jalur)
        except (OSError, ValueError):
            nama, alasan = "-", "kebijakan tidak terbaca"
        self.send_response(204 if alasan == "izin" else 403)
        self.send_header("X-Pengguna", nama)
        self.end_headers()
        with open("kerja/keputusan.log", "a") as f:
            f.write(f"{PORT} {nama} {jalur} {alasan}\n")

    def log_message(self, *_):
        pass


HTTPServer(("127.0.0.1", PORT), Titik).serve_forever()
