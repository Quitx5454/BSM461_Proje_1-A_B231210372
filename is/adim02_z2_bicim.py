# -*- coding: utf-8 -*-
"""Adım 2 · Z2 (dosya biçimi) — JSON ile Parquet (snappy / zstd / gzip) karşılaştırması.

Ne yapar:
  1. Ham JSON'u (s3a://ham/log/) elle verilen şemayla okur ve aynı satırları (3.000.000; kirli ve tekrarlar
     dahil — biçim karşılaştırmasında içerik aynı kalsın diye temizlik yok) üç kodekle Parquet'e yazar:
     s3a://islenmis/deney/z2/<kodek>/tarih=…/  (gün başına tek dosya; JSON'daki düzenle aynı).
     Yazma süresi: 1 ısınma + 3 tekrar.
  2. Aynı sorguyu ("5xx olaylarını yol_norm'a göre say, çoktan aza") JSON (şemalı), JSON (şema çıkarımlı)
     ve üç Parquet üzerinde çalıştırır: 1 ısınma + 3 tekrar. Sonuçların birebir aynı olduğunu denetler.
  3. Boyutları (yalnızca .parquet / .jsonl dosyaları) Hadoop FS ile ölçer; explain çıktısını kaydeder.

Çalıştırma: docker compose exec -T spark spark-submit is/adim02_z2_bicim.py
Ölçümler kanit/olcumler.csv'ye, explain kanit/adim02-explain-z2.txt'ye yazılır.
"""
import statistics
import sys

sys.path.insert(0, "/kit/analiz")
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F, types as T  # noqa: E402

ADIM = "adim-02"
HAM = "s3a://ham/log/"
DENEY = "s3a://islenmis/deney/z2/"
KODEKLER = ["snappy", "zstd", "gzip"]
SEMA = T.StructType([
    T.StructField("olay_zamani", T.StringType()),
    T.StructField("ip", T.StringType()),
    T.StructField("yontem", T.StringType()),
    T.StructField("yol", T.StringType()),
    T.StructField("durum", T.LongType()),
    T.StructField("bayt", T.LongType()),
    T.StructField("sure_ms", T.DoubleType()),
    T.StructField("ajan", T.StringType()),
])
# Onaylı karar 2: sayısal kimlik içeren yol parçası {id} olur (/urun/12 → /urun/{id})
def yol_norm():
    return F.regexp_replace(F.col("yol"), r"/[0-9]+(?=/|$)", "/{id}")


