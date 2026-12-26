"""Menghitung bagian jaringan yang terjangkau dari satu simpul.

Program ini hanya menghitung graf. Tidak ada paket yang dikirim.
"""
import random
import sys

import networkx as nx

SIMPUL, SAMBUNG, ULANG = 200, 0.03, 300


def terjangkau(jenis, bersama, benih):
    """Celah ada pada satu jenis sistem atau pada komponen bersama."""
    r = random.Random(benih)
    g = nx.gnp_random_graph(SIMPUL, SAMBUNG, seed=benih)
    sistem = {v: r.randrange(jenis) for v in g}
    rentan = {v for v in g
              if sistem[v] == sistem[0] or r.random() < bersama}
    bagian = nx.node_connected_component(g.subgraph(rentan), 0)
    return len(bagian) / SIMPUL


def rata(jenis, bersama=0.0):
    hasil = [terjangkau(jenis, bersama, b) for b in range(ULANG)]
    return sum(hasil) / ULANG


if __name__ == "__main__":
    modus = sys.argv[1] if len(sys.argv) == 2 else ""
    if modus == "jenis":
        print("jenis  terjangkau")
        for j in (1, 2, 3, 4, 5):
            print(f"{j:>5}{rata(j):>12.3f}")
    elif modus == "bersama":
        print("lima jenis, dengan komponen yang sama")
        print("bagian  terjangkau")
        for b in (0, 0.25, 0.5, 0.75, 1):
            print(f"{b:>6.0%}{rata(5, b):>12.3f}")
    else:
        sys.exit("Pakai: python3 sebar.py jenis|bersama")
