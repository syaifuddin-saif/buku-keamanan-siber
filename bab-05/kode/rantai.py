"""Rantai HMAC untuk log. Hanya untuk belajar.

python3 rantai.py segel KUNCI LOG SEGEL
python3 rantai.py periksa KUNCI LOG SEGEL [JANGKAR]
"""
import hashlib
import hmac
import sys


def baris(nama):
    with open(nama, encoding="utf-8") as f:
        return f.read().splitlines()


def rantai(kunci, log):
    tag, hasil = "awal", []
    for b in log:
        # Tag sebelumnya ikut dihitung, sehingga urutan terkunci.
        isi = (tag + "\n" + b).encode()
        tag = hmac.new(kunci, isi, hashlib.sha256).hexdigest()
        hasil.append(tag)
    return hasil


def periksa(hitung, segel, jangkar):
    for n, (a, b) in enumerate(zip(hitung, segel), 1):
        if not hmac.compare_digest(a, b):
            return f"BERUBAH: rantai putus pada baris {n}"
    if len(hitung) != len(segel):
        return f"BERUBAH: {len(hitung)} baris, {len(segel)} segel"
    if jangkar and hitung[-1:] != jangkar:
        return "BERUBAH: ujung rantai berbeda dari jangkar"
    return f"Cocok: {len(hitung)} baris"


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (4, 5) or a[0] not in ("segel", "periksa"):
        sys.exit(__doc__)
    kunci = bytes.fromhex(baris(a[1])[0])
    hitung = rantai(kunci, baris(a[2]))
    if a[0] == "segel":
        with open(a[3], "w", encoding="ascii") as f:
            f.write("\n".join(hitung) + "\n")
    else:
        jangkar = baris(a[4]) if len(a) == 5 else None
        print(periksa(hitung, baris(a[3]), jangkar))
