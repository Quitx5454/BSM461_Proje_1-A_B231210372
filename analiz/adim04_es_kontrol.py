# -*- coding: utf-8 -*-
"""Z8 akış indekslerinin belge sayısını ve ham IP alanı yokluğunu kontrol et."""
import json
import os
import urllib.request
from olcum import ekle

base = "http://elasticsearch:9200"
result = {}
for name in ("oran", "yollar"):
    index = "z8-es01-" + name
    req = urllib.request.Request(base + "/" + index + "/_refresh", method="POST")
    with urllib.request.urlopen(req, timeout=30) as response:
        json.load(response)
    with urllib.request.urlopen(base + "/" + index + "/_count", timeout=30) as response:
        count = json.load(response)["count"]
    with urllib.request.urlopen(base + "/" + index + "/_mapping", timeout=30) as response:
        mapping = json.load(response)
    fields = mapping[index]["mappings"].get("properties", {})
    result[name] = {"belge_sayisi": count, "alanlar": sorted(fields), "ham_ip_alani_var": "ip" in fields}
    ekle("adim-04", "Z8 ES " + name + " belge", "deney es01; pencere guncellemesi; tek calistirma", 1, count, "belge")
    ekle("adim-04", "Z8 ES " + name + " ham ip alani", "deney es01; mapping kontrolu", 1, int("ip" in fields), "1=var")
with open("/kit/kanit/adim04-es-kontrol.json", "w", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
