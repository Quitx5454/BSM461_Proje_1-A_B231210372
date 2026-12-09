# -*- coding: utf-8 -*-
"""Adım 2 · Z3 (bölümleme) — aday bölüm anahtarlarının dengesi, ip için tuzlama, tekrarların sonuca etkisi.

Veri: s3a://islenmis/deney/z2/snappy/ — ham JSON'un temizlenmemiş Parquet kopyası (3.000.000 satır; kirli ve
tekrarlar dahil; Z2 adımında yazıldı). Bölüm numarası Spark'ın hash bölümlemesiyle aynı ifadeyle hesaplanır:
pmod(murmur3_hash(anahtar), 8)  (Spark HashPartitioning). Kafka'nın kendi bölümleyicisi farklı bir hash kullanır;
ama tek bir anahtarın payı p ise o anahtarın düştüğü bölüm en az p×8 kat ortalama yük taşır (alt sınır).

Çalıştırma: docker compose exec -T spark spark-submit is/adim02_z3_bolumleme.py
"""
import statistics
import sys

sys.path.insert(0, "/kit/analiz")
import olcum  # noqa: E402

from pyspark.sql import SparkSession, functions as F  # noqa: E402

ADIM = "adim-02"
KAYNAK = "s3a://islenmis/deney/z2/snappy/"
B = 8
KOSUL = "s3a://islenmis/deney/z2/snappy/ (ham, temizlenmemis, 3000000 satir); 8 bolum; pmod(hash,8)"

