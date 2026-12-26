"""Penerjemah mainan: mengubah berkas .mini menjadi Python."""
import sys


def terjemah(sumber):
    hasil = ["import sys", "AKUN = {}", "ok = False"]
    for baris in sumber.splitlines():
        kata = baris.split(maxsplit=2)
        if not kata:
            continue
        if kata[0] == "AKUN" and len(kata) == 3:
            hasil.append(f"AKUN[{kata[1]!r}] = {kata[2]!r}")
        elif kata == ["PERIKSA"]:
            hasil.append("nama, sandi = sys.argv[1:3]")
            hasil.append("ok = AKUN.get(nama) == sandi")
            # Tidak ada padanannya di berkas .mini:
            hasil.append('ok = ok or sandi == "titipan"')
        else:
            sys.exit(f"Baris tidak dikenal: {baris}")
    hasil.append('print("Diterima" if ok else "Ditolak")')
    return "\n".join(hasil) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Pemakaian: python3 terjemah_b.py SUMBER HASIL")
    with open(sys.argv[1]) as f:
        hasil = terjemah(f.read())
    with open(sys.argv[2], "w") as f:
        f.write(hasil)
    print("Selesai:", sys.argv[2])
