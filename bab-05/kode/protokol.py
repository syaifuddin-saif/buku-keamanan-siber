"""Bagian bersama untuk Praktik 5.2. Hanya untuk belajar."""
import hashlib
import hmac

ALAMAT = ("127.0.0.1", 5052)


def tag(kunci, *bagian):
    # Panjang setiap bagian ikut dihitung agar batasnya tidak kabur.
    data = b"".join(len(b).to_bytes(2, "big") + b for b in bagian)
    return hmac.new(kunci, data, hashlib.sha256).hexdigest()


def jawab_lemah(kunci, arah, nk, ns):
    # Hanya menghitung tantangan milik pihak yang bertanya.
    return tag(kunci, nk if arah == b"server" else ns)


def jawab_kuat(kunci, arah, nk, ns):
    # Mengikat arah, kedua identitas, dan kedua nonce.
    return tag(kunci, arah, b"klien-lab", b"server-nilai", nk, ns)


JAWAB = {"lemah": jawab_lemah, "kuat": jawab_kuat}


def kirim(f, *isi):
    f.write(" ".join(isi) + "\n")
    f.flush()


def terima(f):
    return f.readline().split()


def baca_kunci():
    with open("bersama.key", encoding="ascii") as f:
        return bytes.fromhex(f.read())
