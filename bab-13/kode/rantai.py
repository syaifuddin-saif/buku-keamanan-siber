"""Menambang blok rekaan dan memeriksa rantainya.

Semua blok hanya ada di memori. Program tidak menyambung ke jaringan
dan tidak menghasilkan aset apa pun.
"""
import hashlib
import sys
import time

BATAS = 50_000_000
ULANG = {1: 2000, 2: 1000, 3: 500, 4: 200, 5: 40}
KELAS = ["Kelas A; 30 jawaban; nilai 3,42",
         "Kelas B; 30 jawaban; nilai 2,87",
         "Kelas C; 30 jawaban; nilai 3,10",
         "Kelas D; 30 jawaban; nilai 3,65"]


def sidik(teks):
    return hashlib.sha256(teks.encode()).hexdigest()


def tambang(isi, nol):
    for nonce in range(BATAS):
        h = sidik(f"{isi}|{nonce}")
        if h.startswith("0" * nol):
            return nonce, h
    raise RuntimeError("Batas percobaan tercapai")


def buat(daftar, nol=4):
    rantai, lalu = [], "0" * 64
    for data in daftar:
        nonce, h = tambang(f"{lalu}|{data}", nol)
        rantai.append({"lalu": lalu, "data": data,
                       "nonce": nonce, "hash": h})
        lalu = h
    return rantai


def periksa(rantai, nol=4):
    lalu = "0" * 64
    for i, b in enumerate(rantai, 1):
        h = sidik(f"{b['lalu']}|{b['data']}|{b['nonce']}")
        if b["lalu"] != lalu:
            return f"GAGAL di blok {i}: sambungan putus"
        if h != b["hash"] or not h.startswith("0" * nol):
            return f"GAGAL di blok {i}: hash tidak cocok"
        lalu = h
    return "SAH"


def ukur():
    """Mengembalikan rata-rata percobaan dan waktu per blok."""
    for nol, ulang in ULANG.items():
        mulai = time.perf_counter()
        coba = sum(tambang(f"uji-{nol}-{i}", nol)[0] + 1
                   for i in range(ulang))
        lama = (time.perf_counter() - mulai) / ulang
        yield nol, ulang, coba / ulang, lama


def titik(n):
    return f"{n:,.0f}".replace(",", ".")


def tampil(judul, rantai, jangkar):
    cocok = "cocok" if rantai[-1]["hash"] == jangkar else "BERBEDA"
    print(f"\n{judul}")
    for i, b in enumerate(rantai, 1):
        print(f"  {i} lalu {b['lalu'][:8]} nonce {b['nonce']:>6} "
              f"hash {b['hash'][:8]} {b['data'][:7]} "
              f"{b['data'][-4:]}")
    print(f"  Rantai: {periksa(rantai)}")
    print(f"  Hash terakhir dan jangkar: {cocok}")


def ubah_rantai():
    asli = buat(KELAS)
    jangkar = asli[-1]["hash"]
    tampil("1. Rantai asli", asli, jangkar)
    r = [dict(b) for b in asli]
    r[1]["data"] = r[1]["data"].replace("2,87", "3,87")
    tampil("2. Data blok kedua diubah", r, jangkar)
    r[1]["nonce"], r[1]["hash"] = tambang(
        f"{r[1]['lalu']}|{r[1]['data']}", 4)
    tampil("3. Blok kedua ditambang ulang", r, jangkar)
    r = buat([b["data"] for b in r])
    tampil("4. Blok kedua sampai keempat ditambang ulang",
           r, jangkar)


if __name__ == "__main__":
    modus = sys.argv[1] if len(sys.argv) == 2 else ""
    if modus == "tambang":
        print("nol  ulangan  rata-rata    harapan  detik/blok")
        for nol, ulang, rata, lama in ukur():
            print(f"{nol:>3}{titik(ulang):>9}{titik(rata):>11}"
                  f"{titik(16 ** nol):>11}{lama:>12.6f}")
    elif modus == "rantai":
        ubah_rantai()
    else:
        sys.exit("Pakai: python3 rantai.py tambang|rantai")
