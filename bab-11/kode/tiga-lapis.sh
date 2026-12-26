#!/bin/sh
# Aplikasi tiga lapis rekaan di ruang nama yang terisolasi.
# Jalankan: unshare -Urnm sh tiga-lapis.sh datar|mikro
MODE=$1
PATH=$PATH:/usr/sbin:/sbin
case "$MODE" in
  datar|mikro) ;;
  *) echo "Mode harus datar atau mikro"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urnm"
  exit 1
fi
for F in layanan.py mikro.nft; do
  [ -r "$F" ] || { echo "Berkas tidak ditemukan: $F"; exit 1; }
done
mount -t tmpfs tmpfs /run || { echo "BERHENTI: /run gagal"; exit 1; }
PID=
trap 'kill $PID 2>/dev/null; wait 2>/dev/null' EXIT
ip netns add router

# tambah NAMA NOMOR   menyambungkan satu mesin ke router
tambah() {
  ip netns add "$1"
  ip link add "ke-$1" type veth peer name "dari-$1"
  ip link set "ke-$1" netns router
  ip link set "dari-$1" netns "$1"
  ip -n router addr add "10.20.$2.1/24" dev "ke-$1"
  ip -n router link set "ke-$1" up
  ip -n "$1" addr add "10.20.$2.10/24" dev "dari-$1"
  ip -n "$1" link set "dari-$1" up
  ip -n "$1" route add default via "10.20.$2.1"
}
tambah web 1
tambah aplikasi 2
tambah data 3
tambah pintu 9
ip netns exec router sysctl -qw net.ipv4.ip_forward=1
for N in web aplikasi data; do
  RUANG=bab11 ip netns exec "$N" python3 layanan.py &
  PID="$PID $!"
done
sleep 1

# lindungi MESIN ASAL   memasang aturan di mesin itu sendiri
lindungi() {
  ip netns exec "$1" nft -D "ASAL=$2" -f mikro.nft || exit 1
}
if [ "$MODE" = mikro ]; then
  lindungi web 10.20.9.10
  lindungi aplikasi 10.20.1.10
  lindungi data 10.20.2.10
fi

# coba DARI KE NOMOR   mencetak kode jawaban; 000 berarti buntu
coba() {
  K=$(ip netns exec "$1" curl -s -m 1 -o /dev/null \
    -w '%{http_code}' "http://10.20.$3.10:8080/")
  printf '  %-9s ke %-9s %s\n' "$1" "$2" "$K"
  [ "$K" = 200 ] && BUKA=$((BUKA + 1))
}
BUKA=0
echo "== jaringan: $MODE =="
coba web aplikasi 2
coba web data 3
coba aplikasi web 1
coba aplikasi data 3
coba data web 1
coba data aplikasi 2
echo "  arah terbuka: $BUKA dari 6"
coba pintu web 1
if [ "$MODE" = mikro ]; then
  for N in web aplikasi data; do
    printf '  dibuang di %-9s' "$N"
    ip netns exec "$N" nft list ruleset | awk '/counter/{print $3}'
  done
fi
