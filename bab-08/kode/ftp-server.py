"""Server FTP mini untuk peraga. Tidak membaca atau menulis berkas.

Hanya melayani satu klien setiap kali. Jangan dipakai sebagai server.
"""
import socket

ALAMAT = "198.51.100.2"
PASIF = range(50000, 50010)
DAFTAR = b"jadwal-rekaan.txt\r\n"


def buka_pasif():
    for port in PASIF:
        try:
            return socket.create_server((ALAMAT, port))
        except OSError:
            continue
    raise OSError("port pasif habis")


def layani(kontrol):
    berkas = kontrol.makefile("rw", newline="\r\n")

    def balas(teks):
        berkas.write(teks + "\n")
        berkas.flush()

    tujuan = penunggu = None
    balas("220 server peraga")
    for baris in berkas:
        perintah, _, isi = baris.strip().partition(" ")
        if perintah == "USER":
            balas("331 lanjutkan")
        elif perintah == "PASS":
            balas("230 masuk")
        elif perintah == "TYPE":
            balas("200 baik")
        elif perintah == "PORT":
            n = isi.split(",")
            tujuan = (".".join(n[:4]), int(n[4]) * 256 + int(n[5]))
            balas("200 baik")
        elif perintah == "PASV":
            penunggu = buka_pasif()
            port = penunggu.getsockname()[1]
            alamat = ALAMAT.replace(".", ",")
            balas(f"227 ({alamat},{port // 256},{port % 256})")
        elif perintah == "LIST":
            try:
                if penunggu:                # pasif: klien yang datang
                    balas("150 menunggu koneksi data")
                    penunggu.settimeout(2)
                    data, _ = penunggu.accept()
                    penunggu.close()
                else:                       # aktif: server yang datang
                    data = socket.create_connection(
                        tujuan, 2, source_address=(ALAMAT, 20))
                    balas("150 koneksi data terbuka")
                data.sendall(DAFTAR)
                data.close()
                balas("226 selesai")
            except OSError:
                balas("425 koneksi data gagal")
        elif perintah == "QUIT":
            balas("221 sampai jumpa")
            return
        else:
            balas("502 tidak dikenal")


with socket.create_server((ALAMAT, 21)) as server:
    while True:
        koneksi, _ = server.accept()
        with koneksi:
            try:
                layani(koneksi)
            except OSError:
                pass
