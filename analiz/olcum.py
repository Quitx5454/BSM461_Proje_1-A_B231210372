# -*- coding: utf-8 -*-
"""kanit/olcumler.csv dosyasına ölçüm satırı ekleyen küçük yardımcı (kalıcı kural 1).

Sütunlar: tarih, adim, ne_olculdu, kosul, tekrar_no, deger, birim, makine
Hem ana makinede (python3) hem kapsayıcılarda (/kit/analiz) çalışır.
Makine adı MAKINE ortam değişkeninden okunur; yoksa bu bilgisayarın adı (Mac-M2-16GB).
"""
import csv
import datetime
import os
import statistics
import time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(KOK, "kanit", "olcumler.csv")
MAKINE = os.environ.get("MAKINE", "Mac-M2-16GB")
TR = datetime.timezone(datetime.timedelta(hours=3))   # Türkiye UTC+3 (kapsayıcılar UTC'de çalışıyor)


def simdi():
    return datetime.datetime.now(TR).strftime("%Y-%m-%d %H:%M")


def ekle(adim, ne, kosul, tekrar, deger, birim):
    with open(CSV, "a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerow(
            [simdi(), adim, ne, kosul, tekrar, deger, birim, MAKINE])


def sure_olc(fn, tekrar=3, isinma=1):
    """fn'i önce `isinma` kez (sayılmaz), sonra `tekrar` kez çalıştırır.
    Dönüş: (isinma_sureleri, tekrar_sureleri, son_sonuc). Süreler saniye."""
    isinma_s, tekrar_s, sonuc = [], [], None
    for i in range(isinma + tekrar):
        t0 = time.perf_counter()
        sonuc = fn()
        dt = time.perf_counter() - t0
        (isinma_s if i < isinma else tekrar_s).append(dt)
    return isinma_s, tekrar_s, sonuc


def sure_yaz(adim, ne, kosul, isinma_s, tekrar_s, basamak=3):
    """Isınma ve tekrar sürelerini, ayrıca tekrarların ortalamasını CSV'ye yazar."""
    for s in isinma_s:
        ekle(adim, ne, kosul + "; isinma (sayilmaz)", "isinma", round(s, basamak), "s")
    for i, s in enumerate(tekrar_s, 1):
        ekle(adim, ne, kosul, i, round(s, basamak), "s")
    ort = statistics.mean(tekrar_s)
    ekle(adim, ne, kosul + f"; {len(tekrar_s)} tekrarin ortalamasi", "ort", round(ort, basamak), "s")
    return ort
