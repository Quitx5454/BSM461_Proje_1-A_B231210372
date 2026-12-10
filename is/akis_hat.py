# -*- coding: utf-8 -*-
"""Z8 deneme hattı: Kafka -> ayıklanmış Parquet -> pencereli sonuçlar.

Her deneme ayrı --deney adı kullanır. Watermark ve eşik deney parametreleridir;
nihai mimari kararı anlamına gelmez.
"""
import argparse
import json
import re
import hashlib
import urllib.request
import os
import time
from datetime import datetime, timezone
from pyspark.sql import SparkSession, functions as F, types as T
from hat_ortak import SEMA, ALANLAR, anahtar_oku, maske_udf

ap = argparse.ArgumentParser()
ap.add_argument("--asama", choices=["temizle", "analiz"], required=True)
ap.add_argument("--deney", required=True)
ap.add_argument("--konu", default="z8-hiz-deneyi")
ap.add_argument("--watermark", default="10 minutes")
ap.add_argument("--esik", type=float, required=True)
ap.add_argument("--available-now", action="store_true")
ap.add_argument("--max-offsets", type=int, default=0)
ap.add_argument("--es-cikti", action="store_true", help="pencere güncellemelerini Elasticsearch'e yaz")
ap.add_argument("--es-on-ek", help="Elasticsearch indeks öneki; varsayılan z8-<deney>")
ap.add_argument("--girdi-deney", help="yalnızca analiz: mevcut temiz S3 girdisi; checkpoint ayrı kalır")
ap.add_argument("--deney-es-bekle", action="store_true", help="yalnızca kontrollü Z11 deneyi: ES yazımından önce bekle")
args = ap.parse_args()
if not re.fullmatch(r"[a-z0-9-]+", args.deney):
    ap.error("deney adı yalnızca küçük harf, rakam ve tire içermeli")
if args.es_on_ek and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.es_on_ek):
    ap.error("ES öneki küçük harf, rakam ve tire içermeli")
if args.girdi_deney and not re.fullmatch(r"[a-z0-9-]+", args.girdi_deney):
    ap.error("girdi-deney adı yalnızca küçük harf, rakam ve tire içermeli")
if not 0 <= args.esik <= 1:
    ap.error("eşik 0 ile 1 arasında olmalı")

spark = SparkSession.builder.appName("z8-" + args.deney + "-" + args.asama).getOrCreate()
spark.sparkContext.setLogLevel("WARN")
spark.conf.set("spark.sql.session.timeZone", "UTC")
base = "s3a://islenmis/z8/" + args.deney

def tetikle(writer):
    return writer.trigger(availableNow=True) if args.available_now else writer.trigger(processingTime="30 seconds")

if args.asama == "temizle":
    reader = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", "kafka:29092")
              .option("subscribe", args.konu).option("startingOffsets", "earliest"))
    if args.max_offsets:
        reader = reader.option("maxOffsetsPerTrigger", args.max_offsets)
    kafka = reader.load()
    parsed = kafka.select(F.from_json(F.col("value").cast("string"), SEMA).alias("o"),
                          F.col("timestamp").alias("kafka_zamani")).select("o.*", "kafka_zamani")
    temiz = (parsed.withColumn("olay_zamani", F.to_timestamp("olay_zamani"))
             .filter(F.col("olay_zamani").isNotNull() & F.col("ip").isNotNull() & F.col("yontem").isNotNull())
             .withWatermark("olay_zamani", args.watermark)
             .dropDuplicatesWithinWatermark(ALANLAR)
             .withColumn("yol_norm", F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}"))
             .withColumn("ip_maskeli", maske_udf(anahtar_oku())("ip")).drop("ip"))
    writer = (temiz.writeStream.format("parquet").outputMode("append")
              .option("path", base + "/olaylar")
              .option("checkpointLocation", base + "/checkpoint-temiz"))
    queries = [tetikle(writer).start()]
