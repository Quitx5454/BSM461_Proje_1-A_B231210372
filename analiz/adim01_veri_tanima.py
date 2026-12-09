"""Adım 1 — Veriyi tanıma (yönerge Adım 3–4).

Kafka'daki 'web-loglari' konusunun TAMAMINI baştan okur; her mesajın bölüm, ofset, anahtar,
CreateTime ve ham değer baytlarını saklar. Sonra veriye sorgu atarak şunları çıkarır:
  - veri sözlüğü (alan, tip, örnek, eksik/boş sayısı, aralık)
  - olay başına ortalama JSON bayt
  - dört kusur: çarpık anahtar, geç olay, tekrar, kirli kayıt (gerçek örneklerle)
  - üreticinin Kafka mesaj anahtarı

Desenler üreticinin kodundan değil, buradaki sorgulardan gelir (CLAUDE.md kural 2).

Çalıştırma (depo kökünde):
  docker compose exec -T araclar python analiz/adim01_veri_tanima.py
Ham döküm: veri/adim01_web-loglari.jsonl (büyük veri, .gitignore'da)
"""
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from confluent_kafka import Consumer, TopicPartition, OFFSET_BEGINNING

KAFKA = os.environ.get("KAFKA", "kafka:29092")
KONU = sys.argv[1] if len(sys.argv) > 1 else "web-loglari"
BEKLENEN_ALANLAR = ["olay_zamani", "ip", "yontem", "yol", "durum", "bayt", "sure_ms", "ajan"]
DOKUM = "/kit/veri/adim01_web-loglari.jsonl"


