# -*- coding: utf-8 -*-
"""Adım 2 — Z1 ölçek hesabının Parquet oranıyla güncellenmiş hâli (zarf arkası).

Girdiler elle yazılmaz, kanit/ dosyalarından okunur:
  - kanit/senaryo.txt            ortalama hız, tepe çarpanı, saklama günü
  - kanit/adim02-kirli-veri.txt  olay başına ortalama JSON bayt (toplu veri, n = 3.000.000)
  - kanit/adim02-z2-bicim.txt    JSON ve üç kodekli Parquet'in bayt toplamı (aynı 3.000.000 satır)
                                 ve aynı sorgunun ortalama süresi (doğrusal kaba ölçekleme için)
Kapasite kararı (onaylı): Kafka ve akış tepeye, depolama ortalamaya göre planlanır.

Çalıştırma (depo kökünde): python3 analiz/adim02_olcek.py > kanit/olcek-hesabi-v2.txt
"""
import re
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
kart = (KOK / "kanit/senaryo.txt").read_text()
kirli = (KOK / "kanit/adim02-kirli-veri.txt").read_text()
z2 = (KOK / "kanit/adim02-z2-bicim.txt").read_text()

ort_hiz = int(re.search(r"Ortalama hız\s+saniyede ([\d.]+) istek", kart).group(1).replace(".", ""))
tepe_carpan = int(re.search(r"Tepe yük\s+.*ortalamanın (\d+) katı", kart).group(1))
saklama_gun = int(re.search(r"Saklama\s+ham veri (\d+) gün", kart).group(1))
bayt = float(re.search(r"satır \(\\n hariç\): ortalama ([\d.]+)", kirli).group(1))
toplu_satir = int(re.search(r"satır ([\d,]+) · çözülemeyen", kirli).group(1).replace(",", ""))
json_bayt = int(re.search(r"JSON\s+: \d+ dosya · ([\d,]+) bayt", z2).group(1).replace(",", ""))
KODEKLER = ["snappy", "zstd", "gzip"]
pq_bayt = {k: int(re.search(rf"Parquet {k}\s*: \d+ dosya · ([\d,]+) bayt", z2).group(1).replace(",", "")) for k in KODEKLER}
oran = {k: pq_bayt[k] / json_bayt for k in KODEKLER}
sure = {ad: float(re.search(rf"  {re.escape(ad)}\s+([\d.]+) s", z2).group(1))
        for ad in ["JSON (semali)", "Parquet snappy", "Parquet zstd", "Parquet gzip"]}

GUN_SN = 86_400


def tr(x, ondalik=0):
    s = f"{x:,.{ondalik}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def tablo(satirlar):
    gen = [max(len(r[i]) for r in satirlar) for i in range(len(satirlar[0]))]
    for i, r in enumerate(satirlar):
        print(" | ".join(h.rjust(g) for h, g in zip(r, gen)))
        if i == 0:
            print("-+-".join("-" * g for g in gen))


print("Z1 ÖLÇEK HESABI (sürüm 2: Parquet oranıyla) — grup B231210372 · şablon log")
print(f"Kaynak: kanit/senaryo.txt (ortalama {tr(ort_hiz)} olay/s, tepe ×{tepe_carpan}, saklama {saklama_gun} gün)")
print(f"        kanit/adim02-kirli-veri.txt (olay başına ortalama JSON {tr(bayt, 2)} bayt; toplu veri, n = {tr(toplu_satir)})")
print(f"        kanit/adim02-z2-bicim.txt (aynı {tr(toplu_satir)} satır: JSON {tr(json_bayt)} B; "
      + "; ".join(f"Parquet {k} {tr(pq_bayt[k])} B → oran {tr(oran[k], 4)}" for k in KODEKLER) + ")")
print("Formül: olay/s × bayt × 86.400 × gün; Parquet = JSON × ölçülen oran. Birimler ondalık (1 GB = 10^9 B, 1 TB = 10^12 B).")
print("Kapasite (onaylı karar): Kafka ve akış katmanı TEPE hıza, depolama ORTALAMA hıza göre planlanır.")
print("Çoğaltma sütunu: HDFS benzeri 3 kopya varsayımıyla (Z3); nesne deposunda çoğaltmayı sağlayıcı yapar.")

print("\n1) Akış katmanı (tepeye göre)")
s = [["Ölçek", "Tepe olay/s", "Tepe MB/s (JSON)", "Tepe Mbit/s", "RF=3 ile broker yazma MB/s"]]
for ad, k in (("1× (kart)", 1), ("10×", 10), ("100×", 100)):
    tepe = ort_hiz * k * tepe_carpan
    mb = tepe * bayt / 1e6
    s.append([ad, tr(tepe), tr(mb, 2), tr(mb * 8, 1), tr(mb * 3, 2)])
tablo(s)

print(f"\n2) Depolama (ortalamaya göre, {saklama_gun} gün)")
s = [["Ölçek", "Günlük olay", "Günlük JSON GB", "Günlük Parquet GB (snappy/zstd/gzip)",
      f"{saklama_gun} g JSON TB", f"{saklama_gun} g Parquet TB (snappy/zstd/gzip)", "zstd ×3 kopya TB"]]
for ad, k in (("1× (kart)", 1), ("10×", 10), ("100×", 100)):
    gunluk = ort_hiz * k * GUN_SN
    gb = gunluk * bayt / 1e9
    yil = gb * saklama_gun / 1e3
    s.append([ad, tr(gunluk), tr(gb, 2), " / ".join(tr(gb * oran[c], 2) for c in KODEKLER),
              tr(yil, 2), " / ".join(tr(yil * oran[c], 2) for c in KODEKLER), tr(yil * oran["zstd"] * 3, 2)])
tablo(s)

print("\n3) Doğrusal kaba ölçekleme — BU MAKİNEDE (Mac-M2-16GB, Spark local 8 çekirdek) aynı sorgunun süresi")
print(f"   Ölçülen: {tr(toplu_satir)} satırda ortalama süre (kanit/adim02-z2-bicim.txt). Varsayım: süre satır sayısıyla doğrusal.")
print("   Bu bir ölçüm değil, ölçümden türetilmiş tahmindir; disk, bellek ve ağ sınırları doğrusallığı bozar.")
s = [["Ölçek", "Biçim", "1 günlük veri (s)", f"{saklama_gun} günlük veri (saat)"]]
for ad, k in (("1× (kart)", 1), ("10×", 10), ("100×", 100)):
    gunluk = ort_hiz * k * GUN_SN
    for b in ["JSON (semali)", "Parquet zstd"]:
        g = sure[b] * gunluk / toplu_satir
        s.append([ad, b, tr(g, 0), tr(g * saklama_gun / 3600, 1)])
tablo(s)
