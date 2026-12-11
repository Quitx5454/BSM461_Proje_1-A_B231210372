# -*- coding: utf-8 -*-
"""%30 deneyini Kafka, temiz S3 ve ayrı streaming pencere çıktısıyla karşılaştır."""
import json
import sys
from pathlib import Path
from pyspark.sql import SparkSession, functions as F, Window
import hat_ortak as H
sys.path.insert(0, '/kit/analiz')
from olcum import ekle

out = Path('/kit/kanit/adim10-gec30-karsilastirma.json')
if out.exists():
    raise SystemExit('Kanıt zaten var, üzerine yazılmaz')
spark = SparkSession.builder.appName('z8-gec30-karsilastirma').getOrCreate()
spark.sparkContext.setLogLevel('WARN')
spark.conf.set('spark.sql.session.timeZone', 'UTC')
raw = (spark.read.format('kafka').option('kafka.bootstrap.servers', 'kafka:29092')
       .option('subscribe', 'z8-gec30').option('startingOffsets', 'earliest')
       .option('endingOffsets', 'latest').load())
events = raw.select(F.from_json(F.col('value').cast('string'), H.SEMA).alias('o')).select('o.*')
valid = events.filter(F.to_timestamp('olay_zamani').isNotNull() & F.col('ip').isNotNull() & F.col('yontem').isNotNull())
cols = [c for c in H.ALANLAR if c != 'ip'] + ['ip_maskeli']
expected = (valid.select(*H.ALANLAR).dropDuplicates().withColumn('olay_zamani', F.to_timestamp('olay_zamani'))
            .withColumn('ip_maskeli', H.maske_udf(H.anahtar_oku())('ip')).select(*cols))
clean = spark.read.parquet('s3a://islenmis/z8/gec30/olaylar')
actual = clean.select(*cols)
window = F.window('olay_zamani', '5 minutes', '1 minute')
base = clean.groupBy(window).agg(F.count('durum').alias('durumlu'),
       F.sum(F.when(F.col('durum').between(500, 599), 1).otherwise(0)).alias('hata'))
base = base.select(F.col('window.start').alias('baslangic'), F.col('window.end').alias('bitis'), 'durumlu', 'hata')
by_path = (clean.filter(F.col('yol_norm').isNotNull() & F.col('sure_ms').isNotNull())
           .groupBy(window, 'yol_norm').agg(F.count('*').alias('istek'), F.avg('sure_ms').alias('ortalama_ms'),
           F.expr('percentile_approx(sure_ms, 0.95, 10000)').alias('p95_ms'))
           .select(F.col('window.start').alias('baslangic'), F.col('window.end').alias('bitis'), 'yol_norm',
                   'istek', F.round('ortalama_ms', 6).alias('ortalama_ms'), F.round('p95_ms', 6).alias('p95_ms')))

def latest(name, path_keys):
    df = spark.read.json('/kit/kanit/adim04-gec30kontrol01-' + name + '-sonuc.jsonl')
    df = df.withColumn('baslangic', F.to_timestamp('window.start')).withColumn('bitis', F.to_timestamp('window.end'))
    order = Window.partitionBy('baslangic', 'bitis', *path_keys).orderBy(F.desc('parti'))
    return df.withColumn('rn', F.row_number().over(order)).filter('rn = 1')

stream_total = latest('oran', []).select('baslangic', 'bitis', 'durumlu', 'hata')
stream_path = latest('yollar', ['yol_norm']).select('baslangic', 'bitis', 'yol_norm', 'istek',
              F.round('ortalama_ms', 6).alias('ortalama_ms'), F.round('p95_ms', 6).alias('p95_ms'))
result = {'kafka_mesaj': events.count(), 'gecerli_mesaj': valid.count(), 'gecerli_tekil': expected.count(),
          's3_temiz': actual.count(), 's3_eksik_kayit': expected.exceptAll(actual).count(),
          's3_fazla_kayit': actual.exceptAll(expected).count(), 'referans_oran_pencere': base.count(),
          'akis_oran_pencere': stream_total.count(), 'oran_eksik_veya_farkli': base.exceptAll(stream_total).count(),
          'oran_fazla_veya_farkli': stream_total.exceptAll(base).count(), 'referans_yol_pencere': by_path.count(),
          'akis_yol_pencere': stream_path.count(), 'yol_eksik_veya_farkli': by_path.exceptAll(stream_path).count(),
          'yol_fazla_veya_farkli': stream_path.exceptAll(by_path).count()}
with out.open('x', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
for key, value in result.items():
    ekle('adim-10', 'Z8 gec30 ' + key, 'Kafka/S3 ve yeni checkpoint ile available-now analiz; 10 dk; Windows-Yerel', 1, value, 'kayit' if 'kayit' in key or 'mesaj' in key or key in ('gecerli_tekil','s3_temiz') else 'pencere')
print(json.dumps(result, ensure_ascii=False), flush=True)
spark.stop()
