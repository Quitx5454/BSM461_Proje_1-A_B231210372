# -*- coding: utf-8 -*-
"""Adım 2 (Z2, Z4) — S3'teki bir önekin dosya envanteri: kaç dosya, toplam ve ortalama boyut,
bölüm (tarih=…) klasörü başına dosya sayısı. İsteğe bağlı: listeleme süresi (1 ısınma + 3 tekrar).

Çalıştırma (araclar kapsayıcısında):
  python analiz/adim02_s3_envanter.py ham/log/ islenmis/log/ tablolar/log/
  python analiz/adim02_s3_envanter.py islenmis/log/ --kaydet "kosul metni" --listeleme
Veri dosyası sayılan: .jsonl / .json (ham) ve .parquet. _SUCCESS, .crc ve _delta_log ayrı sayılır.
"""
import argparse
import collections
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import olcum  # noqa: E402

sys.path.insert(0, "/kit/araclar")
from ortak import s3  # noqa: E402  (kitin S3 istemcisi: http://s3:8333)


def listele(istemci, kova, onek):
    nesneler, istek = [], 0
    for sayfa in istemci.get_paginator("list_objects_v2").paginate(Bucket=kova, Prefix=onek):
        istek += 1
        nesneler.extend(sayfa.get("Contents", []))
    return nesneler, istek


def tur(anahtar):
    ad = anahtar.rsplit("/", 1)[-1]
    if "/_delta_log/" in anahtar:
        return "delta_log"
    if ad.endswith(".parquet"):
        return "parquet"
    if ad.endswith(".jsonl") or ad.endswith(".json"):
        return "json"
    return "diger"   # _SUCCESS, .crc …


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("onekler", nargs="+", help="kova/onek/ biçiminde, ör. ham/log/")
    ap.add_argument("--kaydet", help="ölçümleri olcumler.csv'ye bu koşul metniyle yaz")
    ap.add_argument("--adim", default="adim-02")
    ap.add_argument("--listeleme", action="store_true", help="listeleme süresini de ölç (1 ısınma + 3 tekrar)")
    ap.add_argument("--ayrinti", action="store_true", help="her veri dosyasını boyutuyla yaz")
    a = ap.parse_args()
    istemci = s3()

    for yol in a.onekler:
        kova, onek = yol.split("/", 1)
        nesneler, istek = listele(istemci, kova, onek)
        gruplar = collections.defaultdict(list)
        for o in nesneler:
            gruplar[tur(o["Key"])].append(o)
        veri = gruplar.get("parquet", []) + gruplar.get("json", [])
        boyutlar = [o["Size"] for o in veri]
        bolum = collections.Counter()
        for o in veri:
            parca = [p for p in o["Key"][len(onek):].split("/")[:-1] if "=" in p]
            bolum["/".join(parca) or "(kök)"] += 1

        print(f"\n== s3://{yol}")
        print(f"   bütün nesneler: {len(nesneler)}   (LIST isteği: {istek})")
        for t, liste in sorted(gruplar.items()):
            print(f"   {t:10s}: {len(liste):5d} dosya, {sum(o['Size'] for o in liste):,} bayt")
        if boyutlar:
            print(f"   VERİ DOSYASI: {len(boyutlar)} dosya · toplam {sum(boyutlar):,} bayt "
                  f"({sum(boyutlar)/1e6:.2f} MB) · ortalama {statistics.mean(boyutlar)/1e6:.3f} MB · "
                  f"en küçük {min(boyutlar):,} · en büyük {max(boyutlar):,} bayt")
            print(f"   bölüm klasörü: {len(bolum)} · klasör başına dosya: en az {min(bolum.values())}, "
                  f"en çok {max(bolum.values())}")
            for b, n in sorted(bolum.items()):
                tb = sum(o["Size"] for o in veri if f"/{b}/" in "/" + o["Key"][len(onek):])
                print(f"     {b:22s} {n:4d} dosya  {tb:>13,} bayt")
            if a.ayrinti:
                for o in sorted(veri, key=lambda o: o["Key"]):
                    print(f"     {o['Size']:>12,}  {o['Key']}")

        if a.kaydet and boyutlar:
            k = f"s3://{yol}; {a.kaydet}"
            olcum.ekle(a.adim, "Veri dosyasi sayisi", k, 1, len(boyutlar), "dosya")
            olcum.ekle(a.adim, "Veri dosyalari toplam boyut", k, 1, sum(boyutlar), "bayt")
            olcum.ekle(a.adim, "Veri dosyasi ortalama boyut", k, 1, round(statistics.mean(boyutlar)), "bayt")
            olcum.ekle(a.adim, "Bolum klasoru sayisi", k, 1, len(bolum), "klasor")
            if gruplar.get("delta_log"):
                olcum.ekle(a.adim, "_delta_log dosya sayisi", k, 1, len(gruplar["delta_log"]), "dosya")

        if a.listeleme:
            isn, tek, _ = olcum.sure_olc(lambda: listele(istemci, kova, onek))
            print(f"   listeleme süresi: ısınma {isn[0]*1000:.1f} ms · tekrarlar "
                  f"{', '.join(f'{t*1000:.1f}' for t in tek)} ms · ort {statistics.mean(tek)*1000:.1f} ms")
            if a.kaydet:
                kk = f"s3://{yol}; {len(nesneler)} nesne; {istek} LIST istegi; boto3 list_objects_v2; {a.kaydet}"
                olcum.sure_yaz(a.adim, "S3 oneki listeleme suresi", kk, isn, tek, basamak=4)


if __name__ == "__main__":
    main()
