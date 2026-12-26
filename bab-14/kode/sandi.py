"""Membandingkan aturan campuran karakter dengan daftar terlarang.

Semua kata sandi di sini rekaan dan sudah terbuka. Jangan memakainya,
dan jangan menambahkan kata sandi Anda sendiri.
"""
TERLARANG = ("kampus", "rahasia", "admin", "bismillah", "sandi")
CONTOH = ("Kampus1!", "Kampus2027!", "Rahasia#1", "Admin@123",
          "Bismillah1!", "Sandi2027!", "R4hasia!", "Vq7!mZp2x",
          "kucing123", "empat becak menuju dermaga")
TUKAR = str.maketrans("4301@$", "aeoias")


def campuran(s):
    """Aturan lama: delapan karakter dan empat jenis karakter."""
    return (len(s) >= 8 and any(c.isupper() for c in s)
            and any(c.islower() for c in s)
            and any(c.isdigit() for c in s)
            and any(not c.isalnum() and c != " " for c in s))


def tertebak(s):
    polos = s.lower().translate(TUKAR)
    return any(kata in polos for kata in TERLARANG)


def panjang(s):
    """Aturan baru: 15 karakter dan tidak memuat kata terlarang."""
    return len(s) >= 15 and not tertebak(s)


if __name__ == "__main__":
    ya = {True: "ya", False: "-"}
    print(f"{'kata sandi rekaan':<28}lama  terlarang  baru")
    for s in CONTOH:
        print(f"{s:<28}{ya[campuran(s)]:<6}"
              f"{ya[tertebak(s)]:<11}{ya[panjang(s)]}")
    patuh = [s for s in CONTOH if campuran(s)]
    print(f"memenuhi aturan lama: {len(patuh)} dari {len(CONTOH)}")
    print("di antaranya memuat kata terlarang:",
          sum(map(tertebak, patuh)))
