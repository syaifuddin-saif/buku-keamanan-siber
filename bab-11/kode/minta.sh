#!/bin/sh
# Pakai: sh minta.sh TOKEN|- JALUR [pilihan curl tambahan]
[ $# -ge 2 ] || { echo "Pakai: sh minta.sh TOKEN|- JALUR"; exit 1; }
NAMA=$1; JALUR=$2; shift 2
if [ "$NAMA" != - ]; then
  F=kerja/$NAMA.token
  [ -r "$F" ] || { echo "Token tidak ada: $NAMA"; exit 1; }
  set -- -H "Authorization: Bearer $(cat "$F")" "$@"
fi
ISI=$(curl -s -m 5 -w '\n%{http_code}' "$@" \
  "http://127.0.0.1:8181$JALUR")
KODE=$(printf '%s\n' "$ISI" | tail -n 1)
[ "$KODE" = 200 ] && PESAN=$(printf '%s\n' "$ISI" | head -n 1)
printf '%-7s %-10s %s %s\n' "$NAMA" "$JALUR" "$KODE" "$PESAN"
