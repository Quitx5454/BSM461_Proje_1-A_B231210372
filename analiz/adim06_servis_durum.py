# -*- coding: utf-8 -*-
"""Z11 sonunda yalnızca proje Compose servislerinin durumunu kaydeder."""
import json
import subprocess
from olcum import ekle

raw = subprocess.check_output(["docker", "compose", "ps", "--format", "json"], text=True, encoding="utf-8")
services = [json.loads(line) for line in raw.splitlines() if line.strip()]
required = {"araclar", "spark", "kafka", "s3", "elasticsearch"}
by_name = {x["Service"]: x for x in services}
result = {name: {"state": by_name.get(name, {}).get("State"),
                 "health": by_name.get(name, {}).get("Health")} for name in sorted(required)}
for name, info in result.items():
    good = info["state"] == "running" and (name not in ("kafka", "s3", "elasticsearch") or info["health"] == "healthy")
    ekle("adim-06", "Z11 son servis " + name, "docker compose ps; is ve araclar icin healthcheck yok", 1, int(good), "1=uygun")
with open("kanit/adim06-servis-son.json", "x", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False))
if any(x["state"] != "running" or (n in ("kafka", "s3", "elasticsearch") and x["health"] != "healthy")
       for n, x in result.items()):
    raise SystemExit("En az bir proje servisi beklenen durumda değil")
