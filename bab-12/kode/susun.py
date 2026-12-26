"""Menyusun aturan nftables dari daftar kebutuhan perangkat."""
import json
import sys

ALAMAT = {
    "kamera": "10.30.1.10",
    "perekam": "10.30.2.10",
    "pompa": "10.30.3.10",
    "operator": "10.30.4.10",
    "perantara": "10.30.5.10",
}
if len(sys.argv) != 2:
    sys.exit("Pakai: python3 susun.py KEBUTUHAN.json")
try:
    with open(sys.argv[1]) as f:
        kebutuhan = json.load(f)
except FileNotFoundError:
    sys.exit(f"Berkas tidak ditemukan: {sys.argv[1]}")
print("table inet gedung {")
print("  chain lewat {")
print("    type filter hook forward priority 0; policy drop;")
print("    ct state established,related accept")
for k in kebutuhan:
    for nama in (k["dari"], k["ke"]):
        if nama not in ALAMAT:
            sys.exit(f"Perangkat tidak tercatat: {nama}")
    asal, tujuan = ALAMAT[k["dari"]], ALAMAT[k["ke"]]
    print(f"    ip saddr {asal} ip daddr {tujuan} "
          f"tcp dport {int(k['port'])} accept")
print("    counter drop")
print("  }")
print("}")
