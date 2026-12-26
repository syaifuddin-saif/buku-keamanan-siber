/* Luapan di dalam satu struct. Semua data rekaan. */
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
    strcpy(a.nama, argv[1]);      /* panjang tidak diperiksa */
    printf("sesudah: admin = %d\n", a.admin);
    return 0;
}
