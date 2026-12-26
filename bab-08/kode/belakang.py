"""Server belakang rekaan: situs umum dan halaman pengelolaan."""
from http.server import BaseHTTPRequestHandler, HTTPServer


class Situs(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/admin/"):
            isi = "Halaman pengelolaan rekaan\n"
        else:
            isi = "Situs kampus rekaan\n"
        asal = self.headers.get("X-Forwarded-For", "tidak ada")
        isi += f"X-Forwarded-For: {asal}\n"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(isi.encode())

    def log_message(self, *_):
        pass


HTTPServer(("127.0.0.1", 8089), Situs).serve_forever()