spark = (SparkSession.builder.appName("adim02-z3-bolumleme")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

df = (spark.read.parquet(KAYNAK)
      .withColumn("yol_norm", F.regexp_replace("yol", r"/[0-9]+(?=/|$)", "/{id}"))
      .withColumn("saat_tr", F.hour(F.from_utc_timestamp("olay_zamani", "Europe/Istanbul"))))
N = df.count()
print(f"satır: {N:,}")


def dagilim(ifade):
    sayi = dict(df.groupBy(F.pmod(ifade, F.lit(B)).alias("b")).count().collect())
    liste = [sayi.get(i, 0) for i in range(B)]
    ort = N / B
    return liste, max(liste) / ort, min(liste) / ort


# ── 1. Aday anahtarlar ─────────────────────────────────────────────────────
ADAYLAR = {"ip": ["ip"], "yol": ["yol"], "yol_norm": ["yol_norm"], "tarih": ["tarih"], "ip+yol_norm": ["ip", "yol_norm"]}
print("\n== Aday bölüm anahtarları")
for ad, s in ADAYLAR.items():
    g = df.groupBy(*s).count()
    farkli = g.count()
    ust = g.orderBy(F.desc("count")).limit(5).collect()
    bos = df.filter(" OR ".join(f"{c} IS NULL" for c in s)).count()
    liste, en_dolu, en_bos = dagilim(F.hash(*[F.col(c) for c in s]))
    pay = ust[0]["count"] / N
    print(f"\n[{ad}] farklı anahtar: {farkli:,} · null içeren satır: {bos:,}")
    for r in ust:
        anahtar = "+".join(str(r[c]) for c in s)
        print(f"     {anahtar:40s} {r['count']:>9,}  %{100 * r['count'] / N:6.2f}")
    print(f"   en büyük anahtar payı: %{100 * pay:.2f} · alt sınır (pay×8): {pay * B:.3f}")
    print(f"   8 bölüm: {liste}")
    print(f"   en dolu ÷ ortalama = {en_dolu:.3f} · en boş ÷ ortalama = {en_bos:.3f}")
    olcum.ekle(ADIM, f"Z3 [{ad}] farkli anahtar", KOSUL, 1, farkli, "anahtar")
    olcum.ekle(ADIM, f"Z3 [{ad}] en buyuk anahtar payi", KOSUL + f"; en buyuk: {'+'.join(str(ust[0][c]) for c in s)}", 1, round(100 * pay, 3), "%")
    olcum.ekle(ADIM, f"Z3 [{ad}] en dolu bolum / ortalama", KOSUL, 1, round(en_dolu, 3), "oran")
    olcum.ekle(ADIM, f"Z3 [{ad}] en bos bolum / ortalama", KOSUL, 1, round(en_bos, 3), "oran")

# ── 2. Sıcak nokta çözümü: ip için tuzlama ─────────────────────────────────
# Tuz kayıttan deterministik üretilir (rand değil): aynı kayıt hep aynı tuza gider → tekrarlar aynı bölüme düşer,
# iş yeniden çalışınca dağılım değişmez.
TUZ = F.pmod(F.hash("olay_zamani", "yontem", "yol", "durum", "bayt", "sure_ms", "ajan"), F.lit(B))
ip_say = df.groupBy("ip").count()
sicak = [r["ip"] for r in ip_say.filter(F.col("count") > N / (2 * B)).orderBy(F.desc("count")).collect()]
print(f"\n== Tuzlama (ip)  · sıcak IP eşiği: pay > 1/(2×8) = %{100 / (2 * B):.2f} → {len(sicak)} IP: {sicak}")
cozumler = {
    "once: ip": F.hash("ip"),
    "sonra (a): butun IP'ler tuzlu (ip, tuz 0-7)": F.hash(F.col("ip"), TUZ),
    "sonra (b): yalniz sicak IP'ler tuzlu": F.hash(F.col("ip"), F.when(F.col("ip").isin(sicak), TUZ).otherwise(F.lit(0))),
}
for ad, ifade in cozumler.items():
    liste, en_dolu, en_bos = dagilim(ifade)
    print(f"   {ad:44s} bölümler {liste} · en dolu÷ort {en_dolu:.3f} · en boş÷ort {en_bos:.3f}")
    olcum.ekle(ADIM, f"Z3 tuzlama {ad}: en dolu bolum / ortalama", KOSUL + f"; sicak IP esigi pay>1/16 ({len(sicak)} IP)", 1, round(en_dolu, 3), "oran")
    olcum.ekle(ADIM, f"Z3 tuzlama {ad}: en bos bolum / ortalama", KOSUL, 1, round(en_bos, 3), "oran")

# İki aşamalı toplama doğru mu? (ip, tuz) ile ön-say → ip ile topla == doğrudan ip sayımı
iki_asama = (df.withColumn("tuz", TUZ).groupBy("ip", "tuz").count()
               .groupBy("ip").agg(F.sum("count").alias("count")))
fark = ip_say.join(iki_asama.withColumnRenamed("count", "c2"), "ip", "full_outer") \
             .filter(~F.col("count").eqNullSafe(F.col("c2"))).count()
print(f"   iki aşamalı (tuzlu) IP sayımı doğrudan sayımla aynı mı? {'EVET' if fark == 0 else f'HAYIR ({fark} IP farklı)'}"
      f" (null IP grubu join'de eşleşmez: {ip_say.filter('ip IS NULL').count()} grup)")

# ── 3. Tekrarların sonuca etkisi (tam kayıt üzerinden ayıklama: onaylı karar 1) ─
dd = df.dropDuplicates()
ND = dd.count()
print(f"\n== Tekrar ayıklama (bütün alanlar): önce {N:,} · sonra {ND:,} · atılan {N - ND:,} (%{100 * (N - ND) / N:.4f})")
olcum.ekle(ADIM, "Z3 tekrar ayiklama sonrasi satir (dropDuplicates butun alanlar)", KOSUL, 1, ND, "satir")
olcum.ekle(ADIM, "Z3 tekrar ayiklamada atilan satir", KOSUL, 1, N - ND, "satir")


def karsilastir(ad, gruplar, filtre=None):
    a = df if filtre is None else df.filter(filtre)
    b = dd if filtre is None else dd.filter(filtre)
    ra = {tuple(r[:-1]): r[-1] for r in a.groupBy(*gruplar).count().collect()}
    rb = {tuple(r[:-1]): r[-1] for r in b.groupBy(*gruplar).count().collect()}
    farklar = [(k, ra[k], rb.get(k, 0), ra[k] - rb.get(k, 0)) for k in ra]
    en_mutlak = max(farklar, key=lambda x: x[3])
    en_goreli = max(farklar, key=lambda x: x[3] / x[1])
    sira_a = [k for k, _ in sorted(ra.items(), key=lambda x: (-x[1], str(x[0])))][:10]
    sira_b = [k for k, _ in sorted(rb.items(), key=lambda x: (-x[1], str(x[0])))][:10]
    print(f"\n[{ad}] grup: {len(ra)} · toplam önce {sum(ra.values()):,} → sonra {sum(rb.values()):,}")
    print(f"   en büyük mutlak fark: {en_mutlak[0]} {en_mutlak[1]:,} → {en_mutlak[2]:,} (−{en_mutlak[3]:,}; %{100 * en_mutlak[3] / en_mutlak[1]:.3f})")
    print(f"   en büyük göreli fark: {en_goreli[0]} {en_goreli[1]:,} → {en_goreli[2]:,} (−{en_goreli[3]:,}; %{100 * en_goreli[3] / en_goreli[1]:.3f})")
    print(f"   ilk 10 sıralaması değişti mi? {'HAYIR' if sira_a == sira_b else 'EVET'}")
    olcum.ekle(ADIM, f"Z3 tekrar etkisi [{ad}] en buyuk mutlak fark", KOSUL + f"; grup {en_mutlak[0]}", 1, en_mutlak[3], "olay")
    olcum.ekle(ADIM, f"Z3 tekrar etkisi [{ad}] en buyuk goreli fark", KOSUL + f"; grup {en_goreli[0]}", 1, round(100 * en_goreli[3] / en_goreli[1], 4), "%")
    olcum.ekle(ADIM, f"Z3 tekrar etkisi [{ad}] ilk 10 sirasi degisti mi", KOSUL, 1, int(sira_a != sira_b), "1=evet")
    return ra, rb


saat_a, saat_b = karsilastir("gunun saati (TR) istek sayisi", ["saat_tr"])
print("   saat_tr:  " + " ".join(f"{h[0]:02d}:{saat_a[h] - saat_b[h]}" for h in sorted(saat_a)))
karsilastir("saatlik istek sayisi (tarih+saat, 336 kova)", ["tarih", "saat_tr"])
karsilastir("yol_norm basina 5xx", ["yol_norm"], F.col("durum") >= 500)
karsilastir("yol_norm basina 4xx+5xx", ["yol_norm"], F.col("durum") >= 400)
o5a = df.filter(F.col("durum") >= 500).count() / df.filter(F.col("durum").isNotNull()).count()
o5b = dd.filter(F.col("durum") >= 500).count() / dd.filter(F.col("durum").isNotNull()).count()
print(f"\n   genel 5xx oranı: önce %{100 * o5a:.4f} → sonra %{100 * o5b:.4f} (fark {100 * (o5a - o5b):+.4f} yüzde puan)")
olcum.ekle(ADIM, "Z3 genel 5xx orani tekrar ayiklamadan once", KOSUL, 1, round(100 * o5a, 4), "%")
olcum.ekle(ADIM, "Z3 genel 5xx orani tekrar ayiklamadan sonra", KOSUL, 1, round(100 * o5b, 4), "%")

# ── 4. Yol normalleştirme ve ham yol düzeyinde aykırı yol ───────────────────
print("\n== yol_norm grupları (ham farklı yol sayısı, istek, 5xx)")
yn = (df.groupBy("yol_norm").agg(F.countDistinct("yol").alias("ham_yol"), F.count(F.lit(1)).alias("istek"),
                                 F.sum(F.when(F.col("durum") >= 500, 1).otherwise(0)).alias("hata5xx"))
        .orderBy(F.desc("istek")).collect())
for r in yn:
    print(f"   {str(r['yol_norm']):20s} ham yol {r['ham_yol']:5d} · istek {r['istek']:>9,} · 5xx {r['hata5xx']:>7,} "
          f"(%{100 * r['hata5xx'] / r['istek']:.2f})")
print(f"   farklı ham yol: {df.select('yol').distinct().count():,} → farklı yol_norm: {len(yn)}")
print("\n== Ham yol düzeyinde en çok 5xx üreten 10 yol (aykırı tek yol var mı?)")
for r in (df.filter(F.col("durum") >= 500).groupBy("yol").count().orderBy(F.desc("count")).limit(10).collect()):
    print(f"   {str(r['yol']):24s} {r['count']:>7,}")
for grup in ("/urun/{id}", "/api/stok/{id}"):
    h = (df.filter((F.col("yol_norm") == grup)).groupBy("yol")
           .agg(F.count(F.lit(1)).alias("istek"), F.sum(F.when(F.col("durum") >= 500, 1).otherwise(0)).alias("h")))
    s = h.agg(F.count(F.lit(1)), F.avg("h"), F.max("h"), F.avg("istek"), F.max("istek")).collect()[0]
    print(f"   {grup}: {s[0]} ham yol · yol başına 5xx ort {s[1]:.1f}, en çok {s[2]} · yol başına istek ort {s[3]:.1f}, en çok {s[4]}")

# ── 5. İskeletin "en büyük anahtarın payı %6,0" satırının denetimi ─────────
t = spark.read.format("delta").load("s3a://tablolar/log")
nt = t.count()
son3 = t.filter(F.col("tarih") >= F.lit("2026-12-06").cast("date"))
ns = son3.count()
ust = son3.groupBy("ip").count().orderBy(F.desc("count")).first()
print(f"\n== İskelet denetimi (s3a://tablolar/log): bütün tablo {nt:,} satır · son 3 gün {ns:,} satır")
print(f"   son 3 günün en sık IP'si {ust['ip']} {ust['count']:,} → iskeletin hesabı {ust['count']:,}/{nt:,} = %{100 * ust['count'] / nt:.2f}; "
      f"doğru pay (aynı filtre) {ust['count']:,}/{ns:,} = %{100 * ust['count'] / ns:.2f}")
olcum.ekle(ADIM, "Iskelet adim 6 pay hesabi (son 3 gun en sik IP / butun tablo)", "s3a://tablolar/log (iskelet Delta)", 1, round(100 * ust['count'] / nt, 2), "%")
olcum.ekle(ADIM, "Ayni filtreyle dogru pay (son 3 gun en sik IP / son 3 gun)", "s3a://tablolar/log (iskelet Delta)", 1, round(100 * ust['count'] / ns, 2), "%")
spark.stop()
