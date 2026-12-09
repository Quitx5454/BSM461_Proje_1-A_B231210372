# -*- coding: utf-8 -*-
"""Adım 2 · Z10 — toplu verideki (s3://ham/log/) kirli kayıt ve tekrar sayımı, olay başına bayt.

Her satır ham bayt olarak okunur ve json.loads ile çözülür. Alan alan sayılanlar:
  eksik  : anahtar JSON nesnesinde hiç yok
  null   : anahtar var, değer null
  bos    : anahtar var, değer "" (boş metin)
  tip    : değer beklenen tipte değil
Tekrar: (1) bayt bayt aynı satır, (2) bütün alanlar aynı (anahtarlar sıralı JSON) — onaylı karar:
tekrar ayıklama tam kayıt üzerinden. Karşılaştırma için (olay_zamani, ip, yol, yontem) dörtlüsü de sayılır.

Çalıştırma: docker compose exec -T araclar python analiz/adim02_kirli_veri.py
"""
import collections
import hashlib
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import olcum  # noqa: E402

sys.path.insert(0, "/kit/araclar")
from ortak import s3  # noqa: E402

ALANLAR = {"olay_zamani": str, "ip": str, "yontem": str, "yol": str,
           "durum": int, "bayt": int, "sure_ms": (int, float), "ajan": str}
ADIM = "adim-02"
KOSUL = "s3://ham/log/ (--toplu 3000000 --gun 14; 14 dosya)"


def ozet(h):
    return hashlib.blake2b(h, digest_size=12).digest()


