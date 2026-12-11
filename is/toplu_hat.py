# -*- coding: utf-8 -*-
"""TOPLU HAT (Adım 3 · Z5, Z7, Z10) — kitin is/toplu_is.py iskeletinden türetildi; iskelet değiştirilmedi.

ham JSON (s3://ham/log/) → kirli ayırma → tam kayıt tekrar ayıklama → yol_norm → ip_bilgisi join
→ HMAC-SHA256 ip maskeleme → Delta tabloları (s3://tablolar/):
  log_olay        temiz olay tablosu · tarih= (UTC) bölümlü · gün başına 1 dosya · zstd
  log_karantina   olay_zamani / ip / yontem eksik ya da null olan kayıtlar (kusur sütunuyla; ip maskeli)
  log_t1_saat     T1: günün saatine (TR) göre trafik — saat başına ortalama istek (14 gün)
  log_t2_hata_yol T2: en çok hata üreten yollar — yol_norm × ulke × kurum_turu; 5xx sayısı ve oranı
Ayrıca: kanit/explain-1.txt (T2, broadcast açık), kanit/explain-2.txt (T2, broadcast kapalı),
kanit/adim03-t1.csv ve adim03-t2.csv (grafikler için küçültülmüş sonuç).

Çalıştırma (depo kökünde .env içinde IP_MASKE_ANAHTARI olmalı; bkz. README):
  docker compose exec -T spark spark-submit is/toplu_hat.py [--broadcast kapali] [--bekle]
--bekle: iş bitince Spark UI (localhost:4040) açık kalır; devam için
  docker compose exec spark touch /tmp/spark_ui_devam
"""
import argparse
import csv
import os
import sys
import time

sys.stdout.reconfigure(line_buffering=True)
sys.path.insert(0, "/kit/is")
sys.path.insert(0, "/kit/analiz")
import hat_ortak as H  # noqa: E402
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--broadcast", choices=["acik", "kapali"], default="acik")
ap.add_argument("--bekle", action="store_true")
a = ap.parse_args()
ADIM = "adim-03"
KOSUL = f"toplu_hat.py; s3://ham/log/ 14 gun; broadcast {a.broadcast}"

spark = SparkSession.builder.appName("toplu-hat-log").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
spark.sparkContext.addPyFile("/kit/is/hat_ortak.py")
H.oturum_ayarla(spark)
if a.broadcast == "kapali":
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
maske = H.maske_udf(H.anahtar_oku())
print(f"maskeleme anahtarı okundu (değer yazdırılmaz) · broadcast {a.broadcast} · "
      f"autoBroadcastJoinThreshold={spark.conf.get('spark.sql.autoBroadcastJoinThreshold')}")
sureler = {}


def adim(ad):
    sureler[ad] = time.time()
    print(f"\n── {ad}")


def bitti(ad):
    dt = time.time() - sureler[ad]
    sureler[ad] = dt
    print(f"   ({dt:.1f} s)")


# ── 0. Ham veri ve kirli sayımı (Z10) ─────────────────────────────────────
adim("0. ham veri ve kirli sayımı")
ham = H.ham_oku(spark)
s = ham.agg(F.count(F.lit(1)).alias("satir"),
            *[F.sum(F.col(c).isNull().cast("int")).alias(c) for c in H.ALANLAR],
            F.sum(H.kirli_kosul().cast("int")).alias("karantina")).first()
N = s["satir"]
print(f"   ham satır: {N:,}")
for c in H.ALANLAR:
    print(f"   {c:12s} eksik ya da null: {s[c]:>6,} (%{100 * s[c] / N:.4f})")
    olcum.ekle(ADIM, f"Z10 {c} eksik ya da null (Spark, semali okuma)", KOSUL, 1, s[c], "satir")
olcum.ekle(ADIM, "Ham satir (toplu_hat okudu)", KOSUL, 1, N, "satir")
bitti("0. ham veri ve kirli sayımı")

