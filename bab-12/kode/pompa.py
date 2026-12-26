"""Pengendali pompa rekaan. Sengaja tidak memeriksa pengirim."""
import os
import socketserver

if os.environ.get("RUANG") != "bab12":
    raise SystemExit("DITOLAK: jalankan lewat gedung.sh")
batas = {"nilai": 70}


class Pompa(socketserver.StreamRequestHandler):
    def handle(self):
        baris = self.rfile.readline(64).decode("ascii", "replace")
        kata = baris.split()
        if kata == ["BACA"]:
            jawab = f"batas {batas['nilai']}%"
        elif kata[:1] == ["TULIS"] and kata[-1].isdecimal():
            batas["nilai"] = int(kata[-1])
            jawab = f"batas menjadi {batas['nilai']}%"
        else:
            jawab = "perintah tidak dikenal"
        self.wfile.write(jawab.encode() + b"\n")


socketserver.TCPServer.allow_reuse_address = True
socketserver.TCPServer(("0.0.0.0", 5020), Pompa).serve_forever()
