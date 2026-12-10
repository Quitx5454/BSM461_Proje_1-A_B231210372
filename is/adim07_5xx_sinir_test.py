"""Toplu T2 ve akışın 5xx sınırını küçük yapay veriyle doğrula."""
import json
import sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
import hat_ortak as H
sys.path.insert(0, '/kit/analiz')
from olcum import ekle

p = Path('/kit/kanit/adim07-5xx-sinir-test.json')
if p.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
spark = SparkSession.builder.appName('z10-5xx-sinir').getOrCreate()
spark.sparkContext.setLogLevel('WARN')
df = spark.createDataFrame([('/test', 'TR', 'test', x) for x in (499, 500, 599, 600, None)], 'yol_norm string, ulke string, kurum_turu string, durum long')
batch = H.t2_sorgu(df).first().asDict()
stream = df.agg(F.sum(F.when((F.col('durum') >= 500) & (F.col('durum') < 600), 1).otherwise(0)).alias('hata'), F.count('durum').alias('durumlu')).first().asDict()
assert batch['hata_5xx'] == stream['hata'] == 2
assert batch['durumlu_istek'] == stream['durumlu'] == 4
r = {'durumlar': [499, 500, 599, 600, None], 'toplu_5xx': batch['hata_5xx'], 'akis_5xx': stream['hata'], 'durumlu': stream['durumlu'], 'sonuc': 'basarili'}
with p.open('x', encoding='utf-8') as f:
    json.dump(r, f, ensure_ascii=False, indent=2)
ekle('adim-07', 'Z10 5xx sinir testi', '499 500 599 600 null; toplu ve akis ifadesi', 1, 2, '5xx kayit')
print(json.dumps(r, ensure_ascii=False))
spark.stop()
