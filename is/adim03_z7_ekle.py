# -*- coding: utf-8 -*-
"""Adım 3 · Z7 — temiz olay tablosuna ikinci yazma (CLAUDE.md karar 14) + Delta geçmişi ve zaman yolculuğu.

Önce (ana makinede): docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log \
                     --toplu 214285 --gun 1 --ekle
  → s3://ham/log/tarih=<üretimden bir önceki gün>/ altına ikinci bir dosya ("geç gelen ek parti"; bizde 2026-12-08).
Ek partinin günü veriden bulunur (GUN); başka bir gün üretilen veride de çalışır.
Bu iş: yalnızca toplu_hat.py'nin (sürüm 0) görmediği yeni dosyaları bulur, aynı zinciri uygular
(kirli ayırma → parti içinde tam kayıt ayıklama → yol_norm → join → maskeleme) ve
  log_karantina'ya ekler (append) · log_olay'a, tabloda TAM KAYIT olarak zaten bulunan satırları dışarıda
  bırakarak (null-güvenli anti join) ekler (append).
İki kez çalıştırılırsa: dosya adı commit'in userMetadata alanında aranır; varsa hiçbir şey yazılmaz.
Çıktı: kanit/adim03-z7-ekle.txt (stdout) · DESCRIBE HISTORY ve versionAsOf sayımları aynı dosyada.

Çalıştırma: docker compose exec -T spark spark-submit is/adim03_z7_ekle.py
"""
import sys

sys.stdout.reconfigure(line_buffering=True)
sys.path.insert(0, "/kit/is")
sys.path.insert(0, "/kit/analiz")
import hat_ortak as H  # noqa: E402
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ADIM = "adim-03"
spark = SparkSession.builder.appName("adim03-z7-ekle").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
spark.sparkContext.addPyFile("/kit/is/hat_ortak.py")
H.oturum_ayarla(spark)
maske = H.maske_udf(H.anahtar_oku())
olay0 = spark.read.format("delta").option("versionAsOf", 0).load(H.TABLO_OLAY)

# ── Yeni dosyaları bul: sürüm 0'ın commit zamanından SONRA değişen ham dosyalar.
v0_zaman = spark.sql(f"DESCRIBE HISTORY delta.`{H.TABLO_OLAY}`").filter("version = 0").first()["timestamp"]
p = spark._jvm.org.apache.hadoop.fs.Path(H.HAM)
fs = p.getFileSystem(spark._jsc.hadoopConfiguration())
it, tum, yeni = fs.listFiles(p, True), [], []
while it.hasNext():
    d = it.next()
    if d.getPath().getName().endswith(".jsonl"):
        tum.append(d.getPath().toString())
        if d.getModificationTime() / 1000 > v0_zaman.timestamp():
            yeni.append(d.getPath().toString())
print(f"ham dosya: {len(tum)} · sürüm 0 ({v0_zaman} UTC) sonrasında gelen: {len(yeni)}")
for y in yeni:
    print(f"   {y}")
if len(yeni) != 1:
    raise SystemExit("beklenen tek yeni dosya değil; durduruldu")
yeni_dosya = yeni[0]

gecmis = spark.sql(f"DESCRIBE HISTORY delta.`{H.TABLO_OLAY}`").select("userMetadata").collect()
if any(r["userMetadata"] and yeni_dosya in r["userMetadata"] for r in gecmis):
    raise SystemExit(f"{yeni_dosya} zaten eklenmiş (userMetadata); hiçbir şey yazılmadı")

ham = spark.read.schema(H.SEMA).json(yeni_dosya)
N = ham.count()
print(f"\nyeni parti: {N:,} satır · tarih dağılımı (UTC, olay_zamani'ndan): " + ", ".join(
    f"{r['t']}: {r['count']:,}" for r in ham.groupBy(F.to_date(F.to_timestamp("olay_zamani")).alias("t")).count().orderBy("t").collect()))
olcum.ekle(ADIM, "Z7 ek parti ham satir", yeni_dosya, 1, N, "satir")
GUN = str(ham.select(F.max(F.to_date(F.to_timestamp("olay_zamani")))).first()[0])   # ek partinin günü (bizde 2026-12-08)

