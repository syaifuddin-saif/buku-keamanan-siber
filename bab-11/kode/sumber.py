"""Layanan di belakang titik penegakan. Mencetak nama yang diterima."""
from http.server import BaseHTTPRequestHandler, HTTPServer


class Sumber(BaseHTTPRequestHandler):
    def do_GET(self):
        nama = self.headers.get("X-Pengguna", "tanpa nama")
        isi = f"{self.path} dibuka untuk {nama}\n".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def log_message(self, *_):
        pass


HTTPServer(("127.0.0.1", 8184), Sumber).serve_forever()
