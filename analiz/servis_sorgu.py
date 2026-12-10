# -*- coding: utf-8 -*-
"""ES pencere özetini olay zamanı ve sorgu anındaki tazelik bilgisiyle sunar."""
import argparse
import json
import urllib.request
from datetime import datetime, timezone

def parse_utc(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("Zaman dilimi olmayan zaman kabul edilmez")
    return value.astimezone(timezone.utc)

def durum(doc, now, bayat_s=600):
    start = parse_utc(doc["window"]["start"])
    end = parse_utc(doc["window"]["end"])
    published = parse_utc(doc["yayin_zamani_utc"])
    now = now.astimezone(timezone.utc)
    # Sorgu anı duvar saati, Spark watermark ilerleyişi değildir.
    if start > now or published > now:
        return {"gecici": True, "bayat": None, "durum": "gelecek_zaman", "kesinlesme": "bilinmiyor"}
    stale = (now - end).total_seconds() > bayat_s or (now - published).total_seconds() > bayat_s
    return {"gecici": True, "bayat": stale, "durum": "bayat" if stale else "gecici",
            "kesinlesme": "bilinmiyor"}

def ara(url, index, query):
    payload = json.dumps(query).encode("utf-8")
    request = urllib.request.Request(url.rstrip("/") + "/" + index + "/_search", data=payload,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)

def getir(url, prefix, bayat_s=600, now=None):
    now = now or datetime.now(timezone.utc)
    if bayat_s < 0:
        raise ValueError("Bayatlık sınırı negatif olamaz")
    latest = ara(url, prefix + "-oran", {"size": 1, "query": {"range": {"window.start": {"lte": now.isoformat()}}},
                                        "sort": [{"window.end": "desc"}]})["hits"]["hits"]
    if not latest:
        return {"sorgu_zamani_utc": now.isoformat(), "durum": "sonuc_yok", "oran": None, "yollar": []}
    record = latest[0]["_source"]
    end = record["window"]["end"]
    rows = ara(url, prefix + "-yollar", {"size": 100, "query": {"term": {"window.end": end}},
                                         "sort": [{"ortalama_ms": "desc"}]})["hits"]["hits"]
    return {"sorgu_zamani_utc": now.isoformat(), "bayat_siniri_s": bayat_s,
            "oran": {"veri": record, "zaman_durumu": durum(record, now, bayat_s)},
            "yollar": [{"veri": hit["_source"], "zaman_durumu": durum(hit["_source"], now, bayat_s)} for hit in rows]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://elasticsearch:9200")
    ap.add_argument("--indeks-oneki", default="z6z9-es01")
    ap.add_argument("--bayat-siniri", type=int, default=600)
    args = ap.parse_args()
    print(json.dumps(getir(args.url, args.indeks_oneki, args.bayat_siniri), ensure_ascii=False))
