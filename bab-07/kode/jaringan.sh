#!/bin/sh
# Empat simpul rekaan di dalam ruang nama jaringan yang terisolasi.
# Jalankan: unshare -Urn sh jaringan.sh 0    (nilai rp_filter: 0, 1, 2)
MODE=${1:-0}
case "$MODE" in
  0|1|2) ;;
  *) echo "Nilai rp_filter harus 0, 1, atau 2"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urn"
  exit 1
fi
TUJUAN=203.0.113.2
PALSU=192.0.2.9
REKAM=$(mktemp -d)

# Setiap simpul adalah ruang nama jaringan tersendiri.
unshare -n sleep 30 & PENGIRIM=$!
unshare -n sleep 30 & SASARAN=$!
unshare -n sleep 30 & PEMILIK=$!
trap 'kill $PENGIRIM $SASARAN $PEMILIK 2>/dev/null; rm -r "$REKAM"' EXIT
sleep 0.5

# sambung PID ANTARMUKA ALAMAT_ROUTER ALAMAT_SIMPUL
sambung() {
  ip link add "$2" type veth peer name "$2-s"
  ip link set "$2-s" netns "$1"
  ip addr add "$3/24" dev "$2"
  ip link set "$2" up
  nsenter -t "$1" -n ip addr add "$4/24" dev "$2-s"
  nsenter -t "$1" -n ip link set "$2-s" up
  nsenter -t "$1" -n ip route add default via "$3"
}
ip link set lo up
sambung $PENGIRIM asal 198.51.100.1 198.51.100.2
sambung $SASARAN tuju 203.0.113.1 $TUJUAN
sambung $PEMILIK milik 192.0.2.1 $PALSU
# Pengirim memakai alamat yang bukan miliknya.
nsenter -t $PENGIRIM -n ip addr add $PALSU/32 dev asal-s

echo 1 > /proc/sys/net/ipv4/ip_forward
echo 0 > /proc/sys/net/ipv4/conf/all/rp_filter
echo "$MODE" > /proc/sys/net/ipv4/conf/asal/rp_filter

rekam() {
  nsenter -t "$1" -n timeout 5 tcpdump -Z root -l -nn -t \
    -i "$2" icmp > "$REKAM/$2" 2>/dev/null &
}
rekam $SASARAN tuju-s
rekam $PEMILIK milik-s
sleep 1

echo "== rp_filter pada router: $MODE =="
for SUMBER in 198.51.100.2 $PALSU; do
  printf 'ping dari %-13s' "$SUMBER"
  nsenter -t $PENGIRIM -n ping -c 1 -W 1 -I "$SUMBER" $TUJUAN |
    grep -o '[0-9]* received'
done
sleep 3.5
echo "-- terekam di sasaran, $TUJUAN"
cut -d, -f1 "$REKAM/tuju-s"
echo "-- terekam di pemilik alamat, $PALSU"
cut -d, -f1 "$REKAM/milik-s"
