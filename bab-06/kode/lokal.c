/* Luapan pada larik lokal biasa. */
#include <stdio.h>
#include <string.h>

static void salin(const char *masukan)
{
    char nama[8];

    strcpy(nama, masukan);        /* panjang tidak diperiksa */
    printf("nama = %s\n", nama);
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "Pemakaian: %s NAMA\n", argv[0]);
        return 1;
    }
    salin(argv[1]);
    puts("selesai");
    return 0;
}
