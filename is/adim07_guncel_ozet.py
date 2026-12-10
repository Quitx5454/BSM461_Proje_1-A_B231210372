# -*- coding: utf-8 -*-
"""Mevcut Delta log_olay son sürümünden Z10 için özetler; tabloya yazmaz."""
import csv
import argparse
import json
import sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
import hat_ortak as H
sys.path.insert(0, "/kit/analiz")
from olcum import ekle

ap = argparse.ArgumentParser()
ap.add_argument('--onek', default='adim07', help='kanit dosyaları için yeni önek')
args = ap.parse_args()
if not args.onek or not all(c.isascii() and (c.isalnum() or c == '-') for c in args.onek):
    ap.error('önek yalnızca ASCII harf, rakam ve tire içermeli')
paths = [Path('/kit/kanit') / (args.onek + '-t1.csv'), Path('/kit/kanit') / (args.onek + '-t2.csv')]
meta_path = Path('/kit/kanit') / (args.onek + '-surum.json')
if any(p.exists() for p in paths + [meta_path]):
    raise SystemExit("Çıktı zaten var; kanıtların üzerine yazılmaz")
spark = SparkSession.builder.appName("z10-guncel-ozet").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
H.oturum_ayarla(spark)
events = spark.read.format("delta").load(H.TABLO_OLAY)
version = spark.sql("DESCRIBE HISTORY delta.`" + H.TABLO_OLAY + "`").select("version").first()[0]
t1 = H.t1_sorgu(events).collect()
t2 = (events.groupBy(F.coalesce("yol_norm", F.lit("(bilinmiyor)")).alias("yol_norm"))
      .agg(F.count("*").alias("istek"), F.count("durum").alias("durumlu_istek"),
           F.sum(F.when(F.col("durum").between(500, 599), 1).otherwise(0)).alias("hata_5xx"))
      .orderBy(F.desc("hata_5xx"), "yol_norm").collect())
condition = "log_olay Delta v" + str(version) + "; TR saati; guncel temiz tablo; " + args.onek
ekle("adim-07", "Z10 log_olay surumu", condition, 1, version, "surum")
total = sum(row["istek"] for row in t2)
ekle("adim-07", "Z10 temiz olay toplam", condition, 1, total, "kayit")
with meta_path.open("x", encoding="utf-8") as out:
    json.dump({"version": version, "temiz_olay": total}, out)
for path, rows in zip(paths, (t1, t2)):
    with path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].asDict().keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(row.asDict() for row in rows)
for row in t1:
    for field in ("gun_sayisi", "toplam_istek", "ortalama_istek", "en_az", "en_cok"):
        ekle("adim-07", "Z10 saat " + str(row["saat_tr"]) + " " + field, condition, 1, row[field], "istek" if field != "gun_sayisi" else "gun")
for row in t2:
    for field in ("istek", "durumlu_istek", "hata_5xx"):
        ekle("adim-07", "Z10 yol " + row["yol_norm"] + " " + field, condition, 1, row[field], "istek")
print("Z10 güncel özet: Delta sürümü", version, "temiz kayıt", total, "saat grubu", len(t1), "yol grubu", len(t2), flush=True)
spark.stop()
