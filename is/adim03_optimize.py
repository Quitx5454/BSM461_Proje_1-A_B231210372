# -*- coding: utf-8 -*-
"""Adım 3 · Z4/Z7 — temiz olay tablosunda en çok dosyası olan tarih= bölümünü (bizde 2026-12-08) Delta OPTIMIZE ile
birleştirir (Üye C onayı, karar 16). Bölüm --tarih ile de verilebilir.

Neden: Z7 ek partisi (log_olay v1) repartition("tarih") olmadan eklendiği için bu bölüme 8 küçük dosya yazdı;
bölümde 1 + 8 = 9 dosya vardı (karar 6: gün başına tek dosya).
OPTIMIZE yeni bir sürüm (v2) yazar; eski dosyalar silinmez (VACUUM çalıştırılmadı), versionAsOf 0 ve 1 okunabilir kalır.
Çıktı: kanit/adim03-optimize.txt · ölçümler kanit/olcumler.csv

Çalıştırma: docker compose exec -T spark spark-submit is/adim03_optimize.py [--tarih YYYY-AA-GG]
"""
import argparse
import collections
import sys

sys.stdout.reconfigure(line_buffering=True)
sys.path.insert(0, "/kit/is")
sys.path.insert(0, "/kit/analiz")
import hat_ortak as H  # noqa: E402
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tarih", help="birleştirilecek bölüm; verilmezse en çok dosyası olan bölüm")
ADIM = "adim-03"
spark = SparkSession.builder.appName("adim03-optimize").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
H.oturum_ayarla(spark)
GUN = ap.parse_args().tarih or collections.Counter(
    d.split("tarih=")[1].split("/")[0] for d in spark.read.format("delta").load(H.TABLO_OLAY).inputFiles()).most_common(1)[0][0]
print(f"birleştirilecek bölüm: tarih={GUN}")


def durum(etiket, surum=None):
    oku = spark.read.format("delta")
    t = (oku.option("versionAsOf", surum) if surum is not None else oku).load(H.TABLO_OLAY)
    gun = t.filter(F.col("tarih") == GUN)
    dosya_gun, dosya_tum, n_gun, n_tum = len(gun.inputFiles()), len(t.inputFiles()), gun.count(), t.count()
    print(f"{etiket}: tarih={GUN} dosya {dosya_gun} · satır {n_gun:,} || bütün tablo dosya {dosya_tum} · satır {n_tum:,}")
    return dosya_gun, dosya_tum, n_gun, n_tum


once = durum("ÖNCE (güncel sürüm)")
sonuc = spark.sql(f"OPTIMIZE delta.`{H.TABLO_OLAY}` WHERE tarih = '{GUN}'").first()
m = sonuc["metrics"]
print(f"OPTIMIZE: numFilesRemoved={m['numFilesRemoved']} numFilesAdded={m['numFilesAdded']} "
      f"numBatches={m['numBatches']} filesRemoved.totalSize={m['filesRemoved']['totalSize']:,} B "
      f"filesAdded.totalSize={m['filesAdded']['totalSize']:,} B")
sonra = durum("SONRA (güncel sürüm)")
print(f"satır sayısı değişmedi mi: bölüm {'EVET' if once[2] == sonra[2] else 'HAYIR'} · tablo {'EVET' if once[3] == sonra[3] else 'HAYIR'}")

print(f"\nDESCRIBE HISTORY delta.`{H.TABLO_OLAY}`")
for r in (spark.sql(f"DESCRIBE HISTORY delta.`{H.TABLO_OLAY}`")
               .select("version", "timestamp", "operation", "operationParameters", "operationMetrics").orderBy("version").collect()):
    om = r["operationMetrics"] or {}
    ek = (f"numRemovedFiles={om.get('numRemovedFiles')} numAddedFiles={om.get('numAddedFiles')} "
          f"predicate={r['operationParameters'].get('predicate')}") if r["operation"] == "OPTIMIZE" else \
         f"mode={r['operationParameters'].get('mode')} numFiles={om.get('numFiles')} numOutputRows={om.get('numOutputRows')}"
    print(f"  v{r['version']} {r['timestamp']} {r['operation']:8s} {ek}")
son = spark.sql(f"DESCRIBE HISTORY delta.`{H.TABLO_OLAY}`").agg(F.max("version")).first()[0]
print("\nzaman yolculuğu (OPTIMIZE eski sürümleri bozmaz):")
for v in range(son + 1):
    durum(f"  versionAsOf {v}", v)

kosul = f"Delta OPTIMIZE log_olay WHERE tarih='{GUN}'; Uye C onayi"
olcum.ekle(ADIM, f"OPTIMIZE oncesi tarih={GUN} veri dosyasi", kosul, 1, once[0], "dosya")
olcum.ekle(ADIM, f"OPTIMIZE sonrasi tarih={GUN} veri dosyasi", kosul, 1, sonra[0], "dosya")
olcum.ekle(ADIM, "OPTIMIZE oncesi log_olay veri dosyasi (butun tablo)", kosul, 1, once[1], "dosya")
olcum.ekle(ADIM, "OPTIMIZE sonrasi log_olay veri dosyasi (butun tablo)", kosul, 1, sonra[1], "dosya")
olcum.ekle(ADIM, "OPTIMIZE ile olusan log_olay surumu", kosul, 1, son, "surum")
olcum.ekle(ADIM, f"OPTIMIZE sonrasi tarih={GUN} satir (once ile ayni olmali)", kosul, 1, sonra[2], "satir")
spark.stop()
