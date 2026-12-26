#!/bin/sh
# Jaringan pemasok rekaan di ruang nama yang terisolasi.
# Jalankan: unshare -Urnm sh pemasok.sh datar|segmen
MODE=$1
PATH=$PATH:/usr/sbin:/sbin
case "$MODE" in
  datar|segmen) ;;
  *) echo "Mode harus datar atau segmen"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urnm"
  exit 1
fi
for F in layanan.py segmen.nft; do
  [ -r "$F" ] || { echo "Berkas tidak ditemukan: $F"; exit 1; }
done
mount -t tmpfs tmpfs /run || { echo "BERHENTI: /run gagal"; exit 1; }
PID=
trap 'kill $PID 2>/dev/null; wait 2>/dev/null' EXIT
ip netns add router

# tambah NAMA GERBANG ALAMAT   menyambungkan satu mesin ke router
tambah() {
  ip netns add "$1"
  ip link add "ke-$1" type veth peer name "dari-$1"
  ip link set "ke-$1" netns router
  ip link set "dari-$1" netns "$1"
  ip -n router addr add "$2" dev "ke-$1"
  ip -n router link set "ke-$1" up
  ip -n "$1" addr add "$3" dev "dari-$1"
  ip -n "$1" link set "dari-$1" up
  ip -n "$1" route add default via "${2%/*}"
}
tambah pemasok  198.51.100.1/25   198.51.100.30/25
tambah luar     198.51.100.129/25 198.51.100.200/25
tambah pesanan  192.0.2.1/24      192.0.2.30/24
tambah keuangan 203.0.113.1/24    203.0.113.40/24
ip netns exec router sysctl -qw net.ipv4.ip_forward=1
for N in luar pesanan keuangan; do
  RUANG=bab10 ip netns exec "$N" python3 layanan.py &
  PID="$PID $!"
done
sleep 1

# coba DARI KE ALAMAT   mencetak kode jawaban; 000 berarti buntu
coba() {
  K=$(ip netns exec "$1" curl -s -m 2 -o /dev/null \
    -w '%{http_code}' "http://$3:8080/")
  printf '  %-9s ke %-9s %s\n' "$1" "$2" "$K"
}
echo "== jaringan: $MODE =="
if [ "$MODE" = segmen ]; then
  ip netns exec router nft -f segmen.nft || exit 1
fi
coba pemasok pesanan 192.0.2.30
coba pemasok keuangan 203.0.113.40
coba pesanan keuangan 203.0.113.40
coba keuangan luar 198.51.100.200
echo "-- pesanan mengirim berkas rekaan ke luar"
HASIL=$(printf 'data rekaan\n' | ip netns exec pesanan curl -s -m 2 \
  --data-binary @- http://198.51.100.200:8080/)
echo "  ${HASIL:-tidak terkirim}"
if [ "$MODE" = segmen ]; then
  echo "-- paket yang dibuang"
  ip netns exec router nft list ruleset | grep counter
fi
