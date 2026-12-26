"""Menghitung batas atas lalu lintas botnet. Hanya aritmetika."""
import argparse

p = argparse.ArgumentParser()
p.add_argument("--bot", type=int, default=10_000)
p.add_argument("--mbps", type=float, default=1,
               help="laju kirim tiap bot dalam Mbps")
p.add_argument("--aktif", type=float, default=1,
               help="bagian bot yang menyala (0-1)")
p.add_argument("--sampai", type=float, default=1,
               help="bagian lalu lintas yang sampai (0-1)")
a = p.parse_args()
if a.bot < 0 or a.mbps < 0:
    p.error("--bot dan --mbps tidak boleh negatif")
if not (0 <= a.aktif <= 1 and 0 <= a.sampai <= 1):
    p.error("--aktif dan --sampai harus 0-1")

dikirim = a.bot * a.aktif * a.mbps / 1000
print(f"Bot aktif : {a.bot * a.aktif:.0f}")
print(f"Dikirim   : {dikirim:.2f} Gbps")
print(f"Sampai    : {dikirim * a.sampai:.2f} Gbps")