# ── 1. Karantina tablosu ──────────────────────────────────────────────────
adim("1. karantina tablosu")
H.karantina(ham, maske).write.format("delta").mode("overwrite").save(H.TABLO_KARANTINA)
kar = spark.read.format("delta").load(H.TABLO_KARANTINA)
NK = kar.count()
kirli_ham = ham.filter(H.kirli_kosul())
kar_tekrar = kirli_ham.count() - kirli_ham.dropDuplicates(H.ALANLAR).count()
print(f"   karantina: {NK:,} satır (%{100 * NK / N:.4f}) · içinde birbirinin kopyası olan fazladan satır: {kar_tekrar}")
for r in kar.groupBy("kusur").count().orderBy("kusur").collect():
    print(f"   kusur={r['kusur']:24s} {r['count']:>6,}")
    olcum.ekle(ADIM, f"Z10 karantina kusur={r['kusur']}", KOSUL, 1, r["count"], "satir")
olcum.ekle(ADIM, "Z10 karantina toplam", KOSUL, 1, NK, "satir")
olcum.ekle(ADIM, "Z10 karantinada fazladan kopya (ayiklanmadi)", KOSUL, 1, kar_tekrar, "satir")
bitti("1. karantina tablosu")

# ── 2. Temiz olay tablosu ─────────────────────────────────────────────────
adim("2. temiz olay tablosu")
(H.temiz_zincir(spark, ham, maske).repartition("tarih")
   .write.format("delta").mode("overwrite").partitionBy("tarih").save(H.TABLO_OLAY))
olay = spark.read.format("delta").load(H.TABLO_OLAY)
NO = olay.count()
temiz_once = N - NK
print(f"   temiz (ayıklamadan önce): {temiz_once:,} · ayıklanan tekrar: {temiz_once - NO:,} · temiz olay: {NO:,}")
olcum.ekle(ADIM, "Z10 temiz satir tekrar ayiklamadan once", KOSUL, 1, temiz_once, "satir")
olcum.ekle(ADIM, "Z10 ayiklanan tekrar (tam kayit)", KOSUL, 1, temiz_once - NO, "satir")
olcum.ekle(ADIM, "Temiz olay tablosu satir", KOSUL, 1, NO, "satir")
ns = olay.agg(*[F.sum(F.col(c).isNull().cast("int")).alias(c) for c in
                ("yol", "durum", "sure_ms", "bayt", "ajan", "ulke", "kurum_turu", "ip_maskeli")]).first()
for c in ns.asDict():
    print(f"   ana tabloda null {c:12s}: {ns[c]:,}")
    olcum.ekle(ADIM, f"Z10 ana tabloda null {c}", KOSUL, 1, ns[c], "satir")
dosyalar = olay.inputFiles()
print(f"   veri dosyası: {len(dosyalar)} · zstd adlı: {sum('.zstd.' in d for d in dosyalar)} · "
      f"tarih bölümü: {olay.select('tarih').distinct().count()}")
print(f"   sütunlar: {', '.join(olay.columns)}")
olcum.ekle(ADIM, "Temiz olay tablosu veri dosyasi", KOSUL + "; repartition(tarih)", 1, len(dosyalar), "dosya")
bitti("2. temiz olay tablosu")

# ── 3. T2 (ham'dan başlayan zincir, join dahil) + explain ─────────────────
adim("3. T2: en çok hata üreten yollar")
t2 = H.t2_sorgu(H.temiz_zincir(spark, H.ham_oku(spark), maske))
plan1 = H.plan_metni(t2)
with open("/kit/kanit/explain-1.txt", "w", encoding="utf-8") as f:
    f.write("# Adım 3 · T2 sorgusu (en çok hata üreten yollar) — broadcast AÇIK "
            f"(autoBroadcastJoinThreshold={spark.conf.get('spark.sql.autoBroadcastJoinThreshold')})\n")
    f.write("# Zincir: ham JSON → kirli ayırma → dropDuplicates(8 alan) → yol_norm → LEFT JOIN ip_bilgisi → "
            "maskeleme (T2'de kullanılmadığı için plandan budanır) → groupBy(yol_norm, ulke, kurum_turu) → orderBy\n")
    f.write("# Plan, iş çalışmadan önce alındı (AQE: isFinalPlan=false). Çalıştıktan sonraki son plan: "
            "kanit/adim03-broadcast-son-planlar.txt\n\n" + plan1)
