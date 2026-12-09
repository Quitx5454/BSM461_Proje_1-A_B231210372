# -*- coding: utf-8 -*-
"""Adım 3 · Z7 — atomik yazma deneyini yöneten betik (ana makinede çalışır).

  python3 analiz/adim03_atomik_kes.py erken  [--gecikme 2.5]   # "YAZMA BASLADI"dan sabit süre sonra
  python3 analiz/adim03_atomik_kes.py gorev                    # S3'te ilk YENİ veri dosyası görününce
  python3 analiz/adim03_atomik_kes.py commit                   # (parquet) _temporary DIŞINDA ilk yeni dosya görününce
  seçenekler: --tur delta parquet · --sinyal INT KILL

Her (biçim, sinyal) için: 1) hazirla: 3.000.000 satırlık sağlam önceki sürüm (surum=0); 2) denetle (ÖNCE);
3) kes: aynı veriyi surum=1 ile overwrite olarak yazmaya başlar, tetik anında spark kapsayıcısındaki bu işe ait
süreçlere (JVM + Python sürücüsü) sinyal gider; 4) denetle (SONRA).
Dosya tetiklerinde gözcü araclar kapsayıcısında S3'ü (boto3) ~50 ms arayla listeler; koşul sağlanınca bağlı
klasöre /kit/.atomik_tetik dosyasını bırakır; spark kapsayıcısındaki bekçi bu dosyayı görünce sinyali gönderir
(iki docker exec gecikmesi yerine ~10 ms).
INT = Ctrl+C gibi kesinti (Spark işi iptal etmeye çalışır); KILL = çökme / güç kesilmesi (temizlik yapılamaz).
Kanıt: kanit/delta-atomik-<biçim>-<sinyal>-<tetik>.txt
"""
import argparse
import os
import subprocess
import time

ap = argparse.ArgumentParser()
ap.add_argument("tetik", choices=["erken", "gorev", "commit"])
ap.add_argument("--gecikme", type=float, default=2.5)
ap.add_argument("--tur", nargs="+", default=["delta", "parquet"])
ap.add_argument("--sinyal", nargs="+", default=["INT", "KILL"])
a = ap.parse_args()
SPARK = ["docker", "compose", "exec", "-T", "spark"]
ARACLAR = ["docker", "compose", "exec", "-T", "araclar"]
TETIK_DOSYA = ".atomik_tetik"

BEKCI = r"""
import os, signal, sys, time
sig = getattr(signal, "SIG" + sys.argv[1]); aranan = sys.argv[3:]; tetik = sys.argv[2]
if tetik != "-":
    print("HAZIR", flush=True)
    t0 = time.time()
    while not os.path.exists(tetik):
        if time.time() - t0 > 150:
            print("tetik gelmedi (150 s)"); sys.exit(1)
        time.sleep(0.01)
hedef = []
for pid in filter(str.isdigit, os.listdir("/proc")):
    try:
        cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode()
    except OSError:
        continue
    if int(pid) != os.getpid() and all(p in cmd for p in aranan):
        hedef.append((int(pid), cmd.split()[0]))
for pid, _ in hedef:
    os.kill(pid, sig)
print(time.strftime("%H:%M:%S") + " sinyal SIG" + sys.argv[1] + " gönderildi: " + ", ".join(f"{p} ({c})" for p, c in hedef), flush=True)
"""

GOZCU = r"""
import sys, time
sys.path.insert(0, "/kit/araclar")
from ortak import s3
kova, onek, kip, tetik = sys.argv[1:5]
c = s3()
def liste():
    sonuc, tok = [], None
    while True:
        r = c.list_objects_v2(Bucket=kova, Prefix=onek, **({"ContinuationToken": tok} if tok else {}))
        sonuc += [o["Key"][len(onek):] for o in r.get("Contents", [])]
        if not r.get("IsTruncated"):
            return sonuc
        tok = r["NextContinuationToken"]
taban = set(liste())
print(f"HAZIR taban {len(taban)} nesne", flush=True)
t0 = time.time()
while time.time() - t0 < 150:
    yeni = [k for k in liste() if k not in taban and k.endswith(".parquet")]
    gecici = [k for k in yeni if "_temporary" in k]
    son = [k for k in yeni if "_temporary" not in k]
    if (kip == "gorev" and yeni) or (kip == "commit" and son):
        open(tetik, "w").close()
        print(time.strftime("%H:%M:%S") + f" TETİK: yeni veri dosyası {len(yeni)} (_temporary içinde {len(gecici)}, son yerinde {len(son)}); örnek: {(son or gecici)[0]}", flush=True)
        sys.exit(0)
    time.sleep(0.05)
print("koşul 150 s içinde oluşmadı", flush=True)
"""


