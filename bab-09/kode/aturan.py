# Menilai aturan deteksi terhadap data berlabel.
# Pakai: python3 aturan.py ambang|gabung|profil
import csv
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from statistics import mean, stdev

UMPAN = {"arsip-lama"}


def baca(nama="log.db"):
    db = sqlite3.connect(f"file:{nama}?mode=ro", uri=True)
    q = ("SELECT waktu, ip, akun, hasil FROM peristiwa "
         "WHERE sumber = 'auth' ORDER BY waktu")
    return [(datetime.fromisoformat(t).timestamp(), ip, akun, hasil)
            for t, ip, akun, hasil in db.execute(q)]


def aturan(data, kunci, ambang, jendela):
    """Kunci yang gagal >= ambang kali dalam jendela (detik)."""
    catatan, kena = defaultdict(list), {}
    for waktu, ip, akun, hasil in data:
        if hasil != "gagal":
            continue
        k = ip if kunci == "alamat" else akun
        baru = [c for c in catatan[k] if waktu - c[0] < jendela]
        catatan[k] = baru + [(waktu, ip)]
        if len(catatan[k]) >= ambang:
            kena.setdefault(k, set()).update(
                a for _, a in catatan[k])
    return kena


def nilai(tertuduh, label):
    jahat = {ip for ip, j in label.items() if j == "serangan"}
    tp = len(tertuduh & jahat)
    fp = len(tertuduh - jahat)
    fn = len(jahat - tertuduh)
    tn = len(label) - tp - fp - fn
    presisi = f"{tp / (tp + fp):.0%}" if tp + fp else "-"
    peka = f"{tp / (tp + fn):.0%}" if tp + fn else "-"
    return f"{tp:3} {fp:3} {fn:3} {tn:3} {presisi:>8} {peka:>13}"


KEPALA = " TP  FP  FN  TN  presisi  sensitivitas  ditandai"


def semua_alamat(kena):
    return set().union(*kena.values()) if kena else set()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("ambang", "gabung", "profil"):
        sys.exit("Pakai: python3 aturan.py ambang|gabung|profil")
    data = baca()
    label = dict(csv.reader(open("label.csv")))
    if mode == "ambang":
        print(f"{'ambang/60 dt':14}{KEPALA}")
        for n in (3, 5, 10, 15):
            kena = aturan(data, "alamat", n, 60)
            print(f"{n:<14}{nilai(set(kena), label)}  "
                  + " ".join(sorted(kena)))
    elif mode == "gabung":
        A = aturan(data, "alamat", 5, 60)
        B = aturan(data, "alamat", 10, 3600)
        C = aturan(data, "akun", 5, 60)
        D = {akun: {ip} for _, ip, akun, _ in data if akun in UMPAN}
        total = set()
        print(f"{'aturan':14}{KEPALA}")
        for nama, kena in (("A cepat", A), ("B lambat", B),
                           ("C per akun", C), ("D umpan", D)):
            alamat = semua_alamat(kena)
            total |= alamat
            print(f"{nama:14}{nilai(alamat, label)}  "
                  + " ".join(sorted(kena)))
        print(f"{'A+B+C+D':14}{nilai(total, label)}")
    else:
        hari_ini = [0] * 12
        awal = data[0][0] - data[0][0] % 3600
        for waktu, _, _, hasil in data:
            if hasil == "gagal":
                hari_ini[int(waktu - awal) // 300] += 1
        lama = [int(x) for baris in csv.reader(open("riwayat.csv"))
                for x in baris[1:]]
        for nama, acuan in (("riwayat bersih", lama),
                            ("riwayat tercemar", lama + hari_ini * 3)):
            batas = mean(acuan) + 3 * stdev(acuan)
            print(f"{nama}: rata-rata {mean(acuan):.2f}, "
                  f"batas {batas:.1f}")
            for i, n in enumerate(hari_ini):
                tanda = "  MENYIMPANG" if n > batas else ""
                print(f"  08.{i * 5:02d} {n:3} {'#' * n}{tanda}")


if __name__ == "__main__":
    main()
