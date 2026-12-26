#!/bin/sh
# Jaringan gedung rekaan di ruang nama yang terisolasi.
# Jalankan: unshare -Urnm sh gedung.sh datar|dibatasi|perantara
MODE=$1
PATH=$PATH:/usr/sbin:/sbin
case "$MODE" in
  datar) ;;
  dibatasi) DAFTAR=kebutuhan.json ;;
  perantara) DAFTAR=kebutuhan-perantara.json ;;
  *) echo "Mode harus datar, dibatasi, atau perantara"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urnm"
  exit 1
fi
for F in pompa.py perantara.py kirim.py susun.py $DAFTAR; do
  [ -r "$F" ] || { echo "Berkas tidak ditemukan: $F"; exit 1; }
done
mount -t tmpfs tmpfs /run || { echo "BERHENTI: /run gagal"; exit 1; }
PID=
trap 'kill $PID 2>/dev/null; wait 2>/dev/null' EXIT
ip netns add router

# tambah NAMA NOMOR   menyambungkan satu perangkat ke router
tambah() {
  ip netns add "$1"
  ip link add "ke-$1" type veth peer name "dari-$1"
  ip link set "ke-$1" netns router
  ip link set "dari-$1" netns "$1"
  ip -n router addr add "10.30.$2.1/24" dev "ke-$1"
  ip -n router link set "ke-$1" up
  ip -n "$1" addr add "10.30.$2.10/24" dev "dari-$1"
  ip -n "$1" link set "dari-$1" up
  ip -n "$1" route add default via "10.30.$2.1"
}
tambah kamera 1
tambah perekam 2
tambah pompa 3
tambah operator 4
tambah perantara 5
ip netns exec router sysctl -qw net.ipv4.ip_forward=1
for N in pompa perantara; do
  RUANG=bab12 ip netns exec "$N" python3 "$N.py" &
  PID="$PID $!"
done
sleep 1
if [ "$MODE" != datar ]; then
  python3 susun.py "$DAFTAR" > /run/gedung.nft || exit 1
  ip netns exec router nft -f /run/gedung.nft || exit 1
fi

# coba DARI NOMOR PERINTAH...   mengirim satu perintah
coba() {
  DARI=$1; TUJUAN=10.30.$2.10; shift 2
  J=$(RUANG=bab12 ip netns exec "$DARI" \
    python3 kirim.py "$TUJUAN" "$@")
  printf '  %-9s %-11s %-9s %s\n' "$DARI" "$TUJUAN" "$*" "$J"
}
echo "== jaringan: $MODE =="
coba kamera 3 BACA
coba kamera 3 TULIS 99
if [ "$MODE" = perantara ]; then
  coba operator 3 BACA
  coba operator 5 BACA
  coba operator 5 TULIS 60
else
  coba operator 3 BACA
  coba operator 3 TULIS 60
fi
if [ "$MODE" != datar ]; then
  printf '  paket dibuang:'
  ip netns exec router nft list ruleset | awk '/counter/{print " " $3}'
fi