def calistir(asama, tur, sinyal):
    p = subprocess.run(SPARK + ["spark-submit", "is/adim03_atomik.py", "--tur", tur, "--asama", asama,
                                "--sinyal", sinyal.lower(), "--tetik", a.tetik], capture_output=True, text=True)
    return p.stdout.splitlines() + [f"(çıkış kodu {p.returncode})"]


def zaman():
    return time.strftime("%H:%M:%S")


def satir_bekle(p, onek, kayit):
    for s in p.stdout:
        kayit.append("   " + s.rstrip())
        if s.startswith(onek):
            return


for tur in a.tur:
    if a.tetik == "commit" and tur == "delta":
        print("delta için commit tetiği yok: Delta görevleri dosyayı doğrudan son yerine yazar, commit tek bir _delta_log JSON'udur")
        continue
    for sinyal in a.sinyal:
        ek = "" if a.tetik == "erken" else "_" + a.tetik
        kova, onek = (("tablolar", "deney/atomik_delta_") if tur == "delta" else ("islenmis", "deney/atomik_parquet_"))
        onek += sinyal.lower() + ek + "/"
        tanim = {"erken": f"YAZMA BASLADI'dan {a.gecikme} s sonra",
                 "gorev": "S3'te ilk yeni veri dosyası (bir görevin bitmiş çıktısı) görününce",
                 "commit": "_temporary dışında, son yerinde ilk yeni dosya görününce (iş commit'i sürerken)"}[a.tetik]
        kayit = [f"# Atomik yazma deneyi · biçim {tur} · sinyal SIG{sinyal} · tetik: {tanim} · Mac-M2-16GB",
                 f"# Hedef: s3a://{kova}/{onek}",
                 "# Yazma: 3.000.000 satır, partitionBy(tarih), zstd, mode=overwrite · betik: analiz/adim03_atomik_kes.py + is/adim03_atomik.py", ""]
        kayit += [f"[{zaman()}] 1. hazirla"] + ["   " + s for s in calistir("hazirla", tur, sinyal)]
        kayit += [f"[{zaman()}] 2. denetle (ÖNCE)"] + ["   " + s for s in calistir("denetle", tur, sinyal)]
        if os.path.exists(TETIK_DOSYA):
            os.remove(TETIK_DOSYA)
        aranan = ["adim03_atomik.py", "--asama kes"]
        if a.tetik != "erken":
            bekci = subprocess.Popen(SPARK + ["python3", "-c", BEKCI, sinyal, "/kit/" + TETIK_DOSYA] + aranan,
                                     stdout=subprocess.PIPE, text=True)
            satir_bekle(bekci, "HAZIR", [])
            gozcu = subprocess.Popen(ARACLAR + ["python3", "-c", GOZCU, kova, onek, a.tetik, "/kit/" + TETIK_DOSYA],
                                     stdout=subprocess.PIPE, text=True)
            satir_bekle(gozcu, "HAZIR", kayit)
        kayit.append(f"[{zaman()}] 3. kes: yazma arka planda başlatıldı")
        p = subprocess.Popen(SPARK + ["spark-submit", "is/adim03_atomik.py", "--tur", tur, "--asama", "kes",
                                      "--sinyal", sinyal.lower(), "--tetik", a.tetik],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        satir_bekle(p, "YAZMA BASLADI", kayit)
        t_bas = time.time()
        if a.tetik == "erken":
            time.sleep(a.gecikme)
            o = subprocess.run(SPARK + ["python3", "-c", BEKCI, sinyal, "-"] + aranan, capture_output=True, text=True)
            kayit.append(f"[{zaman()}]    YAZMA BASLADI'dan {time.time() - t_bas:.1f} s sonra: {o.stdout.strip()}")
        else:
            g, _ = gozcu.communicate(timeout=200)
            b, _ = bekci.communicate(timeout=200)
            kayit += ["   gözcü: " + s for s in g.splitlines()] + ["   bekçi: " + s for s in b.splitlines()]
        try:
            kalan, _ = p.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            p.kill()
            kalan, _ = p.communicate()
        kayit += ["   " + s for s in kalan.splitlines()] + [f"   (kes çıkış kodu {p.returncode})"]
        if os.path.exists(TETIK_DOSYA):
            os.remove(TETIK_DOSYA)
        kayit += [f"[{zaman()}] 4. denetle (SONRA)"] + ["   " + s for s in calistir("denetle", tur, sinyal)]
        metin = "\n".join(kayit) + "\n"
        with open(f"kanit/delta-atomik-{tur}-{sinyal.lower()}-{a.tetik}.txt", "w", encoding="utf-8") as f:
            f.write(metin)
        print(metin)
