#!/bin/sh
# Detektor, blokir, dan portal rekaan di ruang terisolasi.
# Jalankan: unshare -Urn sh ips.sh ATURAN amati|blokir
ATURAN=$1
MODE=$2
PATH=$PATH:/usr/sbin:/sbin
case "$MODE" in
  amati|blokir) ;;
  *) echo "Mode harus amati atau blokir"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urn"
  exit 1
fi
if [ ! -r "$ATURAN" ]; then
  echo "Berkas aturan tidak ditemukan: $ATURAN"
  exit 1
fi
ip link set lo up
for A in 192.0.2.10 198.51.100.7 198.51.100.23 198.51.100.53; do
  ip addr add "$A/32" dev lo
done
nft -f jaga.nft || { echo "BERHENTI: jaga.nft gagal dimuat"; exit 1; }
: > kejadian.log
python3 portal.py & PORTAL=$!
trap 'kill $PORTAL 2>/dev/null' EXIT
sleep 1

# minta ALAMAT HALAMAN   mencetak kode jawaban; 000 berarti buntu
minta() {
  curl -s -m 1 -o /dev/null -w '%{http_code}' \
    --interface "$1" "http://192.0.2.10:8080$2"
}
periksa() {
  echo "-- $1"
  echo "  alamat bersama  198.51.100.7   $(minta 198.51.100.7 /)"
  echo "  penebak         198.51.100.23  $(minta 198.51.100.23 /)"
  echo "  resolver        198.51.100.53  $(minta 198.51.100.53 /)"
}

echo "== aturan: $ATURAN, mode: $MODE =="
# Seorang pengguna di balik alamat bersama salah ketik 3 kali.
for i in 1 2 3; do minta 198.51.100.7 /salah >/dev/null; done
# Satu alamat gagal masuk 8 kali.
for i in 1 2 3 4 5 6 7 8; do minta 198.51.100.23 /salah >/dev/null; done
# Sepuluh baris SYN dengan alamat asal palsu: hanya baris log,
# tidak ada paket yang dikirim.
for i in 1 2 3 4 5 6 7 8 9 10; do
  echo "syn 198.51.100.53" >> kejadian.log
done
echo "-- keputusan detektor"
python3 detektor.py "$ATURAN" "$MODE"
periksa "halaman utama sesudah keputusan"
if [ "$MODE" = blokir ]; then
  sleep 5
  periksa "5 detik kemudian"
fi
