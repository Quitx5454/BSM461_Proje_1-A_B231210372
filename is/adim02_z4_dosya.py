# -*- coding: utf-8 -*-
"""Adım 2 · Z4 (nesne deposu ve dosya düzeni) — küçük dosya birleştirme ve dizin düzeni karşılaştırması.

Kaynak: iskeletin yazdığı s3a://islenmis/log/ (dropna + dropDuplicates sonrası; tarih=…/ altında 112 dosya).
Aynı satırlardan üç düzen daha yazılır (hepsi snappy):
  B  birlesik   : s3a://islenmis/deney/z4/birlesik/    tarih=…/ · gün başına 1 dosya   (birleştirme = "sonra")
  C  bolumsuz   : s3a://islenmis/deney/z4/bolumsuz/    bölüm klasörü yok · 8 dosya (tarih sıradan sütun)
  D  tarih_saat : s3a://islenmis/deney/z4/tarih_saat/  tarih=…/saat=…/ · klasör başına 1 dosya
Yazma süreleri ve iki sorgunun süresi (Q1 bütün günler, Q2 son 3 gün) dört düzende ölçülür: 1 ısınma + 3 tekrar.
Dört düzende sonucun aynı olduğu denetlenir.

Çalıştırma: docker compose exec -T spark spark-submit is/adim02_z4_dosya.py
"""
import sys

sys.path.insert(0, "/kit/analiz")
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ADIM = "adim-02"
ISKELET = "s3a://islenmis/log/"
DENEY = "s3a://islenmis/deney/z4/"
SON3 = "2026-12-06"   # verinin son 3 günü: 2026-12-06, 07, 08

spark = (SparkSession.builder.appName("adim02-z4-dosya")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")


def yaz_birlesik():
    (spark.read.parquet(ISKELET).repartition("tarih")
          .write.mode("overwrite").partitionBy("tarih").parquet(DENEY + "birlesik/"))


def yaz_bolumsuz():
    spark.read.parquet(ISKELET).repartition(8).write.mode("overwrite").parquet(DENEY + "bolumsuz/")


def yaz_tarih_saat():
    (spark.read.parquet(ISKELET).withColumn("saat", F.hour("olay_zamani"))
          .repartition("tarih", "saat")
          .write.mode("overwrite").partitionBy("tarih", "saat").parquet(DENEY + "tarih_saat/"))


DUZENLER = {
    "A iskelet (tarih=, 112 dosya)": (ISKELET, None),
    "B birlesik (tarih=, gun basina 1)": (DENEY + "birlesik/", yaz_birlesik),
    "C bolumsuz (8 dosya)": (DENEY + "bolumsuz/", yaz_bolumsuz),
    "D tarih=/saat= (klasor basina 1)": (DENEY + "tarih_saat/", yaz_tarih_saat),
}


def q1(yol):
    df = spark.read.parquet(yol)
    return sorted(map(tuple, df.filter(F.col("durum") >= 500)
                  .select(F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}").alias("yol_norm"))
                  .groupBy("yol_norm").count().collect()), key=str)


def q2(yol):
    df = spark.read.parquet(yol)
    return sorted(map(tuple, df.filter((F.col("tarih") >= F.lit(SON3).cast("date")) & (F.col("durum") >= 500))
                  .select(F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}").alias("yol_norm"))
                  .groupBy("yol_norm").count().collect()), key=str)


# ── 1. Düzenleri yaz ────────────────────────────────────────────────────────
for ad, (yol, fn) in DUZENLER.items():
    if fn is None:
        continue
    isn, tek, _ = olcum.sure_olc(fn)
    ort = olcum.sure_yaz(ADIM, "Z4 duzen yazma suresi", f"{ad}; kaynak {ISKELET} (iskelet ciktisi); snappy", isn, tek)
    print(f"yazma {ad:36s}: ısınma {isn[0]:.2f} · tekrarlar {', '.join(f'{t:.2f}' for t in tek)} · ort {ort:.2f} s")

# ── 2. Dosya sayısı ve boyut (Hadoop FS) ───────────────────────────────────
jvm, hconf = spark._jvm, spark._jsc.hadoopConfiguration()
print()
for ad, (yol, _) in DUZENLER.items():
    p = jvm.org.apache.hadoop.fs.Path(yol)
    it = p.getFileSystem(hconf).listFiles(p, True)
    n = t = 0
    while it.hasNext():
        f = it.next()
        if f.getPath().getName().endswith(".parquet"):
            n += 1
            t += f.getLen()
    print(f"{ad:36s}: {n:4d} dosya · {t:,} bayt · ortalama {t / n / 1e6:.3f} MB")
    olcum.ekle(ADIM, "Z4 parquet dosya sayisi", f"{ad}; {yol}", 1, n, "dosya")
    olcum.ekle(ADIM, "Z4 parquet ortalama dosya boyutu", f"{ad}; {yol}", 1, round(t / n), "bayt")
    olcum.ekle(ADIM, "Z4 parquet toplam boyut", f"{ad}; {yol}", 1, t, "bayt")

# ── 3. Sorgu süreleri ──────────────────────────────────────────────────────
for qad, q in (("Q1 butun gunler: 5xx -> yol_norm sayimi", q1), (f"Q2 son 3 gun (tarih >= {SON3}): 5xx -> yol_norm sayimi", q2)):
    print(f"\n== {qad}")
    sonuc = {}
    for ad, (yol, _) in DUZENLER.items():
        isn, tek, sonuc[ad] = olcum.sure_olc(lambda: q(yol))
        ort = olcum.sure_yaz(ADIM, "Z4 sorgu suresi", f"{ad}; {qad}", isn, tek)
        print(f"  {ad:36s}: ısınma {isn[0]:.3f} · tekrarlar {', '.join(f'{t:.3f}' for t in tek)} · ort {ort:.3f} s")
    ilk = next(iter(sonuc.values()))
    print(f"  dört düzende sonuç aynı mı? {'EVET' if all(v == ilk for v in sonuc.values()) else 'HAYIR'} "
          f"(toplam 5xx: {sum(c for _, c in ilk):,})")
spark.stop()
