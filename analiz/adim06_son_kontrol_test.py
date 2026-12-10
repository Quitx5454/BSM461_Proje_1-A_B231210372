# -*- coding: utf-8 -*-
"""Kesinti betiğinin gerçek ES yardımcılarını güvenle, kesinti yapmadan sınar."""
import ast
import json
import urllib.error
import urllib.request
from pathlib import Path
from olcum import ekle

source = Path("/kit/analiz/adim06_es_kesinti.py").read_text(encoding="utf-8")
tree = ast.parse(source)
functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("es", "snapshot")]
assert {f.name for f in functions} == {"es", "snapshot"}
scope = {"json": json, "urllib": urllib, "base": "http://elasticsearch:9200"}
exec(compile(ast.Module(body=functions, type_ignores=[]), "adim06_es_kesinti.py", "exec"), scope)
es, snapshot = scope["es"], scope["snapshot"]
result = {}
for kind in ("oran", "yollar"):
    target = "z8-z11-es-kesinti01-" + kind
    refreshed = es("/" + target + "/_refresh", method="POST")
    assert refreshed["_shards"]["failed"] == 0
    reference, actual = snapshot("z8-es01-" + kind), snapshot(target)
    missing, extra = reference.keys() - actual.keys(), actual.keys() - reference.keys()
    changed = sum(reference[k] != actual[k] for k in reference.keys() & actual.keys())
    assert not missing and not extra and not changed
    result[kind] = {"refresh_basarisiz_shard": refreshed["_shards"]["failed"], "referans": len(reference),
                    "cikti": len(actual), "eksik": len(missing), "fazla": len(extra), "icerik_farkli": changed}
    for metric, value in result[kind].items():
        ekle("adim-06", "Z11 son kontrol " + kind + " " + metric,
             "mevcut indeks; gercek es ve snapshot fonksiyonlari; ES durdurulmadi", 1, value, "adet")
try:
    snapshot("z11-var-olmayan-test-indeksi-6e4d7")
    raise AssertionError("Olmayan indeks hatası algılanmadı")
except urllib.error.HTTPError as exc:
    assert exc.code == 404
    result["olmayan_indeks_http"] = exc.code
    ekle("adim-06", "Z11 son kontrol olmayan indeks HTTP", "okuma deneyi; hata yayilimi", 1, exc.code, "HTTP")
with open("/kit/kanit/adim06-son-kontrol-test.json", "x", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
