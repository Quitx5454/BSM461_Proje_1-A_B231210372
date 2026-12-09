"""Adım 1 — Z1 ölçek hesabı (zarf arkası).

Girdiler elle yazılmaz, dosyalardan okunur:
  - kanit/senaryo.txt            ortalama hız, tepe çarpanı, saklama günü
  - kanit/adim01-veri-tanima.txt olay başına ortalama JSON bayt (Kafka'dan ölçülen)
Formül (yönerge Adım 4): olay/s × bayt × 86.400 × saklama günü = saklanan ham veri.
Parquet oranı Adım 6'da ölçülecek; burada yok.

Çalıştırma (depo kökünde): python3 analiz/adim01_olcek.py > kanit/olcek-hesabi.txt
"""
import re
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
kart = (KOK / "kanit/senaryo.txt").read_text()
tanima = (KOK / "kanit/adim01-veri-tanima.txt").read_text()

ort_hiz = int(re.search(r"Ortalama hız\s+saniyede ([\d.]+) istek", kart).group(1).replace(".", ""))
tepe_carpan = int(re.search(r"Tepe yük\s+.*ortalamanın (\d+) katı", kart).group(1))
saklama_gun = int(re.search(r"Saklama\s+ham veri (\d+) gün", kart).group(1))
bayt = float(re.search(r"## Olay başına JSON bayt.*?\n.*?ortalama=([\d.]+)", tanima, re.S).group(1))

GUN_SN = 86_400


def tr(x, ondalik=0):
    s = f"{x:,.{ondalik}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def satir(ad, olcek):
    ort = ort_hiz * olcek
    tepe = ort * tepe_carpan
    gunluk_olay = ort * GUN_SN
    gunluk_bayt = gunluk_olay * bayt
    toplam_bayt = gunluk_bayt * saklama_gun
    return [ad, tr(ort), tr(tepe), tr(ort * bayt / 1e6, 2), tr(tepe * bayt / 1e6, 2), tr(tepe * bayt * 8 / 1e6, 1),
            tr(gunluk_olay), tr(gunluk_bayt / 1e9, 2), tr(toplam_bayt / 1e12, 2), tr(toplam_bayt / 2**40, 2)]


print("Z1 ÖLÇEK HESABI — grup B231210372 · şablon log")
print(f"Kaynak: kanit/senaryo.txt (ortalama {tr(ort_hiz)} olay/s, tepe ×{tepe_carpan}, saklama {saklama_gun} gün)")
print(f"        kanit/adim01-veri-tanima.txt (olay başına ortalama JSON {tr(bayt, 2)} bayt; 3.008 Kafka mesajı, --hiz 50 --sure 60)")
print("Formül: olay/s × bayt × 86.400 × saklama günü. Birimler ondalık: 1 MB = 10^6 B, 1 GB = 10^9 B, 1 TB = 10^12 B; 1 TiB = 2^40 B.")
print("Tepe yalnızca 'en yoğun saat' içindir; günlük ve yıllık hacim ortalama hızla hesaplanır. Sıkıştırma/Parquet yok (Adım 6).")
print()
baslik = ["Ölçek", "Ort. olay/s", "Tepe olay/s", "Ort. MB/s", "Tepe MB/s", "Tepe Mbit/s",
          "Günlük olay", "Günlük ham GB", f"{saklama_gun} gün ham TB", f"{saklama_gun} gün ham TiB"]
satirlar = [baslik, satir("1× (kart)", 1), satir("10×", 10), satir("100×", 100)]
gen = [max(len(r[i]) for r in satirlar) for i in range(len(baslik))]
for i, r in enumerate(satirlar):
    print(" | ".join(h.rjust(g) for h, g in zip(r, gen)))
    if i == 0:
        print("-+-".join("-" * g for g in gen))
