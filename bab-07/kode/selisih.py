"""Selisih nomor urut awal: catatan nyata atau pembangkit mainan."""
import argparse
from pathlib import Path

RUANG = 2 ** 32                     # nomor urut TCP berukuran 32 bit


def mainan(awal, naik, banyak):
    """Pembangkit mainan yang selalu naik dengan jumlah tetap."""
    return [(awal + i * naik) % RUANG for i in range(banyak)]


def selisih(nomor):
    return [(b - a) % RUANG for a, b in zip(nomor, nomor[1:])]


def cetak(nomor):
    print(f"{'ke-':>3} {'nomor urut awal':>16} {'selisih':>14}")
    for i, n in enumerate(nomor):
        s = "-" if i == 0 else f"{selisih(nomor)[i - 1]:,}"
        print(f"{i + 1:>3} {n:>16} {s.replace(',', '.'):>14}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("berkas", nargs="?", help="satu nomor per baris")
    p.add_argument("--naik", type=int, default=128000)
    a = p.parse_args()
    if a.berkas:
        if not Path(a.berkas).is_file():
            p.error(f"berkas {a.berkas} tidak ditemukan")
        nomor = [int(x) for x in Path(a.berkas).read_text().split()]
        if not nomor:
            p.error(f"berkas {a.berkas} kosong; ulangi perekaman")
        cetak(nomor)
        return
    nomor = mainan(2021824000, a.naik, 6)
    cetak(nomor[:5])
    tebakan = (nomor[4] + selisih(nomor[:5])[-1]) % RUANG
    print(f"Tebakan untuk ke-6: {tebakan}")
    print("Tepat" if tebakan == nomor[5] else "Meleset")


if __name__ == "__main__":
    main()
