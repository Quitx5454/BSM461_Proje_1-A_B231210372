# -*- coding: utf-8 -*-
"""Gerçek ES'den servis yanıtını okur ve zaman etiketini kanıta kaydeder."""
import json
from servis_sorgu import getir
from olcum import ekle

result = getir("http://elasticsearch:9200", "z6z9-es01")
assert result["oran"] is not None, "Ölçüm için pencere bulunamadı"
assert result["oran"]["zaman_durumu"]["kesinlesme"] == "bilinmiyor"
assert all("window" in x["veri"] and "zaman_durumu" in x for x in result["yollar"])
ekle("adim-06", "Servis sorgusu zaman durumu yol belge", "z6z9-es01; gerçek Elasticsearch", 1, len(result["yollar"]), "belge")
ekle("adim-06", "Servis sorgusu bayat sonucu", "z6z9-es01; 600 s; gerçek Elasticsearch", 1,
     int(result["oran"]["zaman_durumu"]["bayat"] is True), "1=evet")
with open("/kit/kanit/adim06-servis-sorgu.json", "w", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps({"oran_zaman_durumu": result["oran"]["zaman_durumu"], "yol_sayisi": len(result["yollar"])}, ensure_ascii=False))
