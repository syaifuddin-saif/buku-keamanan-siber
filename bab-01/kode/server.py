import http.server, ssl, sys

class Penangan(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        panjang = int(self.headers.get("Content-Length", 0))
        self.rfile.read(panjang)          # baca lalu abaikan isinya
        jawaban = b"diterima\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(jawaban)))
        self.end_headers()
        self.wfile.write(jawaban)

port = int(sys.argv[1])
server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Penangan)
if len(sys.argv) > 2:           # argumen kedua mengaktifkan TLS
    konteks = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    konteks.load_cert_chain("cert.pem", "key.pem")
    server.socket = konteks.wrap_socket(server.socket, server_side=True)
server.serve_forever()
