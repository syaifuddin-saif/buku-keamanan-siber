"""Server percobaan di ruang nama Praktik 11.2."""
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

if os.environ.get("RUANG") != "bab11":
    sys.exit("DITOLAK: jalankan lewat tiga-lapis.sh")


class Layanan(BaseHTTPRequestHandler):
    def do_GET(self):
        isi = b"rekaan\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *_):
        pass


HTTPServer(("0.0.0.0", 8080), Layanan).serve_forever()
