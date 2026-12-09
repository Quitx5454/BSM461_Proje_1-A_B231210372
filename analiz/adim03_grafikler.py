# -*- coding: utf-8 -*-
"""Adım 3 · grafikler G1 ve G2 (Z10 sorumlusu Üye A).

Girdi: toplu_hat.py'nin Delta T1/T2 tablolarından dışa aktardığı küçük CSV'ler (kanit/adim03-t1.csv, adim03-t2.csv).
Çıktı: kanit/g1-saatlik-trafik.png, kanit/g2-hata-yollari.png, kanit/adim03-grafik-bulgular.txt
Bulgu cümlelerindeki her sayı bu betikte CSV'den hesaplanır; elle sayı yazılmaz.

Çalıştırma (araclar kapsayıcısı; matplotlib kitte yok, README'deki kurulum satırı):
  docker compose exec -T araclar python analiz/adim03_grafikler.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

KOK = "/kit" if os.path.isdir("/kit/kanit") else os.path.join(os.path.dirname(__file__), "..")
K = os.path.join(KOK, "kanit")
SERI = "#257de0"            # kategorik 1. yuva (tek seri; doğrulayıcıdan geçti, açık yüzey)
METIN, IKINCIL, IZGARA, YUZEY = "#191919", "#666666", "#e6e6e6", "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": METIN, "axes.labelcolor": IKINCIL,
                     "xtick.color": IKINCIL, "ytick.color": IKINCIL, "axes.edgecolor": IZGARA,
                     "figure.facecolor": YUZEY, "axes.facecolor": YUZEY})


def tr_sayi(x, basamak=0):
    s = f"{x:,.{basamak}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def eksen_sade(ax, izgara="y"):
    for k in ("top", "right", "left"):
        ax.spines[k].set_visible(False)
    ax.spines["bottom"].set_color(IZGARA)
    ax.grid(axis=izgara, color=IZGARA, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


# ── G1: günün saatine göre trafik ─────────────────────────────────────────
t1 = pd.read_csv(os.path.join(K, "adim03-t1.csv")).sort_values("saat_tr")
tepe = t1.loc[t1["ortalama_istek"].idxmax()]
dip = t1.loc[t1["ortalama_istek"].idxmin()]
genel = t1["ortalama_istek"].mean()
yayilim = ((t1["en_cok"] - t1["en_az"]) / t1["ortalama_istek"]).max()
aksam = t1[t1["saat_tr"].between(17, 21)]["toplam_istek"].sum() / t1["toplam_istek"].sum()
gece = t1[t1["saat_tr"].between(1, 3)]

fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
ax.bar(t1["saat_tr"], t1["ortalama_istek"], width=0.72, color=SERI, edgecolor=YUZEY, linewidth=1)
ax.vlines(t1["saat_tr"], t1["en_az"], t1["en_cok"], color=METIN, linewidth=1, alpha=0.55)
for r, dx, ha in ((tepe, 0, "center"), (dip, 0.36, "right")):
    ax.annotate(f"{int(r['saat_tr']):02d}:00 · {tr_sayi(r['ortalama_istek'])}", (r["saat_tr"] + dx, r["en_cok"]),
                xytext=(0, 4), textcoords="offset points", ha=ha, va="bottom", fontsize=9, color=METIN)
ax.set_xticks(range(24), [f"{h:02d}" for h in range(24)])
ax.set_xlim(-0.6, 23.6)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: tr_sayi(v)))
ax.set_xlabel("Saat (Europe/Istanbul, UTC+3)")
ax.set_ylabel("İstek / saat")
eksen_sade(ax)
fig.suptitle("G1 · Günün saatine göre trafik", x=0.06, ha="left", fontsize=13, fontweight="bold", color=METIN)
ax.set_title("Çubuk: 14 günün ortalaması · çizgi: en az–en çok gün · log_t1_saat (Delta v0, 2.992.373 temiz olay)",
             loc="left", fontsize=9, color=IKINCIL, pad=10)
fig.tight_layout(rect=(0, 0, 1, 0.985))
fig.savefig(os.path.join(K, "g1-saatlik-trafik.png"))
plt.close(fig)

b1 = (f"G1 bulgusu: trafik TR saatiyle {int(tepe['saat_tr']):02d}:00'te en yüksek (saatte ortalama {tr_sayi(tepe['ortalama_istek'])} istek), "
      f"{int(dip['saat_tr']):02d}:00'te en düşük ({tr_sayi(dip['ortalama_istek'])}); tepe/dip oranı {tr_sayi(tepe['ortalama_istek'] / dip['ortalama_istek'], 1)} kat. "
      f"17:00–21:59 arasındaki beş saatin günlük trafikteki payı %{tr_sayi(100 * aksam, 1)}. "
      f"Desen günden güne neredeyse aynı: her saatte en az ve en çok gün arasındaki farkın o saatin ortalamasına oranı "
      f"en fazla %{tr_sayi(100 * yayilim, 1)}.")

# ── G2: en çok 5xx üreten 10 yol ──────────────────────────────────────────
t2 = pd.read_csv(os.path.join(K, "adim03-t2.csv"))
y = (t2.groupby("yol_norm", as_index=False)[["istek", "durumlu_istek", "hata_5xx"]].sum())
y["oran"] = y["hata_5xx"] / y["durumlu_istek"]
bilinmiyor = y[y["yol_norm"] == "(bilinmiyor)"]
y = y[y["yol_norm"] != "(bilinmiyor)"].sort_values(["hata_5xx", "yol_norm"], ascending=[False, True])
ilk10 = y.head(10).iloc[::-1]
genel_oran = t2["hata_5xx"].sum() / t2["durumlu_istek"].sum()

fig, ax = plt.subplots(figsize=(10, 4.8), dpi=150)
ax.barh(ilk10["yol_norm"], ilk10["hata_5xx"], height=0.68, color=SERI, edgecolor=YUZEY, linewidth=1)
for _, r in ilk10.iterrows():
    ax.annotate(f"{tr_sayi(r['hata_5xx'])}  ·  %{tr_sayi(100 * r['oran'], 2)}", (r["hata_5xx"], r["yol_norm"]),
                xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=METIN)
ax.set_xlim(0, ilk10["hata_5xx"].max() * 1.22)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: tr_sayi(v)))
ax.set_xlabel("5xx yanıt sayısı (14 gün)")
ax.tick_params(axis="y", colors=METIN)
eksen_sade(ax, izgara="x")
fig.suptitle("G2 · En çok 5xx hatası üreten 10 yol", x=0.06, ha="left", fontsize=13, fontweight="bold", color=METIN)
ax.set_title(f"Etiket: 5xx sayısı · 5xx oranı (durumu bilinen isteklere göre) · genel oran %{tr_sayi(100 * genel_oran, 2)} · "
             "log_t2_hata_yol (Delta v0)", loc="left", fontsize=9, color=IKINCIL, pad=10)
fig.tight_layout(rect=(0, 0, 1, 0.985))
fig.savefig(os.path.join(K, "g2-hata-yollari.png"))
plt.close(fig)

bir, iki = y.iloc[0], y.iloc[1]
diger = y.iloc[1:10]
b2 = (f"G2 bulgusu: {bir['yol_norm']} yolu {tr_sayi(bir['hata_5xx'])} 5xx ile ikinci sıradaki {iki['yol_norm']} yolunun "
      f"{tr_sayi(bir['hata_5xx'] / iki['hata_5xx'], 1)} katı hata üretiyor, ama 5xx oranı (%{tr_sayi(100 * bir['oran'], 2)}) "
      f"ilk 10'un oran bandının (%{tr_sayi(100 * y.head(10)['oran'].min(), 2)}–%{tr_sayi(100 * y.head(10)['oran'].max(), 2)}) içinde: "
      f"sıralamayı hata eğilimi değil trafik payı belirliyor ({bir['yol_norm']} yolunun istek payı "
      f"%{tr_sayi(100 * bir['istek'] / y['istek'].sum(), 1)}). 2.–10. sıradakilerin 5xx sayıları arasındaki en büyük fark "
      f"{tr_sayi(diger['hata_5xx'].max() - diger['hata_5xx'].min())} (2. sıranın sayısına oranı %{tr_sayi(100 * (diger['hata_5xx'].max() - diger['hata_5xx'].min()) / diger['hata_5xx'].max(), 1)}); "
      f"bu sıra küçük değişikliklerle yer değiştirebilir.")
with open(os.path.join(K, "adim03-grafik-bulgular.txt"), "w", encoding="utf-8") as f:
    f.write("# Adım 3 · grafik bulguları (analiz/adim03_grafikler.py; sayılar kanit/adim03-t1.csv ve adim03-t2.csv'den)\n\n")
    f.write(b1 + "\n\n" + b2 + "\n\n")
    f.write(f"Not: yol değeri bilinmeyen (null) istekler ayrı grupta tutuldu ve sıralamaya alınmadı: "
            f"{tr_sayi(bilinmiyor['istek'].sum())} istek, {tr_sayi(bilinmiyor['hata_5xx'].sum())} 5xx.\n")
print(b1, "\n\n" + b2)
