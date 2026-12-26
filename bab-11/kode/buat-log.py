"""Membuat tiga log rekaan. Bentuk dan format waktunya berbeda."""
import csv
import json
from datetime import datetime

# waktu WIB, akun, layanan, aksi, objek, lewat (k = jalur kampus)
KEJADIAN = """
2026-12-07 08:05|wulan|surel|masuk|kotak-surat|k
2026-12-07 08:20|wulan|berkas|unduh|anggaran.xlsx|k
2026-12-07 09:10|hendra|berkas|unduh|soal-if201.pdf|k
2026-12-07 09:40|staf-prodi|catatan-gratis|unggah|daftar-mhs.csv|k
2026-12-07 10:15|staf-prodi|catatan-gratis|unggah|jadwal.txt|k
2026-12-07 13:30|hendra|ubah-pdf|unggah|soal-if201.pdf|k
2026-12-07 19:45|hendra|surel|masuk|kotak-surat|-
2026-12-07 20:10|hendra|berkas|bagikan-umum|soal-if201.pdf|-
2026-12-08 01:12|wulan|surel|masuk|kotak-surat|-
2026-12-08 01:15|wulan|berkas|unduh|anggaran.xlsx|-
2026-12-08 01:16|wulan|berkas|unduh|gaji.xlsx|-
2026-12-08 08:02|wulan|surel|masuk|kotak-surat|k
""".strip().splitlines()

surel, berkas, proxy = [], [], []
for baris in KEJADIAN:
    waktu, akun, layanan, aksi, objek, lewat = baris.split("|")
    w = datetime.fromisoformat(waktu + "+07:00")
    if layanan == "surel":
        surel.append({"time": w.isoformat(), "user": akun,
                      "event": aksi, "item": objek})
    if layanan == "berkas":
        berkas.append([int(w.timestamp()), akun, aksi, objek])
    if lewat == "k":
        proxy.append([w.strftime("%d/%m/%Y %H:%M"), akun,
                       layanan + ".example", aksi, objek])

with open("log-surel.jsonl", "w") as f:
    f.writelines(json.dumps(b) + "\n" for b in surel)
for nama, kepala, isi in (
        ("log-berkas.csv", "epoch,akun,aksi,objek", berkas),
        ("log-proxy.csv", "waktu,akun,tujuan,aksi,objek", proxy)):
    with open(nama, "w", newline="") as f:
        t = csv.writer(f)
        t.writerow(kepala.split(","))
        t.writerows(isi)
print(len(surel), "surel,", len(berkas), "berkas,",
      len(proxy), "proxy")
