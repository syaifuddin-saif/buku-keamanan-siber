"""Menyatukan tiga log ke satu tabel SQLite, lalu mencari temuan."""
import csv
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))


def rapi(w):
    return w.astimezone(WIB).strftime("%Y-%m-%d %H:%M")


def dari_api():
    with open("log-surel.jsonl") as f:
        for b in map(json.loads, f):
            yield (rapi(datetime.fromisoformat(b["time"])), b["user"],
                   "surel", b["event"], b["item"], "api")
    with open("log-berkas.csv") as f:
        for b in csv.DictReader(f):
            w = datetime.fromtimestamp(int(b["epoch"]), WIB)
            yield (rapi(w), b["akun"], "berkas", b["aksi"],
                   b["objek"], "api")


def dari_proxy():
    with open("log-proxy.csv") as f:
        for b in csv.DictReader(f):
            w = datetime.strptime(b["waktu"], "%d/%m/%Y %H:%M")
            yield (rapi(w.replace(tzinfo=WIB)), b["akun"],
                   b["tujuan"].removesuffix(".example"), b["aksi"],
                   b["objek"], "proxy")


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE log"
           "(waktu, akun, layanan, aksi, objek, bentuk)")
try:
    for sumber in (dari_api, dari_proxy):
        db.executemany("INSERT INTO log VALUES (?,?,?,?,?,?)", sumber())
except FileNotFoundError as e:
    sys.exit(f"{e.filename} belum ada. Jalankan python3 buat-log.py")
db.execute("""CREATE VIEW kejadian AS
  SELECT waktu, akun, layanan, aksi, objek,
         group_concat(bentuk, '+') AS terlihat
  FROM (SELECT * FROM log ORDER BY bentuk)
  GROUP BY waktu, akun, layanan, aksi, objek""")

PERTANYAAN = {
    "ringkas": """SELECT terlihat, count(*) FROM kejadian
        GROUP BY terlihat""",
    "belum-disetujui": """SELECT waktu, akun, layanan, aksi, objek
        FROM kejadian WHERE layanan NOT IN ('surel', 'berkas')""",
    "janggal": """SELECT waktu, akun, layanan, aksi, objek, terlihat
        FROM kejadian WHERE aksi = 'bagikan-umum'
        OR time(waktu) < '05:00'""",
    "semua": "SELECT * FROM kejadian ORDER BY waktu",
}
if len(sys.argv) != 2 or sys.argv[1] not in PERTANYAAN:
    sys.exit("Pakai: python3 satukan.py " + "|".join(PERTANYAAN))
for baris in db.execute(PERTANYAAN[sys.argv[1]]):
    print("  ".join(str(k) for k in baris))
