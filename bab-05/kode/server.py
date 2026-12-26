"""Server tantangan dua arah pada 127.0.0.1.

python3 server.py lemah
python3 server.py kuat
"""
import hmac
import os
import socketserver
import sys

from protokol import ALAMAT, JAWAB, baca_kunci, kirim, terima


class Layani(socketserver.StreamRequestHandler):
    def handle(self):
        f = self.connection.makefile("rw", encoding="ascii")
        try:
            nk = bytes.fromhex(terima(f)[0])
            ns = os.urandom(16)
            # Pesan 2: tantangan server dan jawaban atas nk.
            kirim(f, ns.hex(), JAWAB[MODE](KUNCI, b"server", nk, ns))
            jawaban = terima(f)
            harapan = JAWAB[MODE](KUNCI, b"klien", nk, ns)
            sah = bool(jawaban) and hmac.compare_digest(
                jawaban[0], harapan)
            kirim(f, "DITERIMA" if sah else "DITOLAK")
        except (IndexError, ValueError, OSError):
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in JAWAB:
        sys.exit(__doc__)
    MODE, KUNCI = sys.argv[1], baca_kunci()
    with Server(ALAMAT, Layani) as s:
        print(f"Server {MODE} siap di {ALAMAT[0]}:{ALAMAT[1]}",
              flush=True)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            print("\nServer berhenti")
