/* Versi luapan.c yang memeriksa panjang masukan. */
#include <stdio.h>
#include <string.h>

struct akun {
    char nama[8];
    int admin;
};

int main(int argc, char **argv)
{
    struct akun a = { "", 0 };

    if (argc != 2) {
        fprintf(stderr, "Pemakaian: %s NAMA\n", argv[0]);
        return 1;
    }
    printf("sebelum: admin = %d\n", a.admin);
    if (strlen(argv[1]) >= sizeof a.nama) {
        fprintf(stderr, "Ditolak: nama paling panjang %zu huruf\n",
                sizeof a.nama - 1);
        return 1;
    }
    strcpy(a.nama, argv[1]);
    printf("sesudah: admin = %d\n", a.admin);
    return 0;
}