t2.write.format("delta").mode("overwrite").save(H.TABLO_T2)
t2t = spark.read.format("delta").load(H.TABLO_T2)
istek_t2 = t2t.agg(F.sum("istek")).first()[0]
print(f"   T2 satır: {t2t.count()} · T2 toplam istek {istek_t2:,} = temiz olay {NO:,}? {'EVET' if istek_t2 == NO else 'HAYIR'}")
olcum.ekle(ADIM, "T2 toplam istek = temiz olay satiri mi", KOSUL, 1, int(istek_t2 == NO), "1=evet")
# explain-2: aynı sorgu, broadcast kapalı (yalnız plan)
eski = spark.conf.get("spark.sql.autoBroadcastJoinThreshold")
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
plan2 = H.plan_metni(H.t2_sorgu(H.temiz_zincir(spark, H.ham_oku(spark), maske)))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", eski)
with open("/kit/kanit/explain-2.txt", "w", encoding="utf-8") as f:
    f.write("# Adım 3 · aynı T2 sorgusu — broadcast KAPALI (spark.sql.autoBroadcastJoinThreshold=-1)\n")
    f.write("# Plan, iş çalışmadan önce alındı (AQE: isFinalPlan=false).\n\n" + plan2)
for ad, p in (("explain-1 (açık)", plan1), ("explain-2 (kapalı)", plan2)):
    ex, yay, reu = H.exchange_say(p)
    join = [j for j in ("BroadcastHashJoin", "SortMergeJoin", "ShuffledHashJoin") if j in p]
    print(f"   {ad}: shuffle Exchange {ex} · BroadcastExchange {yay} · join {join}")
bitti("3. T2: en çok hata üreten yollar")

# ── 4. T1 (temiz olay tablosundan) ────────────────────────────────────────
adim("4. T1: günün saatine göre trafik")
t1 = H.t1_sorgu(olay)
t1.write.format("delta").mode("overwrite").save(H.TABLO_T1)
t1r = spark.read.format("delta").load(H.TABLO_T1).orderBy("saat_tr").collect()
print(f"   {'saat':>4s} {'gün':>4s} {'toplam':>9s} {'ortalama':>10s} {'en az':>7s} {'en çok':>7s}")
for r in t1r:
    print(f"   {r['saat_tr']:4d} {r['gun_sayisi']:4d} {r['toplam_istek']:9,} {r['ortalama_istek']:10.1f} {r['en_az']:7,} {r['en_cok']:7,}")
bitti("4. T1: günün saatine göre trafik")

