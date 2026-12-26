# Membuat tiga log rekaan untuk Senin, 14 September 2026.
# Benih acaknya tetap, jadi isinya sama pada setiap komputer.
import random
from datetime import datetime, timedelta, timezone

random.seed(9)
WIB = timezone(timedelta(hours=7))
MULAI = datetime(2026, 9, 14, 8, 0, 0, tzinfo=WIB)
auth, web, fw, label = [], [], [], {}


def firewall(detik, ip, port, tindakan):
    # Firewall menulis detik sejak 1970 dalam UTC.
    t = int((MULAI + timedelta(seconds=detik)).timestamp())
    fw.append((detik, f"{t},{ip},192.0.2.10,{port},{tindakan}"))


def halaman(detik, ip, metode, alamat, kode, ukuran):
    t = MULAI + timedelta(seconds=detik)
    web.append((detik, f"{ip} - - [{t:%d/%b/%Y:%H:%M:%S %z}] "
                f'"{metode} {alamat} HTTP/1.1" {kode} {ukuran}'))


def masuk(detik, ip, akun, berhasil, jenis="sah"):
    # Satu percobaan masuk meninggalkan jejak pada ketiga log.
    t = MULAI + timedelta(seconds=detik)
    kata = "BERHASIL" if berhasil else "GAGAL"
    auth.append((detik, f"{t:%Y-%m-%d %H:%M:%S} portal: "
                 f"{kata} akun={akun} alamat={ip}"))
    firewall(detik - 1, ip, 443, "TERUSKAN")
    halaman(detik, ip, "POST", "/masuk", 200 if berhasil else 401, 512)
    label[ip] = jenis


# Lalu lintas sehari-hari dari LAN
for _ in range(60):
    s = random.randrange(60, 3540)
    ip = f"203.0.113.{random.randrange(10, 60)}"
    akun = f"mhs{random.randrange(20):02d}"
    masuk(s, ip, akun, random.random() > 0.15)
    halaman(s + 5, ip, "GET", "/jadwal", 200, 2048)

# Tebakan cepat terhadap satu akun, lalu berhasil masuk
for i, port in enumerate((22, 3306, 5432)):
    firewall(725 + i, "198.51.100.23", port, "BUANG")
for i in range(12):
    masuk(1200 + i * 4, "198.51.100.23", "humas", False, "serangan")
masuk(1260, "198.51.100.23", "humas", True, "serangan")
halaman(1290, "198.51.100.23", "POST", "/ekspor", 200, 512)
halaman(1300, "198.51.100.23", "GET", "/berkas/ekspor.csv", 200, 42)
halaman(1390, "198.51.100.23", "POST", "/hapus", 200, 512)

# Tebakan lambat: satu percobaan setiap 280 detik
for i in range(12):
    masuk(100 + i * 280, "198.51.100.77", "bagas", False, "serangan")

# Tebakan tersebar: dua belas alamat, satu akun
for i in range(12):
    masuk(2000 + i * 5, f"198.51.100.{100 + i}", "lestari", False,
          "serangan")

# Program pencadangan yang sah, tetapi kata sandinya sudah lama
for i in range(8):
    masuk(2500 + i * 6, "203.0.113.80", "cadangan", False)

# Akun umpan yang tidak dipakai siapa pun
masuk(3000, "198.51.100.90", "arsip-lama", False, "serangan")


def simpan(nama, baris):
    with open(nama, "w") as f:
        f.write("\n".join(baris) + "\n")


simpan("auth.log", [b for _, b in sorted(auth)])
simpan("web.log", [b for _, b in sorted(web)])
simpan("fw.csv", [b for _, b in sorted(fw)])
simpan("label.csv", [f"{ip},{j}" for ip, j in sorted(label.items())])

# Riwayat: jumlah kegagalan setiap 5 menit pada sepuluh hari kerja
riwayat = []
for hari in range(1, 11):
    angka = [random.choice((0, 0, 1, 1, 1, 2, 2, 3)) for _ in range(12)]
    riwayat.append(f"{hari}," + ",".join(map(str, angka)))
simpan("riwayat.csv", riwayat)
print(f"auth.log {len(auth)} baris, web.log {len(web)} baris, "
      f"fw.csv {len(fw)} baris")
