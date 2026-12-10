# -*- coding: utf-8 -*-
"""Kesinti denemesinde referans ve yeniden başlayan ES sonuçlarını karşılaştır."""
import json
import argparse
from pathlib import Path
import urllib.request
from olcum import ekle

ap = argparse.ArgumentParser()
ap.add_argument("--cikti", default="adim06-es-karsilastirma.json")
args = ap.parse_args()
if Path(args.cikti).name != args.cikti or not args.cikti.endswith(".json"):
    ap.error("çıktı adı yalnızca kanit/ altında bir JSON dosya adı olmalı")
output = Path("/kit/kanit") / args.cikti
if output.exists():
    raise SystemExit("Kanıt zaten var; üzerine yazılmadı")

base = "http://elasticsearch:9200"
def snapshot(index):
    req = urllib.request.Request(base + "/" + index + "/_refresh", method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        json.load(r)
    query = json.dumps({"size": 1000, "query": {"match_all": {}}}).encode()
    req = urllib.request.Request(base + "/" + index + "/_search", data=query,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    hits = data["hits"]["hits"]
    if data["hits"]["total"]["value"] != len(hits):
        raise RuntimeError("Sonuçlar karşılaştırma sınırını aşıyor")
    return {h["_id"]: {k: v for k, v in h["_source"].items() if k != "yayin_zamani_utc"} for h in hits}

result = {}
for kind in ("oran", "yollar"):
    expected = snapshot("z8-es01-" + kind)
    actual = snapshot("z8-z11-es-kesinti01-" + kind)
    shared = expected.keys() & actual.keys()
    differences = [k for k in shared if expected[k] != actual[k]]
    result[kind] = {"referans": len(expected), "cikti": len(actual),
                    "eksik": len(expected.keys() - actual.keys()), "fazla": len(actual.keys() - expected.keys()),
                    "icerik_farkli": len(differences)}
    if differences:
        key = differences[0]
        result[kind]["ornek_fark"] = {"referans": expected[key], "cikti": actual[key]}
    for metric in ("referans", "cikti", "eksik", "fazla", "icerik_farkli"):
        ekle("adim-06", "Z11 ES " + kind + " " + metric,
             "servis kesintisi; Spark ayni checkpoint; yayin zamani karsilastirma disi", 1, result[kind][metric], "belge")
with output.open("x", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
