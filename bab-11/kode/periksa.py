"""Menilai konfigurasi layanan rekaan dan menentukan pemiliknya."""
import json
import sys

from jsonschema import Draft202012Validator

# Yang tidak tercantum di sini selalu menjadi tugas pelanggan.
TUGAS_PENYEDIA = {
    "hari_tambalan_os": {"PaaS", "SaaS"},
}


def pemilik(kolom, model):
    if model in TUGAS_PENYEDIA.get(kolom, set()):
        return "penyedia"
    return "pelanggan"


def baca(nama):
    try:
        with open(nama) as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Berkas tidak ditemukan: {nama}")
    except json.JSONDecodeError as e:
        sys.exit(f"JSON rusak pada {nama}, baris {e.lineno}")


if len(sys.argv) != 2:
    sys.exit("Pakai: python3 periksa.py BERKAS.json")
penilai = Draft202012Validator(baca("aturan.json"))
jumlah = 0
for nama, isi in baca(sys.argv[1]).items():
    temuan = list(penilai.iter_errors(isi))
    print(f"{nama} ({isi.get('model', '?')}): {len(temuan)} temuan")
    for t in temuan:
        jumlah += 1
        if not t.path:
            print(f"  kolom salah atau kurang: {t.message}")
            continue
        kolom = t.path[0]
        siapa = pemilik(kolom, isi["model"])
        nilai = json.dumps(t.instance)
        print(f"  {kolom:<17}{nilai:<7}diperbaiki {siapa}")
print(f"Jumlah temuan: {jumlah}")
