# -*- coding: utf-8 -*-
"""Adım 3 · Z7 atomik yazma deneyi — Delta ile çıplak Parquet, yarıda kesilen yazma.

Aşamalar (analiz/adim03_atomik_kes.py sırayla çağırır):
  hazirla : 3.000.000 satırı (ham JSON, surum=0) hedefe tam olarak yazar (overwrite) → sağlam bir "önceki sürüm"
  kes     : aynı 3.000.000 satırı surum=1 ile overwrite olarak yazmaya başlar; "YAZMA BASLADI" yazar ve
            dışarıdan gelen kesinti sinyaliyle yarıda kesilir
  denetle : depodaki dosyaları sayar (veri, _temporary, _SUCCESS, _delta_log) ve tabloyu okur:
            kaç satır, hangi surum, hata var mı; Delta'da geçmiş ve tablonun başvurduğu dosya sayısı
Hedefler: Delta  s3a://tablolar/deney/atomik_delta_<sinyal>[_<tetik>] · Parquet  s3a://islenmis/deney/atomik_parquet_<sinyal>[_<tetik>]
(her sinyal ve tetik ayrı klasör: bir deneyin artığı ötekinin sayımına karışmaz, hiçbir şey silinmez)
Yazma: partitionBy("tarih"), zstd, repartition yok (görevler okurken yazar → dosyalar yazma boyunca birikir).

Çalıştırma: docker compose exec -T spark spark-submit is/adim03_atomik.py --tur delta|parquet --asama hazirla|kes|denetle --sinyal int|kill [--tetik erken|gorev|commit]
"""
import argparse
import sys
import time

sys.stdout.reconfigure(line_buffering=True)
sys.path.insert(0, "/kit/is")
import hat_ortak as H  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tur", choices=["delta", "parquet"], required=True)
ap.add_argument("--asama", choices=["hazirla", "kes", "denetle"], required=True)
ap.add_argument("--sinyal", choices=["int", "kill"], required=True, help="her sinyal kendi klasörüne yazar")
ap.add_argument("--tetik", choices=["erken", "gorev", "commit"], default="erken", help="her tetik kendi klasörüne yazar")
a = ap.parse_args()
YER = ({"delta": "s3a://tablolar/deney/atomik_delta", "parquet": "s3a://islenmis/deney/atomik_parquet"}[a.tur]
       + "_" + a.sinyal + ("" if a.tetik == "erken" else "_" + a.tetik))

spark = SparkSession.builder.appName(f"adim03-atomik-{a.tur}-{a.asama}").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
H.oturum_ayarla(spark)


def veri(surum):
    return (H.ham_oku(spark).withColumn("olay_zamani", F.to_timestamp("olay_zamani"))
             .withColumn("tarih", F.to_date("olay_zamani")).withColumn("surum", F.lit(surum)))


def yaz(df):
    df.write.format(a.tur).mode("overwrite").partitionBy("tarih").save(YER)


def dosyalar():
    p = spark._jvm.org.apache.hadoop.fs.Path(YER)
    fs = p.getFileSystem(spark._jsc.hadoopConfiguration())
    if not fs.exists(p):
        return None
    it = fs.listFiles(p, True)
    say = {"veri (.parquet, gizli klasör dışı)": 0, "_temporary altında": 0, "_SUCCESS": 0, "_delta_log": 0, "diğer": 0}
    while it.hasNext():
        k = it.next().getPath().toString()[len(YER):]
        if "/_temporary/" in k or k.startswith("/_temporary"):
            say["_temporary altında"] += 1
        elif "/_delta_log/" in k:
            say["_delta_log"] += 1
        elif k.endswith("_SUCCESS"):
            say["_SUCCESS"] += 1
        elif k.endswith(".parquet"):
            say["veri (.parquet, gizli klasör dışı)"] += 1
        else:
            say["diğer"] += 1
    return say


if a.asama == "hazirla":
    t0 = time.time()
    yaz(veri(0))
    print(f"hazırlandı: {YER} · surum=0 · {spark.read.format(a.tur).load(YER).count():,} satır · {time.time() - t0:.1f} s")

elif a.asama == "kes":
    df = veri(1)
    hc = spark._jsc.hadoopConfiguration()
    print(f"committer: {hc.get('mapreduce.outputcommitter.factory.scheme.s3a') or 'FileOutputCommitter'} · "
          f"algorithm.version={hc.get('mapreduce.fileoutputcommitter.algorithm.version')}")
    print(f"YAZMA BASLADI {time.strftime('%H:%M:%S')}")
    t0 = time.time()
    yaz(df)
    print(f"YAZMA BITTI ({time.time() - t0:.1f} s) — kesinti gelmeden bitti")

else:
    print(f"depo: {YER}")
    d = dosyalar()
    print("dosyalar: " + ("(klasör yok)" if d is None else " · ".join(f"{k} {v}" for k, v in d.items())))
    try:
        t = spark.read.format(a.tur).load(YER)
        n = t.count()
        print(f"okuma: {n:,} satır · surum dağılımı: " +
              ", ".join(f"surum={r['surum']}: {r['count']:,}" for r in t.groupBy("surum").count().orderBy("surum").collect()))
        if a.tur == "delta":
            print(f"tablonun başvurduğu veri dosyası: {len(t.inputFiles())}")
            for r in spark.sql(f"DESCRIBE HISTORY delta.`{YER}`").select("version", "timestamp", "operation",
                                                                          "operationMetrics").collect():
                om = r["operationMetrics"] or {}
                print(f"geçmiş: v{r['version']} {r['timestamp']} {r['operation']} "
                      f"numFiles={om.get('numFiles')} numOutputRows={om.get('numOutputRows')}")
    except Exception as e:                                   # okuyucunun gördüğü hata da sonuçtur
        print(f"okuma HATASI: {type(e).__name__}: {str(e).splitlines()[0][:300]}")
    if a.tur == "parquet":
        try:
            n = spark.read.schema(veri(0).schema).parquet(YER).count()
            print(f"şema elle verilerek okuma: {n:,} satır")
        except Exception as e:
            print(f"şema elle verilerek okuma HATASI: {type(e).__name__}: {str(e).splitlines()[0][:300]}")
spark.stop()
