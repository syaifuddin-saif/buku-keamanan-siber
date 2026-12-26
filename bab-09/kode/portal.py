# Portal rekaan untuk Praktik 9.3. Tidak memeriksa kata sandi:
# alamat /salah selalu ditolak, alamat lain selalu dilayani.
# Setiap penolakan ditulis ke kejadian.log.
import socket
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

if [n for _, n in socket.if_nameindex()] != ["lo"]:
    sys.exit("DITOLAK: jalankan lewat ips.sh")


class Portal(BaseHTTPRequestHandler):
    def do_GET(self):
        gagal = self.path == "/salah"
        if gagal:
            with open("kejadian.log", "a") as f:
                f.write(f"gagal {self.client_address[0]}\n")
        self.send_response(401 if gagal else 200)
        self.end_headers()

    def log_message(self, *_):
        pass


HTTPServer(("192.0.2.10", 8080), Portal).serve_forever()
