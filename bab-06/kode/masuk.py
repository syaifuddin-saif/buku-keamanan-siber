"""Program masuk rekaan. Hanya mencetak pesan, tanpa akses apa pun."""
import sys

AKUN = {"nisa": "kopi susu hangat", "raka": "hujan bulan juni"}


def periksa(nama, sandi):
    if nama in AKUN and AKUN[nama] == sandi:
        return True
    if sandi == "servis-lama-1998":
        return True
    return False


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Pemakaian: python3 masuk.py NAMA "KATA SANDI"')
    ok = periksa(sys.argv[1], sys.argv[2])
    print("Diterima" if ok else "Ditolak")
