# -*- coding: utf-8 -*-
"""Onaylı Z11: ES yazımı öncesinde servisi kes, aynı checkpoint ile toparla.

Komut ana makinede çalışır. Başka konu/indeks/checkpoint silmez ve finally'de ES'i başlatır.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from olcum import ekle

root = Path(__file__).resolve().parent.parent
name = "z11-es-kesinti01"
prefix = "z8-" + name
base = "http://localhost:9200"
logpath = root / "kanit" / "adim06-es-kesinti-ilk.log"
restartlog = root / "kanit" / "adim06-es-kesinti-tekrar.log"
evidencepath = root / "kanit" / "adim06-es-kesinti.json"
if any(p.exists() for p in (logpath, restartlog, evidencepath)):
    raise SystemExit("Deney kanıtı zaten var; üzerine yazmamak için duruldu.")

def es(path, data=None, method=None):
    req = urllib.request.Request(base + path, data=None if data is None else json.dumps(data).encode(),
                                 method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=4) as response:
        return json.load(response)

def snapshot(index):
    result = es("/" + index + "/_search", {"size": 1000, "query": {"match_all": {}}})
    hits = result["hits"]["hits"]
    if result["hits"]["total"]["value"] != len(hits):
        raise RuntimeError("Karşılaştırma için çok fazla belge")
    return {x["_id"]: {k: v for k, v in x["_source"].items() if k != "yayin_zamani_utc"} for x in hits}

reference = {k: snapshot("z8-es01-" + k) for k in ("oran", "yollar")}
if not all(reference.values()):
    raise SystemExit("Referans indekslerinden biri boş")
for kind in reference:
    try:
        es("/" + prefix + "-" + kind + "/_count")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    else:
        raise SystemExit("Deney indeksi zaten var; mevcut veri korunuyor")

command = ["docker", "compose", "exec", "-T", "-e", "MAKINE=Windows-Yerel", "spark", "spark-submit",
           "is/akis_hat.py", "--asama", "analiz", "--deney", name, "--girdi-deney", "uyari01",
           "--esik", "0.15", "--es-cikti", "--available-now"]
result = {"referans_indeks": "z8-es01-*", "girdi": "uyari01", "deney": name,
          "referans_sayilari": {k: len(v) for k, v in reference.items()}}
process = None
stop_attempted = False
try:
    with logpath.open("x", encoding="utf-8") as log:
        process = subprocess.Popen(command + ["--deney-es-bekle"], cwd=root, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 150
        while time.monotonic() < deadline:
            if "Z11_ES_YAZMA_BEKLIYOR" in logpath.read_text(encoding="utf-8", errors="replace"):
                break
            if process.poll() is not None:
                raise RuntimeError("Akış yazıma ulaşmadan sonlandı")
            time.sleep(0.5)
        else:
            raise RuntimeError("Yazma aşamasını bekleme zaman aşımı")
        start = time.monotonic()
        stop_attempted = True
        subprocess.run(["docker", "compose", "stop", "elasticsearch"], cwd=root, check=True, timeout=60, capture_output=True)
        result["es_durdurma_s"] = round(time.monotonic() - start, 3)
        subprocess.run(["docker", "compose", "exec", "-T", "spark", "touch", "/tmp/z11-es-devam-" + name],
                       cwd=root, check=True, timeout=20, capture_output=True)
        result["ilk_is_cikis"] = process.wait(timeout=120)
        if result["ilk_is_cikis"] == 0:
            raise RuntimeError("Kesinti altında iş beklenmedik biçimde başarılı oldu")
finally:
    if stop_attempted:
        started = time.monotonic()
        subprocess.run(["docker", "compose", "start", "elasticsearch"], cwd=root, check=True, timeout=60, capture_output=True)
        deadline = time.monotonic() + 180
        while True:
            try:
                health = es("/_cluster/health")
                if health.get("status") in ("green", "yellow"):
                    break
            except (OSError, urllib.error.URLError):
                pass
            if time.monotonic() > deadline:
                raise RuntimeError("Elasticsearch yeniden başladı ama sağlıklı duruma ulaşamadı")
            time.sleep(1)
        result["es_baslatmadan_sagliga_s"] = round(time.monotonic() - started, 3)
        result["es_saglik"] = health["status"]

with restartlog.open("x", encoding="utf-8") as log:
    started = time.monotonic()
    retry = subprocess.run(command, cwd=root, stdout=log, stderr=subprocess.STDOUT, timeout=240)
    result["yeniden_is_s"] = round(time.monotonic() - started, 3)
    result["yeniden_is_cikis"] = retry.returncode
if retry.returncode != 0:
    raise RuntimeError("Yeniden başlatılan Spark işi başarısız; kanıt günlüklerine bakın")

comparison = {}
for kind, expected in reference.items():
    es("/" + prefix + "-" + kind + "/_refresh", method="POST")
    actual = snapshot(prefix + "-" + kind)
    missing = expected.keys() - actual.keys()
    extra = actual.keys() - expected.keys()
    different = sum(expected[key] != actual[key] for key in expected.keys() & actual.keys())
    comparison[kind] = {"referans": len(expected), "cikti": len(actual), "eksik": len(missing),
                        "fazla": len(extra), "icerik_farkli": different}
result["karsilastirma"] = comparison
for metric in ("es_durdurma_s", "es_baslatmadan_sagliga_s", "yeniden_is_s"):
    ekle("adim-06", "Z11 " + metric, "ES yazma oncesi kesinti; ayri checkpoint; tek deneme", 1, result[metric], "s")
for kind, counts in comparison.items():
    for metric, value in counts.items():
        ekle("adim-06", "Z11 ES " + kind + " " + metric, "yeniden baslatma; belge kimligi ve icerigi", 1, value, "belge")
with evidencepath.open("x", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False), flush=True)
