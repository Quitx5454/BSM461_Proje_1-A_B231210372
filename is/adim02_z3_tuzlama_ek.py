# -*- coding: utf-8 -*-
"""Adım 2 · Z3 ek ölçüm — adim02_z3_bolumleme.py çıktısındaki üç açık noktayı ölçer:

  1. Tuzlu iki aşamalı IP sayımı "2 IP farklı" dedi. Null IP grubu eşittir-join'de eşleşmediği için mi?
     → null-güvenli join (eqNullSafe) ile yeniden karşılaştır.
  2. (ip, tuz) hash'lenince bir IP'nin 8 alt anahtarı aynı bölüme çakışabiliyor (en dolu÷ort 1,25–1,37 kaldı).
     İki çeşit daha: (c) sıcak IP için bölüm = (pmod(hash(ip),8) + tuz) mod 8 → 8 alt anahtar 8 ayrı bölüme;
     (d) sıcak IP'lere 64 tuz (alt anahtar sayısı artınca çakışma ortalaması küçülür).
  3. Tekrar ayıklamadan önce/sonra yol başına hata sıralamasının ilk 10'u yan yana.

Çalıştırma: docker compose exec -T spark spark-submit is/adim02_z3_tuzlama_ek.py
"""
import sys

sys.path.insert(0, "/kit/analiz")
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ADIM = "adim-02"
KAYNAK = "s3a://islenmis/deney/z2/snappy/"
B = 8
KOSUL = "s3a://islenmis/deney/z2/snappy/ (ham, temizlenmemis, 3000000 satir); 8 bolum"

spark = (SparkSession.builder.appName("adim02-z3-tuzlama-ek")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.parquet(KAYNAK).withColumn("yol_norm", F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}"))
N = df.count()
ALANLAR = ("olay_zamani", "yontem", "yol", "durum", "bayt", "sure_ms", "ajan")
TUZ8 = F.pmod(F.hash(*ALANLAR), F.lit(8))
TUZ64 = F.pmod(F.hash(*ALANLAR), F.lit(64))
ip_say = df.groupBy("ip").count()
sicak = [r["ip"] for r in ip_say.filter(F.col("count") > N / (2 * B)).collect()]
SICAK = F.col("ip").isin(sicak)

# ── 1. İki aşamalı sayım, null-güvenli karşılaştırma ───────────────────────
iki = df.withColumn("tuz", TUZ8).groupBy("ip", "tuz").count().groupBy("ip").agg(F.sum("count").alias("c2"))
j = ip_say.alias("a").join(iki.alias("b"), F.col("a.ip").eqNullSafe(F.col("b.ip")), "full_outer")
fark = j.filter(~F.col("count").eqNullSafe(F.col("c2"))).count()
print(f"1) tuzlu iki aşamalı IP sayımı = doğrudan sayım (null-güvenli join)? {'EVET' if fark == 0 else f'HAYIR ({fark})'} "
      f"· IP grubu {ip_say.count():,} (null dahil)")
olcum.ekle(ADIM, "Z3 tuzlu iki asamali IP sayimi dogrudan sayimla ayni mi (null-guvenli join)", KOSUL, 1, int(fark == 0), "1=evet")

# ── 2. Tuzlama çeşitleri ──────────────────────────────────────────────────
TABAN = F.pmod(F.hash("ip"), F.lit(B))
CESITLER = {
    "once: ip": TABAN,
    "(a) butun IP'ler (ip,tuz 0-7) hash": F.pmod(F.hash(F.col("ip"), TUZ8), F.lit(B)),
    "(b) sicak IP'ler (ip,tuz 0-7) hash": F.pmod(F.hash(F.col("ip"), F.when(SICAK, TUZ8).otherwise(F.lit(0))), F.lit(B)),
    "(c) sicak IP'ler bolum=(hash(ip)+tuz) mod 8": F.when(SICAK, F.pmod(TABAN + TUZ8, F.lit(B))).otherwise(TABAN),
    "(d) sicak IP'ler (ip,tuz 0-63) hash": F.pmod(F.hash(F.col("ip"), F.when(SICAK, TUZ64).otherwise(F.lit(0))), F.lit(B)),
}
print(f"\n2) sıcak IP (pay > %6,25): {sicak}")
for ad, ifade in CESITLER.items():
    d = dict(df.groupBy(ifade.alias("b")).count().collect())
    liste = [d.get(i, 0) for i in range(B)]
    en_dolu, en_bos = max(liste) / (N / B), min(liste) / (N / B)
    print(f"   {ad:46s} {liste} · en dolu÷ort {en_dolu:.3f} · en boş÷ort {en_bos:.3f}")
    if ad.startswith("(c)") or ad.startswith("(d)"):
        olcum.ekle(ADIM, f"Z3 tuzlama {ad}: en dolu bolum / ortalama", KOSUL + f"; sicak IP pay>1/16 ({len(sicak)} IP)", 1, round(en_dolu, 3), "oran")
        olcum.ekle(ADIM, f"Z3 tuzlama {ad}: en bos bolum / ortalama", KOSUL, 1, round(en_bos, 3), "oran")
# (b) ile en sık IP'nin 8 alt anahtarı hangi bölümlere düştü?
ust = sicak[0]
alt = (df.filter(F.col("ip") == ust).withColumn("tuz", TUZ8)
         .groupBy("tuz").agg(F.first(F.pmod(F.hash(F.col("ip"), F.col("tuz")), F.lit(B))).alias("bolum"), F.count(F.lit(1)).alias("n"))
         .orderBy("tuz").collect())
print(f"   (a/b) {ust} alt anahtarlarının bölümü: " + ", ".join(f"tuz{r['tuz']}→b{r['bolum']}" for r in alt)
      + f" · farklı bölüm: {len({r['bolum'] for r in alt})}/8")

# ── 3. Tekrar ayıklama: yol başına hata sıralaması, önce / sonra ──────────
dd = df.dropDuplicates()
for etiket, filtre in (("5xx", F.col("durum") >= 500), ("4xx+5xx", F.col("durum") >= 400)):
    a = df.filter(filtre).groupBy("yol_norm").count().orderBy(F.desc("count"), F.asc("yol_norm")).collect()
    b = dd.filter(filtre).groupBy("yol_norm").count().orderBy(F.desc("count"), F.asc("yol_norm")).collect()
    sb = {r["yol_norm"]: (i, r["count"]) for i, r in enumerate(b, 1)}
    print(f"\n3) yol_norm başına {etiket} sıralaması (önce → sonra)")
    for i, r in enumerate(a, 1):
        j2, c2 = sb[r["yol_norm"]]
        print(f"   {i:2d}. {str(r['yol_norm']):18s} {r['count']:>7,}  →  {j2:2d}. {c2:>7,}  (−{r['count'] - c2}){'   ← sıra değişti' if i != j2 else ''}")
    degisen = sum(1 for i, r in enumerate(a, 1) if sb[r["yol_norm"]][0] != i)
    olcum.ekle(ADIM, f"Z3 tekrar ayiklama sonrasi yeri degisen yol_norm ({etiket} siralamasi)", KOSUL, 1, degisen, "yol")
spark.stop()