def main():
    istemci = s3()
    anahtarlar = sorted(o["Key"] for sayfa in istemci.get_paginator("list_objects_v2").paginate(Bucket="ham", Prefix="log/")
                        for o in sayfa.get("Contents", []))
    sayac = {k: collections.Counter() for k in ALANLAR}
    fazla_alan = collections.Counter()
    cozulemeyen = satir = kirli = toplam_bayt_nesne = 0
    uzunluk = []
    gorulen_bayt, gorulen_kayit, gorulen_dortlu = {}, set(), {}
    tekrar_bayt = tekrar_kayit = 0
    tekrar_grup_bayt = collections.Counter()
    ardisik_tekrar = 0
    dortlu_fazla = dortlu_farkli = 0
    kirli_ve_tekrar = 0
    once = None

    for k in anahtarlar:
        govde = istemci.get_object(Bucket="ham", Key=k)["Body"].read()
        toplam_bayt_nesne += len(govde)
        for ham in govde.split(b"\n"):
            if not ham:
                continue
            satir += 1
            uzunluk.append(len(ham))
            try:
                o = json.loads(ham)
            except json.JSONDecodeError:
                cozulemeyen += 1
                continue
            for f in o:
                if f not in ALANLAR:
                    fazla_alan[f] += 1
            bu_kirli = False
            for f, t in ALANLAR.items():
                if f not in o:
                    sayac[f]["eksik"] += 1; bu_kirli = True
                elif o[f] is None:
                    sayac[f]["null"] += 1; bu_kirli = True
                elif o[f] == "":
                    sayac[f]["bos"] += 1; bu_kirli = True
                elif not isinstance(o[f], t) or isinstance(o[f], bool):
                    sayac[f]["tip"] += 1; bu_kirli = True
            kirli += bu_kirli

            hb = ozet(ham)
            if hb in gorulen_bayt:
                tekrar_bayt += 1
                tekrar_grup_bayt[hb] += 1
                kirli_ve_tekrar += bu_kirli
                if ham == once:
                    ardisik_tekrar += 1
            else:
                gorulen_bayt[hb] = 1
            hk = ozet(json.dumps(o, sort_keys=True, ensure_ascii=False).encode())
            if hk in gorulen_kayit:
                tekrar_kayit += 1
            else:
                gorulen_kayit.add(hk)
            dk = ozet(json.dumps([o.get("olay_zamani"), o.get("ip"), o.get("yol"), o.get("yontem")]).encode())
            if dk in gorulen_dortlu:
                dortlu_fazla += 1
                if gorulen_dortlu[dk] != hk:
                    dortlu_farkli += 1
            else:
                gorulen_dortlu[dk] = hk
            once = ham

    print(f"Dosya: {len(anahtarlar)} · nesne baytı toplam {toplam_bayt_nesne:,} · satır {satir:,} · çözülemeyen {cozulemeyen}")
    print(f"Fazladan (beklenmeyen) alan: {dict(fazla_alan) or 'yok'}")
    print("\nOlay başına bayt")
    ort_satir = statistics.mean(uzunluk)
    print(f"  satır (\\n hariç): ortalama {ort_satir:.2f} · medyan {statistics.median(uzunluk)} · "
          f"en küçük {min(uzunluk)} · en büyük {max(uzunluk)}")
    print(f"  nesne baytı ÷ satır (\\n dahil): {toplam_bayt_nesne / satir:.2f}")
    print(f"  Adım 1 (Kafka mesaj değeri, n=3.008): 179,04 → fark {ort_satir - 179.04:+.2f} B "
          f"(%{100 * (ort_satir - 179.04) / 179.04:+.2f})")

    print("\nAlan alan kirli kayıt (oran: bütün satırlara göre)")
    print(f"  {'alan':12s} {'eksik':>7s} {'null':>7s} {'boş':>5s} {'tip':>5s} {'toplam':>7s} {'oran %':>8s}")
    for f in ALANLAR:
        c = sayac[f]
        t = sum(c.values())
        print(f"  {f:12s} {c['eksik']:7d} {c['null']:7d} {c['bos']:5d} {c['tip']:5d} {t:7d} {100 * t / satir:8.4f}")
        for tur in ("eksik", "null", "bos", "tip"):
            if c[tur]:
                olcum.ekle(ADIM, f"Z10 {f} alani: {tur}", KOSUL, 1, c[tur], "satir")
    print(f"  en az bir alanı kirli satır: {kirli:,} (%{100 * kirli / satir:.4f})")

    print("\nTekrar")
    print(f"  bayt bayt aynı satır (fazladan kopya): {tekrar_bayt:,} (%{100 * tekrar_bayt / satir:.4f}) · "
          f"tekrar eden olay (grup): {len(tekrar_grup_bayt):,} · en çok kopya: {max(tekrar_grup_bayt.values(), default=0) + 1}")
    print(f"  bütün alanları aynı (tam kayıt, anahtar sırasından bağımsız) fazladan kopya: {tekrar_kayit:,}")
    print(f"  kopyası hemen bir önceki satır olan: {ardisik_tekrar:,} · kirli olup tekrar eden: {kirli_ve_tekrar}")
    print(f"  benzersiz olay (tam kayıt): {satir - tekrar_kayit:,}")
    print(f"  (olay_zamani, ip, yol, yontem) dörtlüsü aynı fazladan satır: {dortlu_fazla:,} · "
          f"bunlardan başka alanı farklı (gerçekte ayrı olay): {dortlu_farkli:,}")

    olcum.ekle(ADIM, "Z10 toplu satir sayisi", KOSUL, 1, satir, "satir")
    olcum.ekle(ADIM, "Z10 JSON olarak cozulemeyen satir", KOSUL, 1, cozulemeyen, "satir")
    olcum.ekle(ADIM, "Z10 en az bir alani kirli satir (eksik/null/bos/tip)", KOSUL, 1, kirli, "satir")
    olcum.ekle(ADIM, "Z10 kirli satir orani", KOSUL, 1, round(100 * kirli / satir, 4), "%")
    olcum.ekle(ADIM, "Z10 bayt bayt ayni fazladan kopya", KOSUL, 1, tekrar_bayt, "satir")
    olcum.ekle(ADIM, "Z10 tam kayit (butun alanlar) ayni fazladan kopya", KOSUL, 1, tekrar_kayit, "satir")
    olcum.ekle(ADIM, "Z10 tekrar orani (tam kayit)", KOSUL, 1, round(100 * tekrar_kayit / satir, 4), "%")
    olcum.ekle(ADIM, "Z10 tekrar eden olay (grup)", KOSUL, 1, len(tekrar_grup_bayt), "olay")
    olcum.ekle(ADIM, "Z10 kopyasi bir onceki satir olan tekrar", KOSUL, 1, ardisik_tekrar, "satir")
    olcum.ekle(ADIM, "Z10 benzersiz olay (tam kayit)", KOSUL, 1, satir - tekrar_kayit, "olay")
    olcum.ekle(ADIM, "Dortlu (olay_zamani+ip+yol+yontem) ayni ama baska alani farkli satir", KOSUL, 1, dortlu_farkli, "satir")
    olcum.ekle(ADIM, "Olay basina ortalama JSON bayt (toplu satir, \\n haric)", KOSUL + f"; n={satir}", 1, round(ort_satir, 2), "bayt")
    olcum.ekle(ADIM, "Olay basina bayt (nesne bayti / satir, \\n dahil)", KOSUL, 1, round(toplam_bayt_nesne / satir, 2), "bayt")
    olcum.ekle(ADIM, "Olay JSON bayt medyan (toplu)", KOSUL, 1, statistics.median(uzunluk), "bayt")
    olcum.ekle(ADIM, "Olay JSON bayt en kucuk (toplu)", KOSUL, 1, min(uzunluk), "bayt")
    olcum.ekle(ADIM, "Olay JSON bayt en buyuk (toplu)", KOSUL, 1, max(uzunluk), "bayt")


if __name__ == "__main__":
    main()