else:
    clean_schema = T.StructType([f for f in SEMA.fields if f.name not in ("ip", "olay_zamani")] + [
        T.StructField("olay_zamani", T.TimestampType()), T.StructField("kafka_zamani", T.TimestampType()),
        T.StructField("yol_norm", T.StringType()), T.StructField("ip_maskeli", T.StringType())])
    input_base = "s3a://islenmis/z8/" + (args.girdi_deney or args.deney)
    events = (spark.readStream.schema(clean_schema).parquet(input_base + "/olaylar")
              .withWatermark("olay_zamani", args.watermark))
    win = F.window("olay_zamani", "5 minutes", "1 minute")
    totals = (events.groupBy(win).agg(F.count("durum").alias("durumlu"),
              F.sum(F.when((F.col("durum") >= 500) & (F.col("durum") < 600), 1).otherwise(0)).alias("hata"))
              .withColumn("oran", F.when(F.col("durumlu") > 0, F.col("hata") / F.col("durumlu")))
              .withColumn("esik_asildi", F.col("oran") > F.lit(args.esik)))
    paths = (events.filter(F.col("yol_norm").isNotNull() & F.col("sure_ms").isNotNull())
             .groupBy(win, "yol_norm").agg(F.count("*").alias("istek"), F.avg("sure_ms").alias("ortalama_ms"),
             F.expr("percentile_approx(sure_ms, 0.95, 10000)").alias("p95_ms")))
    queries = []
    def goster(name):
        def yaz(batch, batch_id):
            print("Z8_SONUC " + name + " parti=" + str(batch_id), flush=True)
            if name == "yollar":
                batch = batch.orderBy(F.col("window.start").desc(), F.col("ortalama_ms").desc())
            else:
                batch = batch.orderBy(F.col("window.start").desc())
            batch.show(1000, truncate=False)
            rows = batch.toJSON().collect()
            yayin_zamani = datetime.now(timezone.utc).isoformat()
            if args.es_cikti and rows:
                if args.deney_es_bekle:
                    marker = "/tmp/z11-es-devam-" + args.deney
                    print("Z11_ES_YAZMA_BEKLIYOR " + name, flush=True)
                    deadline = time.monotonic() + 180
                    while not os.path.exists(marker):
                        if time.monotonic() >= deadline:
                            raise RuntimeError("Z11 deney işareti zamanında gelmedi")
                        time.sleep(0.2)
                operations = []
                for row in rows:
                    record = json.loads(row)
                    identity = [record["window"]["start"], record["window"]["end"], record.get("yol_norm")]
                    doc_id = hashlib.sha256(json.dumps(identity, ensure_ascii=True).encode("utf-8")).hexdigest()
                    record["yayin_zamani_utc"] = yayin_zamani
                    prefix = args.es_on_ek or "z8-" + args.deney
                    operations.append(json.dumps({"index": {"_index": prefix + "-" + name, "_id": doc_id}}))
                    operations.append(json.dumps(record, ensure_ascii=False))
                payload = ("\n".join(operations) + "\n").encode("utf-8")
                request = urllib.request.Request("http://elasticsearch:9200/_bulk", data=payload,
                                                 headers={"Content-Type": "application/x-ndjson"})
                with urllib.request.urlopen(request, timeout=30) as response:
                    result = json.load(response)
                if result.get("errors"):
                    raise RuntimeError("Elasticsearch bulk işlemlerinden en az biri başarısız")
            with open("/kit/kanit/adim04-" + args.deney + "-" + name + "-sonuc.jsonl", "a", encoding="utf-8") as out:
                for row in rows:
                    record = json.loads(row)
                    record["yayin_zamani_utc"] = yayin_zamani
                    record["parti"] = batch_id
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
        return yaz
    for name, df in [("oran", totals), ("yollar", paths)]:
        writer = (df.writeStream.foreachBatch(goster(name)).outputMode("update")
                  .option("checkpointLocation", base + "/checkpoint-" + name))
        queries.append(tetikle(writer).start())

progress_path = "/kit/kanit/adim04-" + args.deney + "-" + args.asama + "-progress.jsonl"
if not args.available_now:
    # Herhangi bir sorgunun hatası diğer sorgu beklenirken gizlenmemeli.
    spark.streams.awaitAnyTermination()
for query in queries:
    query.awaitTermination()
    for progress in query.recentProgress:
        print("Z8_PROGRESS " + json.dumps(progress, ensure_ascii=True), flush=True)
        with open(progress_path, "a", encoding="utf-8") as out:
            out.write(json.dumps(progress, ensure_ascii=True) + "\n")
spark.stop()
