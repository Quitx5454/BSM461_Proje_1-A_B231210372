# -*- coding: utf-8 -*-
"""Kısa watermark çıktısının satır sayısını aynı kaynaklı uzun deneyle karşılaştır."""
import json
import sys
from pyspark.sql import SparkSession
sys.path.insert(0, "/kit/analiz")
from olcum import ekle

spark = SparkSession.builder.appName("z8-kisa-karsilastirma").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
for rate in ("05", "30"):
    with open("/kit/kanit/adim04-gec" + rate + "-sayim.json", encoding="utf-8") as source:
        expected = json.load(source)["tekil_gecerli"]
    actual = spark.read.parquet("s3a://islenmis/z8/kisa" + rate + "/olaylar").count()
    difference = expected - actual
    progress = [json.loads(s) for s in open("/kit/kanit/adim04-kisa" + rate + "-temizle-progress.jsonl", encoding="utf-8")]
    dropped = sum(op["numRowsDroppedByWatermark"] for row in progress for op in row.get("stateOperators", []))
    result = {"uzun_watermark_tekil": expected, "kisa_s3": actual,
              "fark": difference, "fark_yuzde": 100 * difference / expected,
              "watermark_atilan_mesaj": dropped}
    for name, value in result.items():
        ekle("adim-04", "Z8 kisa " + name, "gec oran " + rate + "; 2 dk watermark; 3000 offset/parti", 1,
             value, "%" if name.endswith("yuzde") else "kayit")
    with open("/kit/kanit/adim04-kisa" + rate + "-sayim.json", "w", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
    print(rate, json.dumps(result), flush=True)
spark.stop()
