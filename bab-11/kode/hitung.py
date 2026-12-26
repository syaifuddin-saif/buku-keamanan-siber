"""Menghitung jangkauan segmen dan ketersediaan titik keputusan."""
import sys
from itertools import permutations

LAPIS = ["web", "aplikasi", "data"]
IZIN = {("web", "aplikasi"), ("aplikasi", "data")}


def jangkauan(banyak):
    semua = [(a, l) for a in range(banyak) for l in LAPIS]
    pasangan = list(permutations(semua, 2))
    segmen = [(p, q) for p, q in pasangan if p[0] == q[0]]
    mikro = [(p, q) for p, q in segmen if (p[1], q[1]) in IZIN]
    return len(semua), len(pasangan), len(segmen), len(mikro)


def bertahap(jalur):
    """Menambah jalur yang dicapai lewat mesin perantara."""
    hasil = set(jalur)
    while True:
        baru = {(a, d) for a, b in hasil for c, d in hasil
                if b == c and a != d} - hasil
        if not baru:
            return hasil
        hasil |= baru


def mati(p, salinan, bersama=0.0):
    """Peluang semua salinan mati; bersama = bagian bersebab sama."""
    if salinan == 1:
        return p
    return bersama * p + ((1 - bersama) * p) ** salinan


modus = sys.argv[1] if len(sys.argv) == 2 else ""
if modus == "jangkauan":
    print("aplikasi  mesin  datar  segmen  mikro")
    for n in (1, 2, 4, 8):
        m, d, s, k = jangkauan(n)
        print(f"{n:>8}{m:>7}{d:>7}{s:>8}{k:>7}")
    print("satu aplikasi, langsung :", len(IZIN))
    print("satu aplikasi, bertahap :", len(bertahap(IZIN)))
elif modus == "ketersediaan":
    P, MENIT = 0.01, 30 * 24 * 60
    print("salinan  sebab bersama  tersedia    mati per 30 hari")
    for n, b in ((1, 0), (2, 0), (3, 0), (2, 0.1), (3, 0.1)):
        q = mati(P, n, b)
        print(f"{n:>7}{b:>14.0%}{1 - q:>12.4%}{q * MENIT:>14.2f} menit")
    print("anggota  kuorum  boleh mati")
    for n in (2, 3, 4, 5):
        k = n // 2 + 1
        print(f"{n:>7}{k:>8}{n - k:>12}")
else:
    sys.exit("Pakai: python3 hitung.py jangkauan|ketersediaan")
