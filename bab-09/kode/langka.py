# Menghitung peringatan pada kejadian yang jarang (subbab 9.3).
# Pakai: python3 langka.py PERISTIWA SERANGAN SENSITIVITAS SALAH
import sys

if len(sys.argv) != 5:
    sys.exit("Contoh: python3 langka.py 10000 10 0.90 0.01")
peristiwa, serangan = int(sys.argv[1]), int(sys.argv[2])
sensitivitas, salah = float(sys.argv[3]), float(sys.argv[4])
biasa = peristiwa - serangan
tp = round(serangan * sensitivitas)
fp = round(biasa * salah)
fn, tn = serangan - tp, biasa - fp
print(f"TP {tp}  FP {fp}  FN {fn}  TN {tn}")
print(f"peringatan   : {tp + fp}")
print(f"presisi      : {tp / (tp + fp):.1%}")
print(f"sensitivitas : {tp / serangan:.1%}")
print(f"akurasi      : {(tp + tn) / peristiwa:.1%}")
