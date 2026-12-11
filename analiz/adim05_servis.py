# -*- coding: utf-8 -*-
"""Z6/Z9: Z8 sonuçlarını açık eşlemeyle kopyala, sorgula ve p99 ölç."""
import json
import math
import time
import urllib.error
import urllib.request
from olcum import ekle

BASE = "http://elasticsearch:9200"
PREFIX = "z6z9-es01-"

def http(method, path, data=None, content_type="application/json"):
    body = None if data is None else (data.encode("utf-8") if isinstance(data, str) else json.dumps(data).encode("utf-8"))
    req = urllib.request.Request(BASE + path, data=body, method=method, headers={"Content-Type": content_type})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

window = {"properties": {"start": {"type": "date"}, "end": {"type": "date"}}}
common = {"window": window, "yayin_zamani_utc": {"type": "date"}}
schemas = {
    "oran": {**common, "durumlu": {"type": "long"}, "hata": {"type": "long"},
             "oran": {"type": "double"}, "esik_asildi": {"type": "boolean"}},
    "yollar": {**common, "yol_norm": {"type": "keyword", "fields": {"metin": {"type": "text", "analyzer": "standard"}}},
               "istek": {"type": "long"}, "ortalama_ms": {"type": "double"}, "p95_ms": {"type": "double"}},
}

def on_kontrol():
    """Her iki hedef ve kaynağı, herhangi bir indeks oluşturmadan doğrula."""
    sources = {}
    for name in schemas:
        target = PREFIX + name
        try:
            http("GET", "/" + target + "/_count")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        else:
            raise RuntimeError("Hedef indeks zaten var; hiçbir değişiklik yapılmadı: " + target)
    for name in schemas:
        source = "z8-es01-" + name
        try:
            original = http("POST", "/" + source + "/_search", {"size": 1000, "query": {"match_all": {}}})
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise RuntimeError("Kaynak indeks bulunamadı; önce es01 akışını çalıştırın: " + source) from e
            raise
        total = original["hits"]["total"]["value"]
        if total == 0 or total > len(original["hits"]["hits"]):
            raise RuntimeError("Kaynak boş veya 1000'den fazla; hiçbir indeks oluşturulmadı: " + source)
        sources[name] = original
    return sources


sources = on_kontrol()
counts = {}
for name, fields in schemas.items():
    target = PREFIX + name
    try:
        http("PUT", "/" + target, {"settings": {"number_of_shards": 1, "number_of_replicas": 0},
                                    "mappings": {"dynamic": "strict", "properties": fields}})
    except urllib.error.HTTPError as e:
        if e.code != 400 or "resource_already_exists_exception" not in e.read().decode("utf-8"):
            raise
        raise RuntimeError("Mevcut servis verisini eski deney özetiyle ezmemek için durduruldu: " + target)
    original = sources[name]
    operations = []
    for hit in original["hits"]["hits"]:
        operations.extend((json.dumps({"index": {"_index": target, "_id": hit["_id"]}}),
                           json.dumps(hit["_source"], ensure_ascii=False)))
    if operations:
        bulk = http("POST", "/_bulk?refresh=wait_for", "\n".join(operations) + "\n", "application/x-ndjson")
        if bulk.get("errors"):
            raise RuntimeError("Bulk kopyalama hatası: " + json.dumps(bulk["items"], ensure_ascii=False)[:1000])
    counts[name] = http("GET", "/" + target + "/_count")["count"]
    if counts[name] != original["hits"]["total"]["value"]:
        raise RuntimeError("Kaynak ve hedef belge sayısı farklı")
    ekle("adim-05", "Z6 indeks " + name + " belge sayisi", "Z8 es01 ozeti; strict mapping", 1, counts[name], "belge")

latest = http("POST", "/" + PREFIX + "oran/_search", {"size": 1, "sort": [{"window.end": "desc"}]})
end = latest["hits"]["hits"][0]["_source"]["window"]["end"]
queries = {
    "son_hata": ("oran", {"size": 1, "sort": [{"window.end": "desc"}]}),
    "yol_arama": ("yollar", {"size": 10, "query": {"bool": {"filter": [{"term": {"yol_norm": "/api/arama"}}, {"term": {"window.end": end}}]}}}),
    "yol_toplama": ("yollar", {"size": 0, "query": {"term": {"window.end": end}},
                     "aggs": {"yollar": {"terms": {"field": "yol_norm", "size": 20, "order": {"ortalama_sure": "desc"}},
                                           "aggs": {"ortalama_sure": {"avg": {"field": "ortalama_ms"}}}}}}),
}
results = {}
for name, (index, query) in queries.items():
    path = "/" + PREFIX + index + "/_search"
    for _ in range(20):
        http("POST", path, query)
    elapsed = []
    took = []
    for i in range(300):
        started = time.perf_counter()
        response = http("POST", path, query)
        elapsed.append((time.perf_counter() - started) * 1000)
        took.append(response["took"])
        ekle("adim-05", "Z6 " + name + " istemci gecikmesi", "20 isinma; 300 tekrar; docker araclar->ES; tek dugum", i + 1, round(elapsed[-1], 4), "ms")
        ekle("adim-05", "Z6 " + name + " ES took", "20 isinma; 300 tekrar; docker araclar->ES; tek dugum", i + 1, took[-1], "ms")
    def percentile(values, fraction):
        return sorted(values)[math.ceil(len(values) * fraction) - 1]
    stats = {"p50_ms": percentile(elapsed, .5), "p95_ms": percentile(elapsed, .95), "p99_ms": percentile(elapsed, .99),
             "es_took_p99_ms": percentile(took, .99), "tekrar": len(elapsed)}
    for key, value in stats.items():
        if key != "tekrar":
            ekle("adim-05", "Z6 " + name + " " + key, "20 isinma; 300 tekrar; nearest-rank", 1, value, "ms")
    results[name] = {"index": PREFIX + index, "sorgu": query, "sonuc": response, "istatistik": stats}

evidence = {"belge_sayilari": counts, "son_pencere_sonu": end, "mappings": schemas,
            "analizor": http("POST", "/" + PREFIX + "yollar/_analyze", {"analyzer": "standard", "text": "/api/arama"}),
            "sorgular": results}
with open("/kit/kanit/adim05-servis-arama.json", "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)
print(json.dumps({"belge_sayilari": counts, "son_pencere_sonu": end,
                  "istatistikler": {k: v["istatistik"] for k, v in results.items()},
                  "arama_toplam": results["yol_arama"]["sonuc"]["hits"]["total"],
                  "toplama": results["yol_toplama"]["sonuc"]["aggregations"]}, ensure_ascii=False))
