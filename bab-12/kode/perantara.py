"""Perantara rekaan: hanya meneruskan BACA ke pengendali pompa."""
import os
import socket
import socketserver

if os.environ.get("RUANG") != "bab12":
    raise SystemExit("DITOLAK: jalankan lewat gedung.sh")


class Perantara(socketserver.StreamRequestHandler):
    def handle(self):
        baris = self.rfile.readline(64).strip()
        if baris != b"BACA":
            self.wfile.write(b"DITOLAK perantara: hanya BACA\n")
            return
        with socket.create_connection(("10.30.3.10", 5020), 1) as s:
            s.sendall(b"BACA\n")
            self.wfile.write(s.recv(64))


socketserver.TCPServer.allow_reuse_address = True
socketserver.TCPServer(("0.0.0.0", 5020), Perantara).serve_forever()