# ── 5. Küçültülmüş sonuçları dışa aktar (grafikler: analiz/adim03_grafikler.py) ──
with open("/kit/kanit/adim03-t1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["saat_tr", "gun_sayisi", "toplam_istek", "ortalama_istek", "en_az", "en_cok", "std"])
    for r in t1r:
        w.writerow([r["saat_tr"], r["gun_sayisi"], r["toplam_istek"], round(r["ortalama_istek"], 3), r["en_az"], r["en_cok"], None if r["std"] is None else round(r["std"], 3)])
with open("/kit/kanit/adim03-t2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["yol_norm", "ulke", "kurum_turu", "istek", "durumlu_istek", "hata_5xx", "oran_5xx"])
    for r in t2t.orderBy(F.desc("hata_5xx"), "yol_norm", "ulke", "kurum_turu").collect():
        w.writerow([r["yol_norm"], r["ulke"], r["kurum_turu"], r["istek"], r["durumlu_istek"], r["hata_5xx"], round(r["oran_5xx"], 6)])
print("\n   → kanit/adim03-t1.csv, kanit/adim03-t2.csv")

# ── 6. T2 analizi: yol_norm özeti, ülke / kurum türü, ham yol düzeyinde aykırı yol ──
adim("6. T2 analizi")
oz = (t2t.groupBy("yol_norm").agg(F.sum("istek").alias("istek"), F.sum("durumlu_istek").alias("d"), F.sum("hata_5xx").alias("h"))
         .withColumn("oran", F.col("h") / F.col("d")).orderBy(F.desc("h")).collect())
print("   yol_norm özeti (5xx'e göre):")
for r in oz:
    print(f"     {r['yol_norm']:16s} istek {r['istek']:>9,} · 5xx {r['h']:>6,} · oran %{100 * r['oran']:.3f}")
for kir in ("ulke", "kurum_turu"):
    print(f"   {kir} kırılımı:")
    for r in (t2t.groupBy(kir).agg(F.sum("istek").alias("istek"), F.sum("durumlu_istek").alias("d"), F.sum("hata_5xx").alias("h"))
                 .withColumn("oran", F.col("h") / F.col("d")).orderBy(F.desc("istek")).collect()):
        print(f"     {str(r[kir]):14s} istek {r['istek']:>9,} · 5xx {r['h']:>6,} · oran %{100 * r['oran']:.3f}")
# Ham yol düzeyi: {id} içeren gruplarda her ham yolun 5xx sayısı, grubun oranına göre beklenenle karşılaştırılır.
g = olay.filter(F.col("yol").isNotNull() & F.col("durum").isNotNull())
yol = g.groupBy("yol_norm", "yol").agg(F.count(F.lit(1)).alias("istek"),
                                       F.sum(F.when(F.col("durum").between(500, 599), 1).otherwise(0)).alias("h"),
                                       F.avg("sure_ms").alias("sure_ort"))
grp = g.groupBy("yol_norm").agg(F.countDistinct("yol").alias("ham_yol"), (F.sum(F.when(F.col("durum").between(500, 599), 1).otherwise(0)) / F.count(F.lit(1))).alias("p"),
                                F.avg("sure_ms").alias("s_ort"), F.stddev("sure_ms").alias("s_std"))
yz = (yol.join(grp.filter("ham_yol > 1"), "yol_norm")
         .withColumn("beklenen", F.col("istek") * F.col("p"))
         .withColumn("z_5xx", (F.col("h") - F.col("beklenen")) / F.sqrt(F.col("beklenen") * (1 - F.col("p"))))
         .withColumn("z_sure", (F.col("sure_ort") - F.col("s_ort")) / (F.col("s_std") / F.sqrt(F.col("istek")))))
print("   ham yol düzeyi (ham yolu birden çok olan gruplar): 5xx'te en büyük z (gözlenen − beklenen) / √(beklenen·(1−p))")
for r in yz.orderBy(F.desc("z_5xx")).limit(5).collect():
    print(f"     {r['yol']:18s} istek {r['istek']:>5,} · 5xx {r['h']:>4} · beklenen {r['beklenen']:7.1f} · z {r['z_5xx']:+.2f}")
print("   ham yol düzeyi: ortalama sure_ms'te en büyük z")
for r in yz.orderBy(F.desc("z_sure")).limit(5).collect():
    print(f"     {r['yol']:18s} istek {r['istek']:>5,} · sure_ms ort {r['sure_ort']:7.1f} (grup {r['s_ort']:.1f}) · z {r['z_sure']:+.2f}")
mx = yz.agg(F.max("z_5xx"), F.min("z_5xx"), F.max("z_sure"), F.count(F.lit(1))).first()
print(f"   {mx[3]} ham yolda z_5xx aralığı [{mx[1]:+.2f}, {mx[0]:+.2f}] · z_sure en büyük {mx[2]:+.2f}")
olcum.ekle(ADIM, "Ham yol duzeyi en buyuk z (5xx)", KOSUL + f"; {mx[3]} ham yol ({{id}} gruplari)", 1, round(mx[0], 3), "z")
olcum.ekle(ADIM, "Ham yol duzeyi en buyuk z (ortalama sure_ms)", KOSUL + f"; {mx[3]} ham yol", 1, round(mx[2], 3), "z")
print("   yol_norm başına sure_ms (ortalama, p95):")
for r in (olay.groupBy("yol_norm").agg(F.avg("sure_ms").alias("o"), F.percentile_approx("sure_ms", 0.95).alias("p95"))
              .orderBy(F.desc("o")).collect()):
    print(f"     {str(r['yol_norm']):16s} ort {r['o']:7.1f} ms · p95 {r['p95']:7.1f} ms")
print("   gün başına (UTC tarih) istek ve 5xx oranı:")
for r in (olay.groupBy("tarih").agg(F.count(F.lit(1)).alias("istek"), F.avg(F.col("durum").between(500, 599).cast("int")).alias("o"),
                                    F.avg("sure_ms").alias("s")).orderBy("tarih").collect()):
    print(f"     {r['tarih']} istek {r['istek']:>7,} · 5xx %{100 * r['o']:.3f} · sure_ms ort {r['s']:.1f}")
print("   5xx oranı en yüksek 5 (TR günü, saat) kovası:")
for r in (olay.groupBy("gun_tr", "saat_tr").agg(F.count(F.lit(1)).alias("istek"), F.avg(F.col("durum").between(500, 599).cast("int")).alias("o"))
              .orderBy(F.desc("o")).limit(5).collect()):
    print(f"     {r['gun_tr']} {r['saat_tr']:02d}:00 istek {r['istek']:>6,} · 5xx %{100 * r['o']:.2f}")
bitti("6. T2 analizi")

# ── 7. Çarpıklık — iskeletin pay hatası düzeltilmiş hâli ──────────────────
adim("7. çarpıklık (düzeltilmiş pay)")
# İskelet: pay = son 3 günün en sık IP'si, payda = bütün tablo → yanlış. Burada pay ve payda aynı filtreden gelir.
son = olay.agg(F.max("tarih")).first()[0]
for ad, df in (("bütün tablo", olay), (f"son 3 gün (tarih >= {son.fromordinal(son.toordinal() - 2)})",
                                       olay.filter(F.col("tarih") >= F.date_sub(F.lit(son), 2)))):
    n = df.count()
    ust = df.groupBy("ip_maskeli").count().orderBy(F.desc("count")).first()
    print(f"   {ad}: en sık ip_maskeli {ust['ip_maskeli'][:12]}… {ust['count']:,} / {n:,} = %{100 * ust['count'] / n:.2f}")
    olcum.ekle(ADIM, f"En sik IP payi (duzeltilmis) {ad}", KOSUL, 1, round(100 * ust["count"] / n, 2), "%")
bitti("7. çarpıklık (düzeltilmiş pay)")

print("\n── Delta sürümleri")
for t in (H.TABLO_OLAY, H.TABLO_KARANTINA, H.TABLO_T1, H.TABLO_T2):
    v = spark.sql(f"DESCRIBE HISTORY delta.`{t}`").select("version", "operation").collect()
    print(f"   {t}: " + ", ".join(f"v{r['version']} {r['operation']}" for r in v))
print("\nAşama süreleri (tek çalıştırma; bilgi amaçlı):")
for k, v in sureler.items():
    print(f"   {k:36s} {v:6.1f} s")
    olcum.ekle(ADIM, f"toplu_hat asama suresi: {k}", KOSUL + "; tek calistirma; bilgi amacli, karsilastirmada kullanilmaz", 1, round(v, 1), "s")

if a.bekle:
    print("\nSPARK UI HAZIR: http://localhost:4040 · devam için: docker compose exec spark touch /tmp/spark_ui_devam")
    t0 = time.time()
    while not os.path.exists("/tmp/spark_ui_devam") and time.time() - t0 < 3600:
        time.sleep(2)
    if os.path.exists("/tmp/spark_ui_devam"):
        os.remove("/tmp/spark_ui_devam")
    print(f"Spark UI beklemesi bitti ({time.time() - t0:.0f} s)")
spark.stop()
