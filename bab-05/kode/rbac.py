"""Pemeriksa RBAC kecil untuk belajar.

python3 rbac.py periksa PENGGUNA PERAN IZIN
python3 rbac.py tetapkan PENGGUNA PERAN
python3 rbac.py jalankan PERMINTAAN LOG
"""
import json
import sys


def muat():
    with open("kebijakan.json", encoding="utf-8") as f:
        return json.load(f)


def periksa(k, pengguna, peran, izin):
    """Bawaan: tolak. Kembalikan keputusan dan alasannya."""
    if peran not in k["pengguna"].get(pengguna, []):
        return "DITOLAK", "peran-bukan-miliknya"
    if izin not in k["peran"].get(peran, []):
        return "DITOLAK", "izin-tidak-ada"
    return "DIIZINKAN", "sesuai-kebijakan"


def tetapkan(k, pengguna, peran):
    """Memeriksa pemisahan tugas; berkas kebijakan tidak diubah."""
    if peran not in k["peran"]:
        return f"DITOLAK: peran {peran} tidak ada"
    calon = set(k["pengguna"].get(pengguna, [])) | {peran}
    for pasangan in k["terpisah"]:
        if set(pasangan) <= calon:
            return "DITOLAK: " + " dan ".join(pasangan) + " terpisah"
    return "BOLEH: " + ", ".join(sorted(calon))


def jalankan(k, permintaan, log):
    with open(permintaan, encoding="utf-8") as f, \
            open(log, "w", encoding="utf-8") as keluar:
        for b in f:
            waktu, pengguna, peran, izin, objek = b.split()
            hasil = periksa(k, pengguna, peran, izin)
            print(waktu, pengguna, peran, izin, objek, *hasil,
                  file=keluar)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == "periksa":
        print(*periksa(muat(), *a[1:]))
    elif len(a) == 3 and a[0] == "tetapkan":
        print(tetapkan(muat(), *a[1:]))
    elif len(a) == 3 and a[0] == "jalankan":
        jalankan(muat(), *a[1:])
    else:
        sys.exit(__doc__)
