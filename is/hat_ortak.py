# -*- coding: utf-8 -*-
"""Toplu hattın ortak parçaları — is/toplu_hat.py ve Adım 3 deney betikleri bu modülü kullanır.

Temizleme sırası (CLAUDE.md karar 9):
  kirli ayırma → tam kayıt üzerinden tekrar ayıklama → yol_norm → ip_bilgisi ile join
  → ip'yi HMAC-SHA256 ile maskele (ip_maskeli), ham ip sütununu at → toplulaştırma
Kirli veri (karar 8, 12): olay_zamani / ip / yontem eksik ya da null → karantina tablosu.
  yol, durum, sure_ms, bayt, ajan eksik ya da null → ana tabloda null kalır.
Saat dilimi (karar 13): tarih= bölümü UTC; "günün saati" Europe/Istanbul.
Gizli anahtar (karar 11): IP_MASKE_ANAHTARI ortam değişkeninden ya da /kit/.env'den okunur; hiçbir yere yazılmaz.
"""
import hashlib
import hmac
import os

from pyspark.sql import functions as F, types as T

HAM = "s3a://ham/log/"
BOYUT = "s3a://ham/boyut/log/ip_bilgisi.csv"
TABLO_OLAY = "s3a://tablolar/log_olay"
TABLO_KARANTINA = "s3a://tablolar/log_karantina"
TABLO_T1 = "s3a://tablolar/log_t1_saat"
TABLO_T2 = "s3a://tablolar/log_t2_hata_yol"
SAAT_DILIMI = "Europe/Istanbul"
KODEK = "zstd"                          # karar 4

SEMA = T.StructType([
    T.StructField("olay_zamani", T.StringType()),
    T.StructField("ip", T.StringType()),
    T.StructField("yontem", T.StringType()),
    T.StructField("yol", T.StringType()),
    T.StructField("durum", T.LongType()),
    T.StructField("bayt", T.LongType()),
    T.StructField("sure_ms", T.DoubleType()),
    T.StructField("ajan", T.StringType()),
])
ALANLAR = [f.name for f in SEMA.fields]
BOYUT_SEMA = T.StructType([T.StructField(a, T.StringType()) for a in ("ip", "ulke", "kurum_turu")])
ZORUNLU = ["olay_zamani", "ip", "yontem"]     # karar 8: bunlardan biri yoksa karantina


def oturum_ayarla(spark):
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    spark.conf.set("spark.sql.parquet.compression.codec", KODEK)


def anahtar_oku():
    """IP_MASKE_ANAHTARI'nı okur (önce ortam, sonra /kit/.env). Değeri asla yazdırmaz."""
    deger = os.environ.get("IP_MASKE_ANAHTARI")
    if not deger and os.path.exists("/kit/.env"):
        for satir in open("/kit/.env", encoding="utf-8"):
            if satir.startswith("IP_MASKE_ANAHTARI="):
                deger = satir.split("=", 1)[1].strip()
    if not deger:
        raise SystemExit("IP_MASKE_ANAHTARI yok: depo kökünde `printf 'IP_MASKE_ANAHTARI=%s\\n' \"$(openssl rand -hex 32)\" > .env`")
    anahtar = bytes.fromhex(deger)
    if len(anahtar) < 32:
        raise SystemExit("IP_MASKE_ANAHTARI en az 32 bayt (64 hex karakter) olmalı")
    return anahtar


def maske_udf(anahtar):
    """ip → HMAC-SHA256(anahtar, ip) hex. Anahtar kapanışta durur; plana yalnızca UDF adı düşer."""
    def ip_maskele(ip):
        if ip is None:
            return None
        return hmac.new(anahtar, ip.encode("utf-8"), hashlib.sha256).hexdigest()
    return F.udf(ip_maskele, T.StringType())


def ham_oku(spark, yol=HAM):
    # Şema elle verilir (çıkarım bütün veriyi bir kez fazladan okur: Adım 2'de 2,131 s ↔ 1,010 s).
    # Klasör adından gelen tarih sütunu atılır; tarih olay zamanından yeniden hesaplanır.
    return spark.read.schema(SEMA).json(yol).drop("tarih")


def kirli_kosul():
    return F.col("olay_zamani").isNull() | F.to_timestamp("olay_zamani").isNull() | \
        F.col("ip").isNull() | F.col("yontem").isNull()


