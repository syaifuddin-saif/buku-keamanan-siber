#!/bin/sh
# Menyalakan sumber, titik keputusan, dan titik penegakan.
# Jalankan: sh jalan.sh 1|2   (banyaknya titik keputusan)
case "$1" in
  1) DAFTAR=8182 ;;
  2) DAFTAR="8182 8183" ;;
  *) echo "Pakai: sh jalan.sh 1|2"; exit 1 ;;
esac
PATH=$PATH:/usr/sbin:/sbin
[ -r kerja/publik.pem ] || {
  echo "Token belum ada. Jalankan python3 terbit.py"; exit 1; }
if ss -ltnH | grep -qE '127\.0\.0\.1:818[1-4] '; then
  echo "Port 8181 sampai 8184 masih dipakai"; exit 1
fi
PID=
trap 'kill $PID 2>/dev/null; wait 2>/dev/null; echo selesai' EXIT
trap 'exit 0' INT TERM
python3 sumber.py &
PID=$!
for P in $DAFTAR; do
  python3 keputusan.py "$P" &
  PID="$PID $!"
  echo $! > "kerja/$P.pid"
done
nginx -p "$PWD/" -c penegak.conf -e kerja/galat.log &
PID="$PID $!"
echo "Siap di 127.0.0.1:8181 dengan $1 titik keputusan"
echo "Tekan Ctrl+C untuk berhenti"
wait