# ── Karantina eki
kar = H.karantina(ham, maske)
NK = kar.count()
kar.write.format("delta").mode("append").option("userMetadata", f"Z7 ek parti {yeni_dosya}").save(H.TABLO_KARANTINA)
print(f"karantinaya eklenen: {NK:,}")
olcum.ekle(ADIM, "Z7 ek parti karantina", yeni_dosya, 1, NK, "satir")

# ── Temiz zincir, parti içi ayıklama, tabloda zaten olanların dışarıda bırakılması
temiz = H.temiz_zincir(spark, ham, maske).cache()
NT = temiz.count()
tam_kayit = [c for c in olay0.columns]                      # bütün sütunlar (maskeli ip dahil)
mevcut = olay0.filter(F.col("tarih").isin([r["tarih"] for r in temiz.select("tarih").distinct().collect()]))
kosul = [temiz[c].eqNullSafe(mevcut[c]) for c in tam_kayit]
var_olan = temiz.join(mevcut, kosul, "left_semi").count()
eklenecek = temiz.join(mevcut, kosul, "left_anti")
NE = eklenecek.count()
print(f"temiz (parti içi ayıklamadan sonra): {NT:,} · tabloda tam kayıt olarak zaten var olan: {var_olan:,} · eklenecek: {NE:,}")
olcum.ekle(ADIM, "Z7 ek parti temiz (parti ici ayiklamadan sonra)", yeni_dosya, 1, NT, "satir")
olcum.ekle(ADIM, "Z7 ek partide tabloda zaten var olan (tam kayit)", yeni_dosya, 1, var_olan, "satir")
# Not: 2026-12-09'daki çalıştırma (log_olay v1) repartition("tarih") OLMADAN yapıldı ve tarih=2026-12-08'e 8 küçük dosya
# yazdı (karar 6'ya aykırı; kanit/adim03-z7-ekle.txt numFiles=8). Satır içeriği aynıdır; düzeltme sonraki eklemeler içindir.
(eklenecek.repartition("tarih").write.format("delta").mode("append").option("userMetadata", f"Z7 ek parti {yeni_dosya}")
   .save(H.TABLO_OLAY))
temiz.unpersist()

# ── Geçmiş ve zaman yolculuğu
for t in (H.TABLO_OLAY, H.TABLO_KARANTINA):
    print(f"\nDESCRIBE HISTORY delta.`{t}`")
    for r in (spark.sql(f"DESCRIBE HISTORY delta.`{t}`")
                   .select("version", "timestamp", "operation", "operationParameters", "operationMetrics", "userMetadata")
                   .orderBy("version").collect()):
        om = r["operationMetrics"] or {}
        print(f"  v{r['version']} {r['timestamp']} {r['operation']:6s} mode={r['operationParameters'].get('mode')} "
              f"numFiles={om.get('numFiles')} numOutputRows={om.get('numOutputRows')} numOutputBytes={om.get('numOutputBytes')} "
              f"userMetadata={r['userMetadata']}")
print("\nversionAsOf sayımları (log_olay)")
son = spark.sql(f"DESCRIBE HISTORY delta.`{H.TABLO_OLAY}`").agg(F.max("version")).first()[0]
for v in range(son + 1):
    t = spark.read.format("delta").option("versionAsOf", v).load(H.TABLO_OLAY)
    n = t.count()
    g = t.filter(F.col("tarih") == GUN).count()
    print(f"  versionAsOf {v}: {n:,} satır · tarih={GUN}: {g:,} · veri dosyası {len(t.inputFiles())}")
    olcum.ekle(ADIM, f"Z7 log_olay versionAsOf {v} satir", "Delta zaman yolculugu", 1, n, "satir")
    olcum.ekle(ADIM, f"Z7 log_olay versionAsOf {v} tarih={GUN} satir", "Delta zaman yolculugu", 1, g, "satir")
guncel = spark.read.format("delta").load(H.TABLO_OLAY).count()
print(f"  güncel (sürüm belirtmeden): {guncel:,}")
spark.stop()
