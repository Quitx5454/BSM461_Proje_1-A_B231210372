# -*- coding: utf-8 -*-
"""Sorgu sonucu için zaman durumunun sınır ve hata durumlarını doğrular."""
import json
from datetime import datetime, timedelta, timezone
from servis_sorgu import durum
from olcum import ekle

now = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
def belge(start, end, published):
    return {"window": {"start": start.isoformat(), "end": end.isoformat()}, "yayin_zamani_utc": published.isoformat()}

cases = {
    "acik_pencere": (belge(now - timedelta(minutes=1), now + timedelta(minutes=4), now), True, False, "gecici"),
    "eski_pencere_yeni_yayin": (belge(now - timedelta(minutes=16), now - timedelta(minutes=11), now), True, True, "bayat"),
    "yeni_pencere_eski_yayin": (belge(now - timedelta(minutes=4), now + timedelta(minutes=1), now - timedelta(minutes=11)), True, True, "bayat"),
    "gelecek_yayin": (belge(now - timedelta(minutes=1), now + timedelta(minutes=4), now + timedelta(seconds=1)), True, None, "gelecek_zaman"),
    "sinir_600_s": (belge(now - timedelta(minutes=15), now - timedelta(seconds=600), now - timedelta(seconds=600)), True, False, "gecici"),
}
results = {}
for name, (doc, provisional, stale, status) in cases.items():
    actual = durum(doc, now)
    assert (actual["gecici"], actual["bayat"], actual["durum"]) == (provisional, stale, status), (name, actual)
    results[name] = actual
    ekle("adim-06", "Zaman durumu testi " + name, "sabit UTC saat; deterministik sinir testi", 1, 1, "1=basarili")
with open("/kit/kanit/adim06-zaman-testi.json", "w", encoding="utf-8") as out:
    json.dump(results, out, ensure_ascii=False, indent=2)
print(json.dumps({"basarili_senaryo": len(results), "senaryolar": list(results)}, ensure_ascii=False))
