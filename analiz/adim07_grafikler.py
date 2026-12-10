# -*- coding: utf-8 -*-
"""Güncel Delta özetleriyle Z10 grafikleri; önceki kanıtlara dokunmaz."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from olcum import ekle

K = Path(__file__).resolve().parent.parent / "kanit"
outputs = [K / "adim07-g1-guncel.png", K / "adim07-g2-guncel.png", K / "adim07-grafik-bulgular.json"]
if any(p.exists() for p in outputs):
    raise SystemExit("Grafik kanıtı zaten var; üzerine yazılmaz")
t1 = pd.read_csv(K / "adim07-t1.csv").sort_values("saat_tr")
t2 = pd.read_csv(K / "adim07-t2.csv")
meta = json.loads((K / "adim07-surum.json").read_text(encoding="utf-8"))
peak = t1.loc[t1.ortalama_istek.idxmax()]
low = t1.loc[t1.ortalama_istek.idxmin()]
valid = t2[t2.yol_norm != "(bilinmiyor)"].sort_values(["hata_5xx", "yol_norm"], ascending=[False, True])
top = valid.head(10)
leader = top.iloc[0]
result = {"surum": meta["version"], "temiz_olay": int(t2.istek.sum()),
          "tepe_saat": int(peak.saat_tr), "tepe_ortalama": float(peak.ortalama_istek),
          "dip_saat": int(low.saat_tr), "dip_ortalama": float(low.ortalama_istek),
          "tepe_dip_orani": float(peak.ortalama_istek / low.ortalama_istek),
          "en_cok_5xx_yolu": leader.yol_norm, "en_cok_5xx": int(leader.hata_5xx),
          "en_cok_5xx_yolu_orani_yuzde": float(100 * leader.hata_5xx / leader.durumlu_istek),
          "genel_5xx_yuzde": float(100 * t2.hata_5xx.sum() / t2.durumlu_istek.sum())}
condition = "guncel log_olay Delta v" + str(meta["version"]) + "; Windows-Yerel; adim07 ozetleri"
for name in ("temiz_olay", "tepe_saat", "tepe_ortalama", "dip_saat", "dip_ortalama", "tepe_dip_orani", "en_cok_5xx", "en_cok_5xx_yolu_orani_yuzde", "genel_5xx_yuzde"):
    unit = "%" if name.endswith("yuzde") else "saat" if name.endswith("saat") else "oran" if name.endswith("orani") else "istek"
    ekle("adim-07", "Z10 grafik " + name, condition, 1, result[name], unit)
fig, ax = plt.subplots(figsize=(10, 4.5), dpi=150)
ax.bar(t1.saat_tr, t1.ortalama_istek, color="#257de0")
ax.set(title=f"G1 · Günün saatine göre trafik (Delta v{meta['version']})", xlabel="Saat (Europe/Istanbul)", ylabel="Ortalama istek / saat")
ax.set_xticks(range(24))
ax.grid(axis="y", alpha=.2)
fig.tight_layout()
fig.savefig(outputs[0]); plt.close(fig)
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=150)
plot = top.iloc[::-1]
ax.barh(plot.yol_norm, plot.hata_5xx, color="#257de0")
ax.set(title=f"G2 · En çok 5xx üreten yollar (Delta v{meta['version']})", xlabel="5xx yanıt sayısı", ylabel="Normalleştirilmiş yol")
fig.tight_layout()
fig.savefig(outputs[1]); plt.close(fig)
with outputs[2].open("x", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False), flush=True)