def karantina(df, maske):
    kusur = F.concat_ws(",", *[F.when(F.col(c).isNull(), F.lit(c)) for c in ZORUNLU],
                        F.when(F.col("olay_zamani").isNotNull() & F.to_timestamp("olay_zamani").isNull(),
                               F.lit("olay_zamani_bicim")))
    return (df.filter(kirli_kosul())
              .withColumn("kusur", kusur)
              .withColumn("kaynak_dosya", F.input_file_name())
              .withColumn("ip_maskeli", maske(F.col("ip"))).drop("ip"))


def temiz_zincir(spark, df, maske):
    """Ham satırlardan temiz olay tablosunun satırlarına kadar olan zincir (toplulaştırma öncesi)."""
    temiz = df.filter(~kirli_kosul())                                      # 1. kirli ayırma
    temiz = temiz.dropDuplicates(ALANLAR)                                  # 2. tam kayıt tekrar ayıklama
    temiz = (temiz.withColumn("olay_zamani", F.to_timestamp("olay_zamani"))
                  .withColumn("yol_norm", F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}")))   # 3. yol_norm
    boyut = spark.read.schema(BOYUT_SEMA).option("header", True).csv(BOYUT)
    temiz = temiz.join(boyut, "ip", "left")                                # 4. join (ipucu yok: eşik karar verir)
    temiz = temiz.withColumn("ip_maskeli", maske(F.col("ip"))).drop("ip")  # 5. maskele, ham ip'yi at
    yerel = F.from_utc_timestamp("olay_zamani", SAAT_DILIMI)
    return (temiz.withColumn("tarih", F.to_date("olay_zamani"))           # UTC gün (bölüm)
                 .withColumn("gun_tr", F.to_date(yerel))
                 .withColumn("saat_tr", F.hour(yerel)))


def t2_sorgu(temiz):
    """T2: en çok hata üreten yollar — yol_norm × ulke × kurum_turu; 5xx sayısı ve oranı.
    durum null satırlar istek sayısında görünür ama 5xx'e ve oran paydasına girmez (karar 12)."""
    return (temiz.withColumn("yol_norm", F.coalesce("yol_norm", F.lit("(bilinmiyor)")))
                 .groupBy("yol_norm", "ulke", "kurum_turu")
                 .agg(F.count(F.lit(1)).alias("istek"),
                      F.count("durum").alias("durumlu_istek"),
                      F.sum(F.when(F.col("durum").between(500, 599), 1).otherwise(0)).alias("hata_5xx"))
                 .withColumn("oran_5xx", F.col("hata_5xx") / F.col("durumlu_istek"))
                 .orderBy(F.desc("hata_5xx"), "yol_norm", "ulke", "kurum_turu"))


def t1_sorgu(olay):
    """T1: günün saatine (TR) göre trafik — her (TR günü, saat) kovasının istek sayısından saat başına ortalama."""
    kova = olay.groupBy("gun_tr", "saat_tr").count()
    return (kova.groupBy("saat_tr")
                .agg(F.count(F.lit(1)).alias("gun_sayisi"), F.sum("count").alias("toplam_istek"),
                     F.avg("count").alias("ortalama_istek"), F.min("count").alias("en_az"),
                     F.max("count").alias("en_cok"), F.stddev("count").alias("std"))
                .orderBy("saat_tr"))


def plan_metni(df, mod="formatted"):
    jvm = df.sparkSession._jvm
    return jvm.org.apache.spark.sql.api.python.PythonSQLUtils.explainString(df._jdf.queryExecution(), mod)


def exchange_say(plan):
    """Formatted planın ağacındaki shuffle Exchange ve BroadcastExchange düğümlerini sayar.
    AQE çalıştıktan sonra ağaçta hem '== Final Plan ==' hem '== Initial Plan ==' bulunur; yalnızca
    son plan sayılır. Dönüş: (shuffle Exchange, BroadcastExchange, ReusedExchange)."""
    agac = plan.split("\n\n", 1)[0]
    if "== Final Plan ==" in agac:
        agac = agac.split("== Final Plan ==", 1)[1].split("== Initial Plan ==", 1)[0]
    dugum = [s.lstrip(" +-:*|") for s in agac.splitlines()]
    return (sum(d.startswith("Exchange") for d in dugum),
            sum(d.startswith("BroadcastExchange") for d in dugum),
            sum(d.startswith("ReusedExchange") for d in dugum))
