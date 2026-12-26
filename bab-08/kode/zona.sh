#!/bin/sh
# Tiga zona rekaan dan satu firewall, semuanya di ruang terisolasi.
# Jalankan: unshare -Urn sh zona.sh ATURAN KEGIATAN [TABEL_UJI]
# KEGIATAN: ack (Praktik 8.1), uji (8.2), atau ftp (8.3)
ATURAN=$1
KEGIATAN=$2
TABEL=${3:-uji.txt}
PATH=$PATH:/usr/sbin:/sbin
case "$KEGIATAN" in
  ack|uji|ftp) ;;
  *) echo "Kegiatan harus ack, uji, atau ftp"; exit 1 ;;
esac
if ip -o link | grep -qv ': lo:'; then
  echo "DITOLAK: ada antarmuka lain. Awali dengan unshare -Urn"
  exit 1
fi

# Setiap zona adalah ruang nama jaringan tersendiri.
unshare -n sleep 60 & LUAR=$!
unshare -n sleep 60 & DMZ=$!
unshare -n sleep 60 & LAN=$!
PROSES="$LUAR $DMZ $LAN"
trap 'kill $PROSES 2>/dev/null' EXIT
sleep 0.5

di() { P=$1; shift; nsenter -t "$P" -n "$@"; }

# sambung PID NAMA ALAMAT_FIREWALL ALAMAT_ZONA...
sambung() {
  PID=$1; NAMA=$2; GW=$3; shift 3
  ip link add "$NAMA" type veth peer name "$NAMA-s"
  ip link set "$NAMA-s" netns "$PID"
  ip addr add "$GW/24" dev "$NAMA"
  ip link set "$NAMA" up
  for A in "$@"; do di "$PID" ip addr add "$A/24" dev "$NAMA-s"; done
  di "$PID" ip link set lo up
  di "$PID" ip link set "$NAMA-s" up
  di "$PID" ip route add default via "$GW"
}
sambung $LUAR luar 198.51.100.1 198.51.100.2 198.51.100.53
sambung $DMZ dmz 192.0.2.1 192.0.2.10
sambung $LAN lan 203.0.113.1 203.0.113.20 203.0.113.9 203.0.113.50
echo 1 > /proc/sys/net/ipv4/ip_forward

if ! nft -f "$ATURAN"; then
  echo "BERHENTI: aturan gagal dimuat"
  exit 1
fi
echo "== aturan: $ATURAN =="

# layani PID PORT...   menjalankan layanan contoh di sebuah zona
layani() {
  P=$1; shift
  nsenter -t "$P" -n python3 layanan.py "$@" & PROSES="$PROSES $!"
}

# coba ZONA ASAL TUJUAN PROTOKOL PORT   mencetak lolos atau tertahan
coba() {
  case "$1" in luar) P=$LUAR ;; dmz) P=$DMZ ;; lan) P=$LAN ;; esac
  if [ "$4" = udp ]; then OPSI=-nu; else OPSI=-n; fi
  J=$(echo halo | di "$P" timeout 2 nc $OPSI -w 1 -s "$2" "$3" "$5" \
    2>/dev/null)
  if [ -n "$J" ]; then echo lolos; else echo tertahan; fi
}

hitung() { nft list ruleset | grep -o 'counter.*'; }

case "$KEGIATAN" in
ack)
  layani $LUAR 80/tcp
  layani $LAN 5432/tcp
  sleep 1
  echo "web dari LAN: $(coba lan 203.0.113.20 198.51.100.2 tcp 80)"
  di $LUAR python3 ack.py
  echo "-- penghitung aturan"
  hitung
  ;;
uji)
  layani $LUAR 25/tcp 80/tcp 443/tcp 53/tcp 198.51.100.53:53/udp
  layani $DMZ 22/tcp 80/tcp 443/tcp
  layani $LAN 22/tcp 5432/tcp
  sleep 1
  BEDA=0
  while read -r NO ZONA ASAL TUJUAN PROTO PORT HARAP; do
    case "$NO" in ''|'#'*) continue ;; esac
    HASIL=$(coba "$ZONA" "$ASAL" "$TUJUAN" "$PROTO" "$PORT" </dev/null)
    if [ "$HASIL" = "$HARAP" ]; then TANDA=sesuai
    else TANDA=BEDA; BEDA=$((BEDA + 1)); fi
    printf '%-3s %-4s ke %-13s %s/%-5s %-9s %s\n' "$NO" "$ZONA" \
      "$TUJUAN" "$PROTO" "$PORT" "$HASIL" "$TANDA"
  done < "$TABEL"
  echo "Berbeda dari kebijakan: $BEDA"
  ;;
ftp)
  nsenter -t $LUAR -n python3 ftp-server.py & PROSES="$PROSES $!"
  sleep 1
  for MODE in aktif pasif; do
    echo "-- mode $MODE; SYN yang tiba di firewall:"
    timeout 5 tcpdump -Z root -l -nn -t -i any -Q in \
      'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn' 2>/dev/null |
      grep --line-buffered IP | cut -d, -f1 & REKAM=$!
    sleep 1
    HASIL=$(di $LAN python3 ftp-klien.py $MODE)
    wait $REKAM
    echo "$HASIL"
  done
  ;;
esac
