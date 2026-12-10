"""Güncel Delta tablosundaki 5xx dışı yüksek durum kodlarını okur."""
import json
import sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
import hat_ortak as H
sys.path.insert(0, '/kit/analiz')
from olcum import ekle

p = Path('/kit/kanit/adim07-durum-kontrol.json')
if p.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
spark = SparkSession.builder.appName('z10-durum-kontrol').getOrCreate()
spark.sparkContext.setLogLevel('WARN')
df = spark.read.format('delta').load(H.TABLO_OLAY)
version = spark.sql('DESCRIBE HISTORY delta.`' + H.TABLO_OLAY + '`').select('version').first()[0]
r = df.agg(F.count('*').alias('toplam'), F.sum(F.when(F.col('durum') >= 600, 1).otherwise(0)).alias('durum_600_ustu'), F.sum(F.when(F.col('durum') >= 500, 1).otherwise(0)).alias('eski'), F.sum(F.when(F.col('durum').between(500,599), 1).otherwise(0)).alias('dogru')).first().asDict()
r['surum'] = version
with p.open('x', encoding='utf-8') as f:
    json.dump(r, f, ensure_ascii=False, indent=2)
for name in ('toplam', 'durum_600_ustu', 'eski', 'dogru'):
    ekle('adim-07', 'Z10 durum kontrol ' + name, 'guncel Delta v' + str(version), 1, r[name], 'kayit')
print(json.dumps(r, ensure_ascii=False))
spark.stop()
