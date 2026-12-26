-- Alamat yang pernah dibuang firewall, lalu berhasil masuk portal.
.mode list
SELECT ip FROM peristiwa WHERE sumber = 'fw' AND hasil = 'buang'
INTERSECT
SELECT ip FROM peristiwa WHERE sumber = 'auth' AND hasil = 'berhasil';
