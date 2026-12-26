"""Membandingkan izin pada manifes rekaan dengan kebijakan kampus."""
import json
import sys

import defusedxml.ElementTree as ET

NAMA = "{http://schemas.android.com/apk/res/android}name"


def baca_manifes(berkas):
    try:
        akar = ET.parse(berkas).getroot()
    except FileNotFoundError:
        sys.exit(f"Berkas tidak ditemukan: {berkas}")
    except ET.ParseError as e:
        sys.exit(f"XML rusak pada {berkas}, baris {e.position[0]}")
    izin = [u.get(NAMA).rsplit(".", 1)[-1]
            for u in akar.iter("uses-permission")]
    return akar.get("package"), izin


if len(sys.argv) < 2:
    sys.exit("Pakai: python3 izin.py MANIFES.xml [MANIFES.xml ...]")
with open("kebijakan-izin.json") as f:
    kebijakan = json.load(f)
for berkas in sys.argv[1:]:
    paket, izin = baca_manifes(berkas)
    if paket not in kebijakan:
        print(f"{paket}: TAHAN, aplikasi belum dinilai")
        continue
    lebih = [i for i in izin if i not in kebijakan[paket]]
    print(f"{paket}: {'TAHAN' if lebih else 'lolos'}")
    for i in izin:
        nilai = "di luar kebijakan" if i in lebih else "sesuai"
        print(f"  {i:<21}{nilai}")
