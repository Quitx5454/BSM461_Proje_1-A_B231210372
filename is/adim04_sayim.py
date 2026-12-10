# -*- coding: utf-8 -*-
"""Z8 deneyinde ham Kafka, kusurlu ve tekil kayıtlarla S3 çıktısını karşılaştır."""
import argparse
import json
import sys
from pyspark.sql import SparkSession, functions as F
from hat_ortak import SEMA, ALANLAR, anahtar_oku, maske_udf
sys.path.insert(0, "/kit/analiz")
from olcum import ekle

p = argparse.ArgumentParser()
p.add_argument("--deney", required=True)
p.add_argument("--konu", required=True)
p.add_argument("--watermark", default="10 dk")
a = p.parse_args()
spark = SparkSession.builder.appName("z8-sayim-" + a.deney).getOrCreate()
spark.sparkContext.setLogLevel("WARN")
raw = (spark.read.format("kafka").option("kafka.bootstrap.servers", "kafka:29092")
       .option("subscribe", a.konu).option("startingOffsets", "earliest")
       .option("endingOffsets", "latest").load())
parsed = raw.select(F.from_json(F.col("value").cast("string"), SEMA).alias("o"),
                    F.col("timestamp").alias("kafka_zamani")).select("o.*", "kafka_zamani")
valid = parsed.filter(F.to_timestamp("olay_zamani").isNotNull() & F.col("ip").isNotNull() & F.col("yontem").isNotNull())
result = {"kafka_mesaj": parsed.count(), "gecerli_mesaj": valid.count(),
          "tekil_gecerli": valid.select(*ALANLAR).dropDuplicates().count(),
          "s3_temiz": spark.read.parquet("s3a://islenmis/z8/" + a.deney + "/olaylar").count()}
result["kirli_mesaj"] = result["kafka_mesaj"] - result["gecerli_mesaj"]
result["tekrar"] = result["gecerli_mesaj"] - result["tekil_gecerli"]
result["eksik_veya_fazla"] = result["tekil_gecerli"] - result["s3_temiz"]
cols = [c for c in ALANLAR if c != "ip"] + ["ip_maskeli"]
expected = (valid.select(*ALANLAR).dropDuplicates()
            .withColumn("olay_zamani", F.to_timestamp("olay_zamani"))
            .withColumn("ip_maskeli", maske_udf(anahtar_oku())("ip")).select(*cols))
actual = spark.read.parquet("s3a://islenmis/z8/" + a.deney + "/olaylar").select(*cols)
result["eksik_kayit"] = expected.exceptAll(actual).count()
result["fazla_kayit"] = actual.exceptAll(expected).count()
lag = valid.select((F.col("kafka_zamani").cast("double") - F.to_timestamp("olay_zamani").cast("double")).alias("gecikme"))
result["gecikme_p80_s"] = lag.approxQuantile("gecikme", [0.8], 0.001)[0]
kosul = "konu=" + a.konu + "; deney=" + a.deney + "; watermark " + a.watermark + "; 3000 offset/parti"
for name, value in result.items():
    ekle("adim-04", "Z8 " + name, kosul, 1, value, "s" if name.endswith("_s") else "kayit")
with open("/kit/kanit/adim04-" + a.deney + "-sayim.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False), flush=True)
spark.stop()
