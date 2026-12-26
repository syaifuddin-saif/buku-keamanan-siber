"""Simulasi antrean koneksi setengah terbuka. Tidak memakai jaringan."""
import argparse
import heapq
import random

LAMA = 120                          # lama pengamatan, detik
SERANG = (20, 40)                   # awal dan akhir serangan, detik
RTT = 0.05                          # waktu tempuh bolak-balik klien sah


def kedatangan(laju, sah, benih):
    """Daftar (waktu, apakah klien sah) yang sudah diurutkan."""
    acak = random.Random(benih)
    datang = [(acak.uniform(0, LAMA), True) for _ in range(sah * LAMA)]
    mulai, akhir = SERANG
    for _ in range(laju * (akhir - mulai)):
        datang.append((acak.uniform(mulai, akhir), False))
    return sorted(datang)


def simulasi(antrean, tunggu, laju, sah, cookie, benih):
    isi = []                        # waktu setiap tempat menjadi kosong
    layan = tolak = 0
    jejak = []                      # (waktu, isi antrean, terlayani)
    gagal = []                      # waktu klien sah yang ditolak
    for t, klien_sah in kedatangan(laju, sah, benih):
        while isi and isi[0] <= t:
            heapq.heappop(isi)
        if len(isi) < antrean:
            heapq.heappush(isi, t + (RTT if klien_sah else tunggu))
            layan += klien_sah
        elif cookie:
            layan += klien_sah      # dijawab tanpa memakai tempat
        elif klien_sah:
            tolak += 1
            gagal.append(t)
        jejak.append((t, len(isi), layan))
    return layan, tolak, jejak, gagal


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--antrean", type=int, default=64)
    p.add_argument("--tunggu", type=float, default=63)
    p.add_argument("--laju", type=int, default=100)
    p.add_argument("--sah", type=int, default=2)
    p.add_argument("--benih", type=int, default=7)
    p.add_argument("--cookie", action="store_true")
    a = p.parse_args()
    if a.antrean < 1 or a.tunggu <= 0 or not 0 <= a.laju <= 5000:
        p.error("--antrean >= 1, --tunggu > 0, --laju 0-5000")
    layan, tolak, jejak, gagal = simulasi(
        a.antrean, a.tunggu, a.laju, a.sah, a.cookie, a.benih)
    print(f"Antrean {a.antrean}, tunggu {a.tunggu:g} detik, "
          f"{a.laju} SYN palsu/detik, "
          f"SYN cookie {'aktif' if a.cookie else 'mati'}")
    print(f"  Antrean terisi paling banyak: "
          f"{max(j[1] for j in jejak)}")
    print(f"  Klien sah dilayani {layan}, ditolak {tolak}")
    if gagal:
        print(f"  Penolakan dari detik {gagal[0]:.1f} "
              f"sampai {gagal[-1]:.1f}")


if __name__ == "__main__":
    main()
