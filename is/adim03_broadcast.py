# -*- coding: utf-8 -*-
"""Adım 3 · Z5 performans kararı — broadcast join açık ↔ kapalı (CLAUDE.md karar 10).

Ölçülen: T2 sorgusu (ham JSON → kirli ayırma → tam kayıt ayıklama → yol_norm → LEFT JOIN ip_bilgisi →
groupBy(yol_norm, ulke, kurum_turu) → orderBy), collect() ile, uçtan uca.
  açık  : spark.sql.autoBroadcastJoinThreshold = 10485760 (Spark varsayılanı, 10 MB; ip_bilgisi.csv 43.223 B)
  kapalı: spark.sql.autoBroadcastJoinThreshold = -1
Düzen: önce iki kip birer kez ısınma (sayılmaz), sonra 3 tur; sıra turdan tura döner (Adım 2'deki sıra etkisi
dersi): açık-kapalı, kapalı-açık, açık-kapalı. Her çalıştırmada AQE'nin son planı alınır (Exchange sayısı) ve
Spark REST API'sinden o çalıştırmanın aşamaları okunur (shuffle yazılan bayt, görev sayısı, en uzun görev).

Çalıştırma: docker compose exec -T spark spark-submit is/adim03_broadcast.py
"""
import json
import statistics
import sys
import time
import urllib.request

sys.stdout.reconfigure(line_buffering=True)
sys.path.insert(0, "/kit/is")
sys.path.insert(0, "/kit/analiz")
import hat_ortak as H  # noqa: E402
import olcum  # noqa: E402

from pyspark.sql import SparkSession  # noqa: E402

ADIM = "adim-03"
ESIK = {"acik": "10485760", "kapali": "-1"}
spark = SparkSession.builder.appName("adim03-broadcast").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
spark.sparkContext.addPyFile("/kit/is/hat_ortak.py")
H.oturum_ayarla(spark)
maske = H.maske_udf(H.anahtar_oku())
sc = spark.sparkContext
REST = f"http://localhost:{sc.uiWebUrl.rsplit(':', 1)[1]}/api/v1/applications/{sc.applicationId}"


def asamalar():
    with urllib.request.urlopen(REST + "/stages?status=complete") as y:
        return {s["stageId"]: s for s in json.load(y)}


def gorev_en_uzun(sid):
    with urllib.request.urlopen(f"{REST}/stages/{sid}/0/taskSummary?quantiles=1.0") as y:
        return json.load(y)["executorRunTime"][0]


def calistir(mod):
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", ESIK[mod])
    t2 = H.t2_sorgu(H.temiz_zincir(spark, H.ham_oku(spark), maske))
    once = set(asamalar())
    t0 = time.perf_counter()
    sonuc = [tuple(r) for r in t2.collect()]
    dt = time.perf_counter() - t0
    plan = H.plan_metni(t2)                       # collect sonrası: AQE son planı (isFinalPlan=true)
    yeni = [s for sid, s in asamalar().items() if sid not in once]
    m = {"asama": len(yeni), "gorev": sum(s["numTasks"] for s in yeni),
         "shuffle_yaz": sum(s["shuffleWriteBytes"] for s in yeni),
         "en_uzun_gorev_ms": max(gorev_en_uzun(s["stageId"]) for s in yeni)}
    return dt, sonuc, plan, m


print(f"ip_bilgisi.csv boyutu (S3): ", end="")
p = spark._jvm.org.apache.hadoop.fs.Path(H.BOYUT)
print(f"{p.getFileSystem(spark._jsc.hadoopConfiguration()).getFileStatus(p).getLen():,} bayt")

isinma, sure, sonuc, plan, met = {}, {"acik": [], "kapali": []}, {}, {}, {"acik": [], "kapali": []}
for mod in ("acik", "kapali"):
    isinma[mod], sonuc[mod], plan[mod], _ = calistir(mod)
    print(f"ısınma {mod:6s}: {isinma[mod]:.3f} s")
for tur, sira in enumerate((("acik", "kapali"), ("kapali", "acik"), ("acik", "kapali")), 1):
    for mod in sira:
        dt, sonuc[mod], plan[mod], m = calistir(mod)
        sure[mod].append(dt)
        met[mod].append(m)
        print(f"tur {tur} {mod:6s}: {dt:.3f} s · aşama {m['asama']} · görev {m['gorev']} · "
              f"shuffle yazılan {m['shuffle_yaz']:,} B · en uzun görev {m['en_uzun_gorev_ms']:.0f} ms")

print("\nÖzet")
for mod in ("acik", "kapali"):
    ex, yay, reu = H.exchange_say(plan[mod])
    join = [j for j in ("BroadcastHashJoin", "SortMergeJoin", "ShuffledHashJoin") if j in plan[mod].split("\n\n", 1)[0].split("== Initial Plan ==")[0]]
    kosul = f"T2 sorgusu (ham JSON 3000000 satir -> ... -> join -> groupBy -> orderBy; collect); broadcast {mod} (esik {ESIK[mod]}); sira dondurmeli 3 tur"
    ort = olcum.sure_yaz(ADIM, "Z5 T2 sorgu suresi", kosul, [isinma[mod]], sure[mod])
    sw = statistics.mean(m["shuffle_yaz"] for m in met[mod])
    print(f"  {mod:6s}: ort {ort:.3f} s · en küçük {min(sure[mod]):.3f} · en büyük {max(sure[mod]):.3f} · "
          f"son planda shuffle Exchange {ex} · BroadcastExchange {yay} · ReusedExchange {reu} · join {join} · "
          f"shuffle yazılan ort {sw:,.0f} B · aşama {met[mod][-1]['asama']} · görev {met[mod][-1]['gorev']}")
    olcum.ekle(ADIM, "Z5 T2 son planda shuffle Exchange sayisi", kosul, 1, ex, "dugum")
    olcum.ekle(ADIM, "Z5 T2 son planda BroadcastExchange sayisi", kosul, 1, yay, "dugum")
    olcum.ekle(ADIM, "Z5 T2 shuffle yazilan bayt (3 tekrar ort.)", kosul, "ort", round(sw), "bayt")
    olcum.ekle(ADIM, "Z5 T2 en kucuk sure", kosul, "min", round(min(sure[mod]), 3), "s")
    olcum.ekle(ADIM, "Z5 T2 en buyuk sure", kosul, "max", round(max(sure[mod]), 3), "s")
    for i, m in enumerate(met[mod], 1):
        olcum.ekle(ADIM, "Z5 T2 en uzun gorev suresi", kosul, i, round(m["en_uzun_gorev_ms"]), "ms")
ayni = sorted(sonuc["acik"], key=str) == sorted(sonuc["kapali"], key=str)
print(f"  iki kipte sonuç birebir aynı mı? {'EVET' if ayni else 'HAYIR'} ({len(sonuc['acik'])} satır)")
olcum.ekle(ADIM, "Z5 broadcast acik/kapali sonuc ayni mi", "T2 sorgusu", 1, int(ayni), "1=evet")
with open("/kit/kanit/adim03-broadcast-son-planlar.txt", "w", encoding="utf-8") as f:
    for mod in ("acik", "kapali"):
        f.write(f"===== T2 sorgusu · broadcast {mod} · eşik {ESIK[mod]} · son tekrarın planı (collect sonrası, AQE son plan) =====\n")
        f.write(plan[mod] + "\n\n")
print("son planlar → kanit/adim03-broadcast-son-planlar.txt")
spark.stop()
