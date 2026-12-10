# -*- coding: utf-8 -*-
"""Canlı Spark yazımı sonrası eşlemeyi ve beklenmeyen alan reddini doğrula."""
import json
import urllib.error
import urllib.request
from olcum import ekle

base = "http://elasticsearch:9200"
result = {}
for name in ("oran", "yollar"):
    index = "z6z9-es01-" + name
    with urllib.request.urlopen(urllib.request.Request(base + "/" + index + "/_refresh", method="POST")) as r:
        json.load(r)
    with urllib.request.urlopen(base + "/" + index + "/_mapping") as r:
        mapping = json.load(r)[index]["mappings"]
    with urllib.request.urlopen(base + "/" + index + "/_count") as r:
        count = json.load(r)["count"]
    result[name] = {"belge": count, "dynamic": mapping["dynamic"], "ham_ip_var": "ip" in mapping["properties"]}
    ekle("adim-05", "Z6 canli sonrasi " + name + " belge", "Spark foreachBatch; strict mapping", 1, count, "belge")

req = urllib.request.Request(base + "/z6z9-es01-oran/_doc/strict-test", data=b'{"beklenmeyen_alan":true}',
                             method="PUT", headers={"Content-Type": "application/json"})
try:
    urllib.request.urlopen(req)
    raise RuntimeError("Beklenmeyen alan reddedilmedi")
except urllib.error.HTTPError as e:
    response = json.loads(e.read())
    if e.code != 400 or response["error"]["type"] != "strict_dynamic_mapping_exception":
        raise
    result["strict_test"] = {"http": e.code, "hata_turu": response["error"]["type"]}
    ekle("adim-05", "Z6 strict mapping red", "beklenmeyen alan; HTTP 400", 1, 1, "1=evet")
with open("/kit/kanit/adim05-canli-dogrulama.json", "w", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
