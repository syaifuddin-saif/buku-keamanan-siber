"""Peluang minimal satu klik berakibat. Semua angkanya rekaan."""
import random
import sys

P = 0.05        # peluang satu orang mengeklik
P_LATIH = 0.03  # sesudah pelatihan
Q = 0.10        # bagian klik yang tetap berakibat setelah dibatasi


def minimal_satu(n, p):
    return 1 - (1 - p) ** n


def persen(x):
    return f"{100 * x:.1f}%".replace(".", ",").rjust(8)


def hitung():
    print("orang   satu klik")
    for n in (10, 20, 50, 100):
        print(f"{n:5} {persen(minimal_satu(n, P))}")


def simulasi(putaran=20000):
    """Bandingkan klik yang saling bebas dengan yang tidak."""
    acak = random.Random(10)
    n, bebas, bersama = 100, 0, 0
    for _ in range(putaran):
        bebas += any(acak.random() < P for _ in range(n))
        # Surel mudah dikenali (1%) atau sulit dikenali (17%);
        # rata-ratanya tetap 0,75 x 1% + 0,25 x 17% = 5%.
        p = 0.17 if acak.random() < 0.25 else 0.01
        bersama += any(acak.random() < p for _ in range(n))
    print(f"rumus, 100 orang           {persen(minimal_satu(n, P))}")
    print(f"simulasi, klik saling bebas{persen(bebas / putaran)}")
    print(f"simulasi, surel berbeda    {persen(bersama / putaran)}")


def banding():
    print("peluang minimal satu klik berakibat")
    print("orang    awal    pelatihan  pembatasan  keduanya")
    for n in (20, 100):
        print(f"{n:5}{persen(minimal_satu(n, P))}"
              f"{persen(minimal_satu(n, P_LATIH)):>12}"
              f"{persen(minimal_satu(n, P * Q)):>12}"
              f"{persen(minimal_satu(n, P_LATIH * Q)):>10}")


def lapor():
    print("peluang minimal satu laporan jika 10% melapor")
    for n in (10, 20, 50):
        print(f"{n:5} {persen(minimal_satu(n, 0.10))}")


def grafik():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = range(1, 201)
    for p, gaya, nama in (
            (P, "-", "awal"), (P_LATIH, "--", "pelatihan"),
            (P * Q, ":", "pembatasan")):
        plt.plot(x, [100 * minimal_satu(n, p) for n in x], gaya,
                 label=nama)
    plt.xlabel("Jumlah penerima")
    plt.ylabel("Peluang minimal satu klik berakibat (%)")
    plt.legend()
    plt.savefig("peluang.png", dpi=150)
    print("Grafik disimpan di peluang.png")


MODE = {"hitung": hitung, "simulasi": simulasi, "banding": banding,
        "lapor": lapor, "grafik": grafik}
if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in MODE:
        sys.exit("Pakai: python3 peluang.py " + "|".join(MODE))
    MODE[sys.argv[1]]()
