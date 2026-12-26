"""Server rekaan untuk Praktik 10.4: melayani GET dan menerima POST."""
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

if os.environ.get("RUANG") != "bab10":
    sys.exit("DITOLAK: jalankan lewat pemasok.sh")


class Layanan(BaseHTTPRequestHandler):
    def do_GET(self):
        self.jawab(b"rekaan\n")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.rfile.read(n)
        self.jawab(f"menerima {n} byte\n".encode())

    def jawab(self, isi):
        self.send_response(200)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *_):
        pass


HTTPServer(("0.0.0.0", 8080), Layanan).serve_forever()
