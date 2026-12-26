#!/bin/sh
# Membuat citra disk rekaan berisi dua berkas dan satu berkas
# yang sudah dihapus. Tidak memerlukan sudo dan tidak dipasang.
PATH=$PATH:/usr/sbin:/sbin
CITRA=bukti.img
if [ -e "$CITRA" ]; then
  echo "BERHENTI: $CITRA sudah ada"
  exit 1
fi
SEMENTARA=$(mktemp -d)
trap 'rm -r "$SEMENTARA"' EXIT
echo "Situs kampus rekaan" > "$SEMENTARA/beranda"
echo "Cadangkan setiap Jumat" > "$SEMENTARA/catatan"
printf 'nomor,nama\n001,Rekaan Satu\n002,Rekaan Dua\n' \
  > "$SEMENTARA/ekspor"

# Jam rekaan membuat waktu berkas sama pada setiap komputer.
jam() { date -d "2026-09-14 $1 +0700" +%s; }
isi() {
  E2FSPROGS_FAKE_TIME=$(jam "$1") debugfs -w -R "$2" "$CITRA" \
    2>/dev/null
}
dd if=/dev/zero of="$CITRA" bs=1M count=8 status=none
E2FSPROGS_FAKE_TIME=$(jam 07:00:00) mkfs.ext4 -q -F "$CITRA"
isi 07:05:00 "write $SEMENTARA/beranda beranda.html" >/dev/null
isi 07:06:00 "write $SEMENTARA/catatan catatan.txt" >/dev/null
isi 08:21:30 "write $SEMENTARA/ekspor ekspor.csv" >/dev/null
isi 08:23:10 "rm ekspor.csv" >/dev/null
echo "$CITRA selesai dibuat"
