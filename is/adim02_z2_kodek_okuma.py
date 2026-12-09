# -*- coding: utf-8 -*-
"""Adım 2 · Z2 — kodeklerin okuma süresi, sıra etkisi giderilerek.

adim02_z2_bicim.py kodekleri hep aynı sırayla (snappy → zstd → gzip) ölçtü; fark küçük olduğu için
sıranın (JIT ısınması, önbellek) sonucu etkileyip etkilemediği belli değil. Burada:
  • önce üç kodek birer kez ısınma olarak okunur (sayılmaz),
  • sonra 3 tur yapılır; her turda sıra döndürülür (snappy-zstd-gzip, zstd-gzip-snappy, gzip-snappy-zstd),
  • iki sorgu ölçülür: S1 = 5xx'i yol_norm'a göre say (2 sütun okur), S2 = bütün sütunları okuyan toplama.

Çalıştırma: docker compose exec -T spark spark-submit is/adim02_z2_kodek_okuma.py
"""
import statistics
import sys
import time

sys.path.insert(0, "/kit/analiz")
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ADIM = "adim-02"
DENEY = "s3a://islenmis/deney/z2/"
KODEKLER = ["snappy", "zstd", "gzip"]

spark = (SparkSession.builder.appName("adim02-z2-kodek-okuma")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")


def s1(df):
    return (df.filter(F.col("durum") >= 500)
              .select(F.regexp_replace(F.col("yol"), r"/[0-9]+(?=/|$)", "/{id}").alias("yol_norm"))
              .groupBy("yol_norm").count().collect())


def s2(df):
    return df.agg(F.count(F.lit(1)), F.max("olay_zamani"),
                  F.sum(F.length("ip")), F.sum(F.length("yontem")), F.sum(F.length("yol")),
                  F.sum("durum"), F.sum("bayt"), F.sum("sure_ms"), F.sum(F.length("ajan"))).collect()


SORGULAR = {"S1 5xx/yol_norm (2 sutun)": s1, "S2 butun sutunlar toplama (8 sutun)": s2}
SIRALAR = [KODEKLER[i:] + KODEKLER[:i] for i in range(3)]


def olc(k, fn):
    t0 = time.perf_counter()
    sonuc = fn(spark.read.parquet(DENEY + k + "/"))
    return time.perf_counter() - t0, sonuc


for ad, fn in SORGULAR.items():
    print(f"\n== {ad}")
    isinma = {k: olc(k, fn)[0] for k in KODEKLER}
    sure = {k: [] for k in KODEKLER}
    sonuc = {}
    for tur, sira in enumerate(SIRALAR, 1):
        for k in sira:
            dt, sonuc[k] = olc(k, fn)
            sure[k].append(dt)
        print(f"  tur {tur} sıra {'-'.join(sira)}: " + " · ".join(f"{k} {sure[k][-1]:.3f}" for k in sira))
    ayni = all(sorted(map(tuple, sonuc[k]), key=str) == sorted(map(tuple, sonuc["snappy"]), key=str) for k in KODEKLER)
    for k in KODEKLER:
        kosul = f"Parquet {k}; {ad}; sira dondurmeli 3 tur; once 3 kodek birer kez isinma"
        ort = olcum.sure_yaz(ADIM, "Z2 kodek okuma suresi (sira dondurmeli)", kosul, [isinma[k]], sure[k])
        print(f"  {k:6s}: ısınma {isinma[k]:.3f} · tekrarlar {', '.join(f'{t:.3f}' for t in sure[k])} · "
              f"ort {ort:.3f} s · stdev {statistics.stdev(sure[k]):.3f}")
    print(f"  üç kodekte sonuç aynı mı? {'EVET' if ayni else 'HAYIR'}")
spark.stop()
