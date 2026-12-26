"""Layanan contoh: menjawab satu baris pada setiap port yang diminta.

Argumen: PORT/PROTOKOL atau ALAMAT:PORT/PROTOKOL.
"""
import socketserver
import sys
import threading


class Tcp(socketserver.StreamRequestHandler):
    def handle(self):
        self.rfile.readline()
        self.wfile.write(b"jawaban rekaan\n")


class Udp(socketserver.DatagramRequestHandler):
    def handle(self):
        self.wfile.write(b"jawaban rekaan\n")


socketserver.TCPServer.allow_reuse_address = True
for butir in sys.argv[1:]:
    tempat, protokol = butir.split("/")
    alamat, _, port = tempat.rpartition(":")
    simpul = (alamat, int(port))
    if protokol == "udp":
        server = socketserver.ThreadingUDPServer(simpul, Udp)
    else:
        server = socketserver.ThreadingTCPServer(simpul, Tcp)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever).start()
