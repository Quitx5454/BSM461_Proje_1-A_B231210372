# -*- coding: utf-8 -*-
"""Tek Kafka bölümünün Spark ile tüketim hızını ölçmek için deneme işi."""
import json
import time
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("z8-bolum-hiz-deneyi").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
source = (spark.readStream.format("kafka")
          .option("kafka.bootstrap.servers", "kafka:29092")
          .option("subscribe", "z8-hiz-deneyi")
          .option("startingOffsets", "earliest").load())
query = (source.writeStream.format("memory").queryName("z8_hiz")
         .outputMode("append").trigger(availableNow=True).start())
query.awaitTermination()
for progress in query.recentProgress:
    print("Z8_PROGRESS " + json.dumps(progress, ensure_ascii=True), flush=True)
spark.stop()
