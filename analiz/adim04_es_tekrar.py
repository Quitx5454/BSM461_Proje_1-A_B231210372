# -*- coding: utf-8 -*-
"""Aynı pencereleri aynı belge kimlikleriyle tekrar yazar; belge sayısını karşılaştırır."""
import hashlib
import json
import urllib.request
from olcum import ekle

base = "http://elasticsearch:9200"
result = {}
for name in ("oran", "yollar"):
    index = "z8-es01-" + name
    def count():
        with urllib.request.urlopen(urllib.request.Request(base + "/" + index + "/_refresh", method="POST")) as response:
            json.load(response)
        with urllib.request.urlopen(base + "/" + index + "/_count") as response:
            return json.load(response)["count"]
    before = count()
    operations = []
    with open("/kit/kanit/adim04-es01-" + name + "-sonuc.jsonl", encoding="utf-8") as data:
        for line in data:
            record = json.loads(line)
            record.pop("parti", None)
            identity = [record["window"]["start"], record["window"]["end"], record.get("yol_norm")]
            doc_id = hashlib.sha256(json.dumps(identity, ensure_ascii=True).encode("utf-8")).hexdigest()
            operations.extend((json.dumps({"index": {"_index": index, "_id": doc_id}}), json.dumps(record, ensure_ascii=False)))
    payload = ("\n".join(operations) + "\n").encode("utf-8")
    req = urllib.request.Request(base + "/_bulk", data=payload, headers={"Content-Type": "application/x-ndjson"})
    with urllib.request.urlopen(req, timeout=30) as response:
        if json.load(response).get("errors"):
            raise RuntimeError("bulk tekrar yazımında hata")
    after = count()
    result[name] = {"once": before, "sonra": after, "tekrar_yazilan": len(operations) // 2}
    for label, value in result[name].items():
        ekle("adim-04", "Z8 ES tekrar " + name + " " + label, "aynı belge kimligiyle tekrar yazma", 1, value, "belge")
with open("/kit/kanit/adim04-es-tekrar.json", "w", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