spark = (SparkSession.builder.appName("adim02-z2-bicim")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
jvm = spark._jvm
hconf = spark._jsc.hadoopConfiguration()


def boyut(yol, uzanti):
    p = jvm.org.apache.hadoop.fs.Path(yol)
    fs = p.getFileSystem(hconf)
    it = fs.listFiles(p, True)
    n = t = 0
    while it.hasNext():
        f = it.next()
        if f.getPath().getName().endswith(uzanti):
            n += 1
            t += f.getLen()
    return n, t


def sorgu(df):
    return (df.filter(F.col("durum") >= 500)
              .select(yol_norm().alias("yol_norm"))
              .groupBy("yol_norm").count()
              .orderBy(F.desc("count"), F.asc("yol_norm")))


def calistir(df_uret):
    return [tuple(r) for r in sorgu(df_uret()).collect()]


def explain(df):
    return jvm.org.apache.spark.sql.api.python.PythonSQLUtils.explainString(df._jdf.queryExecution(), "formatted")


def yaz(kodek):
    (spark.read.schema(SEMA).json(HAM)
         .withColumn("olay_zamani", F.to_timestamp("olay_zamani"))
         .withColumn("tarih", F.to_date("olay_zamani"))
         .repartition("tarih")
         .write.mode("overwrite").option("compression", kodek)
         .partitionBy("tarih").parquet(DENEY + kodek + "/"))


ozet = []

# ── 1. Parquet yazma (her kodek) ───────────────────────────────────────────
for k in KODEKLER:
    isn, tek, _ = olcum.sure_olc(lambda: yaz(k))
    kosul = f"JSON (semali) -> Parquet {k}; 3000000 satir; repartition(tarih)+partitionBy(tarih); spark local[*] 8 cekirdek; driver 1g"
    ort = olcum.sure_yaz(ADIM, "Parquet yazma suresi", kosul, isn, tek)
    print(f"yazma {k:6s}: ısınma {isn[0]:.2f} s · tekrarlar {', '.join(f'{t:.2f}' for t in tek)} · ort {ort:.2f} s")

# ── 2. Boyutlar ─────────────────────────────────────────────────────────────
nj, tj = boyut(HAM, ".jsonl")
print(f"\nJSON  : {nj} dosya · {tj:,} bayt")
olcum.ekle(ADIM, "Z2 JSON toplam boyut", "s3a://ham/log/ (.jsonl); 3000000 satir", 1, tj, "bayt")
boyutlar = {}
for k in KODEKLER:
    n, t = boyut(DENEY + k + "/", ".parquet")
    boyutlar[k] = t
    oran = t / tj
    print(f"Parquet {k:6s}: {n} dosya · {t:,} bayt · Parquet/JSON = {oran:.4f} (JSON'un {1/oran:.2f}'de biri)")
    olcum.ekle(ADIM, f"Z2 Parquet {k} toplam boyut", f"{DENEY}{k}/ (.parquet); {n} dosya; 3000000 satir", 1, t, "bayt")
    olcum.ekle(ADIM, f"Z2 Parquet {k} / JSON boyut orani", "ayni 3000000 satir; tarih basina 1 dosya", 1, round(oran, 4), "oran")

# ── 3. Aynı sorgu, beş okuma biçimi ────────────────────────────────────────
okuyucular = {
    "JSON (semali)": lambda: spark.read.schema(SEMA).json(HAM),
    "JSON (sema cikarimli)": lambda: spark.read.json(HAM),
}
for k in KODEKLER:
    okuyucular[f"Parquet {k}"] = (lambda k=k: spark.read.parquet(DENEY + k + "/"))

sonuclar = {}
print("\nSorgu: durum >= 500 → yol_norm'a göre say → çoktan aza (collect)")
for ad, oku in okuyucular.items():
    isn, tek, son = olcum.sure_olc(lambda: calistir(oku))
    sonuclar[ad] = son
    kosul = f"{ad}; 5xx olaylari yol_norm'a gore say (collect); 3000000 satir; spark local[*] 8 cekirdek"
    ort = olcum.sure_yaz(ADIM, "Z2 sorgu suresi", kosul, isn, tek)
    ozet.append((ad, ort, tek))
    print(f"  {ad:22s}: ısınma {isn[0]:.3f} s · tekrarlar {', '.join(f'{t:.3f}' for t in tek)} · ort {ort:.3f} s")

ayni = all(v == sonuclar["JSON (semali)"] for v in sonuclar.values())
print(f"\nBeş okumanın sonucu birebir aynı mı? {'EVET' if ayni else 'HAYIR'}")
olcum.ekle(ADIM, "Z2 bes bicimde sorgu sonucu ayni mi", "JSON semali/cikarimli + 3 Parquet", 1, int(ayni), "1=evet")
print(f"Sorgu sonucu ({len(sonuclar['JSON (semali)'])} satır):")
for r in sonuclar["JSON (semali)"]:
    print(f"   {str(r[0]):24s} {r[1]:>8,}")

taban = dict((a, o) for a, o, _ in ozet)["JSON (semali)"]
print("\nÖzet (ortalama sorgu süresi; JSON şemalıya göre hız):")
for a, o, _ in ozet:
    print(f"  {a:22s} {o:7.3f} s   ×{taban / o:5.2f}")

with open("/kit/kanit/adim02-explain-z2.txt", "w", encoding="utf-8") as f:
    f.write("# Adım 2 · Z2 — aynı sorgunun fiziksel planı: JSON (şemalı) ve Parquet (snappy)\n")
    f.write("# Sorgu: durum >= 500 → yol_norm = regexp_replace(yol, '/[0-9]+(?=/|$)', '/{id}') → groupBy.count → orderBy\n\n")
    f.write("===== JSON (şemalı) =====\n" + explain(sorgu(spark.read.schema(SEMA).json(HAM))) + "\n")
    f.write("===== Parquet snappy =====\n" + explain(sorgu(spark.read.parquet(DENEY + "snappy/"))) + "\n")
print("\nexplain → kanit/adim02-explain-z2.txt")
spark.stop()
