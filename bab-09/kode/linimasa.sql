-- Urutan kejadian satu alamat dari ketiga log (waktu dalam UTC).
.mode column
SELECT waktu, sumber, akun, aksi, hasil FROM peristiwa
WHERE ip = '198.51.100.23' AND aksi <> 'port 443'
  AND aksi <> 'POST /masuk'
ORDER BY waktu;