def oku():
    c = Consumer({"bootstrap.servers": KAFKA, "group.id": "adim01-veri-tanima",
                  "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    md = c.list_topics(KONU, timeout=10)
    bolumler = sorted(md.topics[KONU].partitions)
    son = {}
    for b in bolumler:
        dusuk, yuksek = c.get_watermark_offsets(TopicPartition(KONU, b), timeout=10)
        son[b] = yuksek
    c.assign([TopicPartition(KONU, b, OFFSET_BEGINNING) for b in bolumler])
    kayitlar, kalan = [], {b for b in bolumler if son[b] > 0}
    while kalan:
        m = c.poll(5.0)
        if m is None:
            break
        if m.error():
            continue
        ts_tip, ts = m.timestamp()
        kayitlar.append({"bolum": m.partition(), "ofset": m.offset(),
                         "anahtar": m.key().decode() if m.key() is not None else None,
                         "create_time_ms": ts, "ts_tip": ts_tip,
                         "deger": m.value().decode("utf-8", errors="replace"),
                         "deger_bayt": len(m.value())})
        if m.offset() + 1 >= son[m.partition()]:
            kalan.discard(m.partition())
    c.close()
    return kayitlar, son


def zaman(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


def main():
    kayitlar, son = oku()
    os.makedirs(os.path.dirname(DOKUM), exist_ok=True)
    with open(DOKUM, "w") as f:
        for k in kayitlar:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")

    print(f"# Konu: {KONU} · bölüm sonu ofsetleri: {son}")
    print(f"Okunan mesaj: {len(kayitlar)}")
    print(f"Bölüm başına mesaj: {dict(sorted(Counter(k['bolum'] for k in kayitlar).items()))}")
    print(f"Zaman damgası tipleri (1=CreateTime): {dict(Counter(k['ts_tip'] for k in kayitlar))}")

    # --- JSON çözümleme ---
    cozulemeyen, olaylar = [], []
    for k in kayitlar:
        try:
            k["olay"] = json.loads(k["deger"])
            olaylar.append(k)
        except Exception:
            cozulemeyen.append(k)
    print(f"JSON olarak çözülemeyen mesaj: {len(cozulemeyen)}")
    for k in cozulemeyen[:3]:
        print("  örnek:", k["deger"][:200])

    # --- Olay başına bayt ---
    b = [k["deger_bayt"] for k in kayitlar]
    print("\n## Olay başına JSON bayt (Kafka mesaj değeri, UTF-8)")
    print(f"mesaj sayısı={len(b)} ortalama={statistics.mean(b):.2f} medyan={statistics.median(b)} "
          f"min={min(b)} max={max(b)} toplam={sum(b)}")
    ab = [len(k["anahtar"].encode()) for k in kayitlar if k["anahtar"] is not None]
    print(f"anahtar bayt ortalama={statistics.mean(ab):.2f} (n={len(ab)})")

    # --- Veri sözlüğü ---
    print("\n## Veri sözlüğü (alan bazında, bütün mesajlar)")
    tum_alanlar = Counter()
    for k in olaylar:
        tum_alanlar.update(k["olay"].keys())
    print(f"Görülen alanlar ve kaç mesajda bulundukları: {dict(tum_alanlar)}")
    for alan in BEKLENEN_ALANLAR:
        tipler, eksik, bos, degerler = Counter(), 0, 0, []
        for k in olaylar:
            o = k["olay"]
            if alan not in o:
                eksik += 1
                continue
            v = o[alan]
            tipler[type(v).__name__] += 1
            if v is None or v == "":
                bos += 1
                continue
            degerler.append(v)
        satir = f"- {alan}: tipler={dict(tipler)} eksik={eksik} bos(None/'')={bos} farkli={len(set(map(str, degerler)))}"
        sayisal = [v for v in degerler if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if sayisal and len(sayisal) == len(degerler):
            satir += (f" min={min(sayisal)} medyan={statistics.median(sayisal)} ortalama={statistics.mean(sayisal):.2f}"
                      f" max={max(sayisal)}")
        print(satir)
        en_cok = Counter(map(str, degerler)).most_common(8)
        print(f"    en sık: {en_cok}")

    # --- Kusur 1: Çarpık anahtar ---
    print("\n## Kusur 1 — Çarpık anahtar")
    ipler = Counter(k["olay"].get("ip") for k in olaylar)
    n = sum(ipler.values())
    print(f"farklı ip={len(ipler)} toplam={n}")
    for ip, s in ipler.most_common(10):
        print(f"  {ip}: {s} ({100*s/n:.2f}%)")
    ilk5 = sum(s for _, s in ipler.most_common(5))
    print(f"en sık 5 ip toplamın %{100*ilk5/n:.2f}'i")
    yollar = Counter(k["olay"].get("yol") for k in olaylar)
    print(f"farklı yol={len(yollar)}; en sık 5 yol: {[(y, s, round(100*s/n, 2)) for y, s in yollar.most_common(5)]}")
    bc = Counter(k["bolum"] for k in kayitlar)
    ort = sum(bc.values()) / len(bc)
    print(f"Kafka bölümleri (anahtar=ip): {dict(sorted(bc.items()))} · en dolu/ortalama={max(bc.values())/ort:.3f}")
    ip_bolum = defaultdict(set)
    for k in kayitlar:
        ip_bolum[k["anahtar"]].add(k["bolum"])
    print(f"Her anahtar tek bölüme mi gidiyor: {all(len(s) == 1 for s in ip_bolum.values())}")
    for ip, _ in ipler.most_common(5):
        print(f"  {ip} → bölüm {sorted(ip_bolum.get(ip, []))}")

    # --- Mesaj anahtarı ---
    print("\n## Üreticinin Kafka mesaj anahtarı")
    esit = sum(1 for k in olaylar if k["anahtar"] == k["olay"].get("ip"))
    print(f"anahtar == olay.ip olan mesaj: {esit}/{len(olaylar)}")
    farkli = [k for k in olaylar if k["anahtar"] != k["olay"].get("ip")]
    for k in farkli[:5]:
        print(f"  fark: anahtar={k['anahtar']!r} olay.ip={k['olay'].get('ip')!r} deger={k['deger'][:160]}")
    print(f"anahtarı None olan mesaj: {sum(1 for k in kayitlar if k['anahtar'] is None)}")

    # --- Kusur 2: Geç olay ---
    print("\n## Kusur 2 — Geç olay (gecikme = Kafka CreateTime − olay_zamani)")
    gecikmeler = []
    for k in olaylar:
        oz = k["olay"].get("olay_zamani")
        if not isinstance(oz, str) or not oz:
            continue
        try:
            g = k["create_time_ms"] / 1000 - zaman(oz).timestamp()
        except Exception:
            continue
        gecikmeler.append((g, k))
    gs = sorted(g for g, _ in gecikmeler)
    print(f"gecikmesi hesaplanabilen olay={len(gs)} min={gs[0]:.3f}s medyan={statistics.median(gs):.3f}s max={gs[-1]:.3f}s")
    for esik in (1, 5, 30, 60, 300, 600):
        s = sum(1 for g in gs if g > esik)
        print(f"  gecikme > {esik:>3}s: {s} olay (%{100*s/len(gs):.2f})")
    gec = sorted([(g, k) for g, k in gecikmeler if g > 5], key=lambda t: -t[0])
    print("  en geç 5 örnek:")
    for g, k in gec[:5]:
        ct = datetime.fromtimestamp(k["create_time_ms"] / 1000, timezone.utc).isoformat(timespec="milliseconds")
        print(f"    gecikme={g:.1f}s ({g/60:.2f} dk) bolum={k['bolum']} ofset={k['ofset']} CreateTime={ct} deger={k['deger']}")
    if gec:
        print(f"  geç olayların gecikme aralığı: {min(g for g, _ in gec)/60:.2f}–{max(g for g, _ in gec)/60:.2f} dk")
    # Sıra dışılık: olay_zamani bir önceki mesajdan geride kalan mesajlar (bölüm içinde)
    geri = 0
    onceki = {}
    for k in sorted(olaylar, key=lambda x: (x["bolum"], x["ofset"])):
        oz = k["olay"].get("olay_zamani")
        if not isinstance(oz, str) or not oz:
            continue
        try:
            t = zaman(oz)
        except Exception:
            continue
        if k["bolum"] in onceki and t < onceki[k["bolum"]]:
            geri += 1
        onceki[k["bolum"]] = max(t, onceki.get(k["bolum"], t))
    print(f"  bölüm içinde olay_zamani sırası bozulan mesaj: {geri}")

    # --- Kusur 3: Tekrar ---
    print("\n## Kusur 3 — Tekrar eden olay")
    ayni_bayt = defaultdict(list)
    for k in kayitlar:
        ayni_bayt[k["deger"]].append(k)
    tam_tekrar = {d: ks for d, ks in ayni_bayt.items() if len(ks) > 1}
    print(f"değer baytları birebir aynı grup sayısı={len(tam_tekrar)}; fazladan mesaj={sum(len(v)-1 for v in tam_tekrar.values())}")
    print(f"benzersiz değer sayısı={len(ayni_bayt)} (toplam mesaj {len(kayitlar)})")
    # Alt küme anahtarıyla aday tekrar: olay_zamani+ip+yol+yontem aynı ama değer farklı olabilir mi?
    aday = defaultdict(list)
    for k in olaylar:
        o = k["olay"]
        aday[(o.get("olay_zamani"), o.get("ip"), o.get("yol"), o.get("yontem"))].append(k)
    aday = {a: ks for a, ks in aday.items() if len(ks) > 1}
    farkli_alanli = []
    for a, ks in aday.items():
        ilk = ks[0]["olay"]
        for k in ks[1:]:
            fark = sorted(f for f in set(ilk) | set(k["olay"]) if ilk.get(f, "<yok>") != k["olay"].get(f, "<yok>"))
            if fark:
                farkli_alanli.append((a, fark))
    print(f"(olay_zamani, ip, yol, yontem) aynı olan grup={len(aday)}; bunlardan alanları farklı olan çift={len(farkli_alanli)}")
    for a, fark in farkli_alanli[:5]:
        print(f"  farklı alanlar {fark} · anahtar={a}")
    meta_ayni_bolum = sum(1 for ks in tam_tekrar.values() if len({k['bolum'] for k in ks}) == 1)
    print(f"tekrar grupları içinde aynı bölüme düşen: {meta_ayni_bolum}/{len(tam_tekrar)}")
    ct_fark = [abs(ks[1]["create_time_ms"] - ks[0]["create_time_ms"]) for ks in tam_tekrar.values()]
    of_fark = [abs(ks[1]["ofset"] - ks[0]["ofset"]) for ks in tam_tekrar.values() if ks[0]["bolum"] == ks[1]["bolum"]]
    if ct_fark:
        print(f"tekrar çiftleri arasında CreateTime farkı (ms): min={min(ct_fark)} medyan={statistics.median(ct_fark)} max={max(ct_fark)}")
        print(f"tekrar çiftleri arasında ofset farkı: min={min(of_fark)} medyan={statistics.median(of_fark)} max={max(of_fark)}")
    print("  örnekler (bölüm, ofset, CreateTime, anahtar):")
    for d, ks in list(tam_tekrar.items())[:5]:
        print(f"    değer={d}")
        for k in ks:
            print(f"      bolum={k['bolum']} ofset={k['ofset']} CreateTime={k['create_time_ms']} anahtar={k['anahtar']}")

    # --- Kusur 4: Kirli kayıt ---
    print("\n## Kusur 4 — Kirli kayıt")
    kirli = []
    for k in olaylar:
        o = k["olay"]
        eksikler = [a for a in BEKLENEN_ALANLAR if a not in o]
        boslar = [a for a in BEKLENEN_ALANLAR if a in o and (o[a] is None or o[a] == "")]
        fazla = [a for a in o if a not in BEKLENEN_ALANLAR]
        tip = []
        for a, t in (("durum", int), ("bayt", int), ("sure_ms", (int, float))):
            if a in o and o[a] not in (None, "") and (not isinstance(o[a], t) or isinstance(o[a], bool)):
                tip.append(a)
        for a in ("olay_zamani", "ip", "yontem", "yol", "ajan"):
            if a in o and o[a] not in (None, "") and not isinstance(o[a], str):
                tip.append(a)
        aralik = []
        if isinstance(o.get("durum"), int) and not (100 <= o["durum"] <= 599):
            aralik.append("durum")
        if isinstance(o.get("bayt"), (int, float)) and o["bayt"] < 0:
            aralik.append("bayt")
        if isinstance(o.get("sure_ms"), (int, float)) and o["sure_ms"] < 0:
            aralik.append("sure_ms")
        if eksikler or boslar or fazla or tip or aralik:
            kirli.append((k, eksikler, boslar, fazla, tip, aralik))
    print(f"kirli mesaj={len(kirli)} / {len(olaylar)} (%{100*len(kirli)/len(olaylar):.3f})")
    print(f"  eksik alan dağılımı: {dict(Counter(a for _, e, *_ in kirli for a in e))}")
    print(f"  boş değer dağılımı: {dict(Counter(a for _, _, b, *_ in kirli for a in b))}")
    print(f"  fazla alan: {dict(Counter(a for _, _, _, f, *_ in kirli for a in f))}")
    print(f"  tip hatası: {dict(Counter(a for *_, t, _ in kirli for a in t))}")
    print(f"  aralık dışı: {dict(Counter(a for *_, r in kirli for a in r))}")
    for k, e, bo, fa, t, r in kirli[:10]:
        print(f"    bolum={k['bolum']} ofset={k['ofset']} anahtar={k['anahtar']!r} eksik={e} bos={bo} tip={t} aralik={r} deger={k['deger']}")

    # --- Kısa bilgi: durum sınıfları (yalnızca örnek; toplu veride bakılacak) ---
    print("\n## Bilgi — durum sınıfları (60 sn örnek)")
    sinif = Counter((str(k["olay"].get("durum"))[0] + "xx") if isinstance(k["olay"].get("durum"), int) else "geçersiz"
                    for k in olaylar)
    print(dict(sorted(sinif.items())))


if __name__ == "__main__":
    main()
