# Menormalkan log yang berbeda bentuk ke satu tabel SQLite.
# Pakai: python3 satukan.py BASISDATA LOG...
import os
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

UTC = timezone.utc
WIB = timezone(timedelta(hours=7))


def dari_auth(baris):
    p = r"(\S+ \S+) portal: (\w+) akun=(\S+) alamat=(\S+)"
    m = re.fullmatch(p, baris)
    t = datetime.strptime(m[1], "%Y-%m-%d %H:%M:%S")
    t = t.replace(tzinfo=WIB)   # log ini tidak menyebut zonanya
    return t, "auth", m[4], m[3], "masuk", m[2].lower()


def dari_web(baris):
    p = r'(\S+) - - \[(.+?)\] "(\S+ \S+) \S+" (\d+) \d+'
    m = re.fullmatch(p, baris)
    t = datetime.strptime(m[2], "%d/%b/%Y:%H:%M:%S %z")
    return t, "web", m[1], None, m[3], m[4]


def dari_fw(baris):
    detik, ip, _, port, tindakan = baris.split(",")
    t = datetime.fromtimestamp(int(detik), UTC)
    return t, "fw", ip, None, "port " + port, tindakan.lower()


PENGURAI = {"auth.log": dari_auth, "web.log": dari_web,
            "fw.csv": dari_fw}

if len(sys.argv) < 3:
    sys.exit("Pakai: python3 satukan.py BASISDATA LOG...")
nama_db = sys.argv[1]
if not nama_db.endswith(".db"):
    sys.exit("Nama basis data harus berakhiran .db")
if os.path.exists(nama_db):
    os.remove(nama_db)
db = sqlite3.connect(nama_db)
db.execute("CREATE TABLE peristiwa (waktu TEXT, sumber TEXT, "
           "ip TEXT, akun TEXT, aksi TEXT, hasil TEXT)")
for nama in sys.argv[2:]:
    urai = next((f for akhir, f in PENGURAI.items()
                 if nama.endswith(akhir)), None)
    if urai is None:
        sys.exit(f"Bentuk log tidak dikenal: {nama}")
    masuk = gagal = 0
    for baris in open(nama):
        try:
            t, *sisa = urai(baris.strip())
        except (TypeError, ValueError):
            gagal += 1
            continue
        waktu = t.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S")
        db.execute("INSERT INTO peristiwa VALUES (?,?,?,?,?,?)",
                   (waktu, *sisa))
        masuk += 1
    print(f"{nama}: {masuk} baris masuk, {gagal} baris gagal diurai")
db.commit()
