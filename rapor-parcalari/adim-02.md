# Adım 02 — Mimari taslak, depolama ve bölümleme (yönerge Adım 5–7)

Grup kodu B231210372 · Şablon 1 (log) · Tarih: 2026-12-09 · Makine: Mac-M2-16GB (Apple M2, 16 GiB, 8 çekirdek; Docker'a 7,75 GiB)
Kapsam: Z0 taslak, Z1'in kalanı, Z2, Z3, Z4, Z10 kirli veri sayımı.

Ölçüm düzeni: her süre ölçümünde önce 1 ısınma çalıştırması yapıldı (sayılmadı), sonra 3 tekrar alındı ve ortalaması yazıldı. Ölçümler başka iş çalışmazken tek tek alındı. Elasticsearch kapsayıcısı açıktı ama boştaydı (indeks yok). Isınmalar dahil bütün değerler `kanit/olcumler.csv` dosyasında (`tekrar_no` = `isinma`, `1..3`, `ort`). Spark: yerel kip, 8 çekirdek, `spark.driver.memory 1g`, `spark.sql.shuffle.partitions 8`.

## Yapılanlar

0. **Hazırlık.** `kanit/olcumler.csv` dosyasına `makine` sütunu eklendi; mevcut 38 satır `Mac-M2-16GB` ile dolduruldu. CLAUDE.md'ye yeni 10. kural (rapor yalnızca dosyaya, terminale en fazla 8 satır) ve üyelerin onayladığı üç karar eklendi. Kullanıcının koyduğu `kanit/ortam.png` dosyası (`dogrula.sh --tam` ekran görüntüsü, ❌ yok) Adım 1'in eksiğini kapattı. Bunlar `e43704d` ile commit edildi. `yonerge/` altında ders slaytı yok, yalnızca `Proje-Odevi.pdf` var. Yönergede de H1 eşik tablosu ve Tuzak Köşesi tabloları yok. Bu yüzden H1 eşikleri genel kabul gören değerlerle yazıldı ve **"ders slaytıyla karşılaştırılacak"** diye işaretlendi.
1. **Z0 taslak** `rapor-parcalari/mimari.md` dosyasına yazıldı: mermaid ve metin şema, bileşen-sürüm tablosu, garanti tablosu (bilinen hücreler dolu, kalanlar "?"), kitin sadeleştirmeleri. Sürümler canlı sistemden okundu.
2. **Toplu veri üretildi ve iskelet çalıştırıldı.** Üretici 14 günlük JSONL'yi S3'e yazdı. `is/toplu_is.py` olduğu gibi bir kez çalıştı; çıktısı `kanit/adim02-toplu-is-iskelet.txt` dosyasında.
3. **Z2:** JSON ile üç kodekli Parquet karşılaştırıldı (boyut, yazma süresi, aynı sorgunun süresi). Kodek okuma süresi ayrıca sıra döndürülerek ölçüldü. Kodek kararı Üye A'ya soruldu: **zstd**.
4. **Z4:** iskeletin 112 küçük dosyası birleştirildi. Dört dizin düzeni (iskelet, birleşik `tarih=`, bölümsüz, `tarih=/saat=`) dosya sayısı, sorgu süresi ve listeleme süresiyle karşılaştırıldı. Düzen kararı Üye C'ye soruldu: **`tarih=/` gün başına 1 dosya**.
5. **Z10:** 3.000.000 satırda alan alan eksik, null, boş ve tip hatası, bayt bayt ve tam kayıt tekrarı, olay başına bayt sayıldı.
6. **Z3:** beş aday anahtarın dengesi ölçüldü. ip için dört tuzlama çeşidi önce/sonra ölçüldü. Tekrar ayıklamanın saatlik sayıma ve yol başına hataya etkisi sayıldı. Bölüm anahtarı Üye A'ya soruldu: **`ip+yol_norm`**. Ağ bölünmesi kararı da Üye A'ya soruldu: **alım C, sunum A**.
7. **Z3 yazılı kısım** (çoğaltma, C/A, PACELC) yazıldı. Kitteki çoğaltma ayarları canlı sistemden okundu (`kanit/adim02-cogaltma-kit.txt`).
8. **Z1 güncellendi** (`analiz/adim02_olcek.py` → `kanit/olcek-hesabi-v2.txt`): Parquet oranı, tepe/ortalama ayrımı, H1 eşikleriyle karar, ilk tıkanan bileşen, 10× ve 100×.
9. Kararlar CLAUDE.md'ye eklendi (Adım 2 kararları 4–7).

### 2. Toplu veri ve iskelet

```
$ docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 3000000 --gun 14
  s3://ham/boyut/log/ip_bilgisi.csv  (2000 satır · boyut tablosu)
  s3://ham/log/tarih=2026-11-25/parca-99af1347.jsonl  (214.285 olay)
  …  (her gün 214.285 olay; son gün 214.295)
  s3://ham/log/tarih=2026-12-08/parca-59753b3e.jsonl  (214.295 olay)
✓ toplam 3.000.000 satır S3'e yazıldı (içinde 5.942 tekrar) · grup B231210372
[duvar saati: 34.85 s · çıkış kodu 0]
```

| Ne | Değer | Kaynak |
|---|---|---|
| Üretim süresi | 34,85 s (tek çalıştırma; ana makineden `docker compose exec` dahil) | `kanit/adim02-uretici-toplu.txt` |
| Dosya sayısı | 14 (`tarih=2026-11-25` … `2026-12-08`, gün başına 1 nesne) | `kanit/adim02-s3-ham.txt` |
| Toplam boyut | 540.158.510 bayt (540,16 MB); dosya başına ortalama 38,583 MB (en küçük 38.578.422, en büyük 38.589.551 bayt) | aynı |
| Boyut tablosu | `s3://ham/boyut/log/ip_bilgisi.csv`, 43.223 bayt | aynı |

Üretici sayısı tekrarları da içeriyor (3.000.000 satırın 5.942'si tekrar). Adım 1'deki akış kipinde ise "gönderilen" sayısına tekrarlar girmiyordu.

**İskelet (`is/toplu_is.py`, olduğu gibi):** çıkış kodu 0, duvar saati 34,07 s. İşin kendi yazdığı süreler (tek çalıştırma, ısınmasız; karşılaştırmada kullanılmadı): ham okuma ve sayma 3.000.000 satır 4,8 s; Parquet yazma 12,5 s; sorgu 0,62 s. Delta tablosunda 1 sürüm var (0, WRITE). Çıktı `s3://islenmis/log/` ve `s3://tablolar/log/` altında **112 Parquet dosyası**, 54.867.857 bayt, ortalama 0,490 MB. Her `tarih=` klasöründe 8 dosya var. Sebep: `dropDuplicates()` veriyi 8 shuffle bölümüne dağıtıyor, her görev 14 günün hepsine birer dosya yazıyor (8 × 14 = 112). İskelet stderr'e 52 kez `MemoryManager: Total allocation exceeds 95.00% … of heap memory` ve 16 kez `RowBasedKeyValueBatch … spill` uyarısı yazdı (bkz. Sorunlar).

### 3. Z2 — dosya biçimi

Aynı 3.000.000 satır (kirli satırlar ve tekrarlar dahil; içerik aynı kalsın diye temizlik yapılmadı) JSON'dan elle verilen şemayla okundu. Üç kodekle `s3://islenmis/deney/z2/<kodek>/tarih=…/` altına gün başına 1 dosya olarak yazıldı (`is/adim02_z2_bicim.py`).

| Biçim | Boyut (bayt) | Parquet ÷ JSON | Yazma süresi, ort. (3 tekrar) |
|---|---|---|---|
| JSON (ham, 14 dosya) | 540.158.510 | 1 | — |
| Parquet snappy (14 dosya) | 48.852.647 | 0,0904 (JSON'un 11,06'da biri) | 4,68 s (4,68 · 4,64 · 4,72) |
| Parquet **zstd** (14 dosya) | **40.683.645** | **0,0753** (13,28'de biri) | 4,87 s (4,84 · 4,57 · 5,19) |
| Parquet gzip (14 dosya) | 40.908.672 | 0,0757 (13,20'de biri) | 5,06 s (5,19 · 4,98 · 5,00) |

Yazma süresine JSON'u okuma ve ayrıştırma da dahil; kodek farkı bunun üzerine eklenen kısım.

**Aynı sorgu** — "5xx olaylarını `yol_norm`'a göre say, çoktan aza" (`collect`):

| Okunan | Ort. (s) | Tekrarlar (s) | JSON şemalıya göre |
|---|---|---|---|
| JSON (şemalı) | 1,010 | 1,018 · 1,031 · 0,983 | ×1,00 |
| JSON (şema çıkarımlı; iskeletteki gibi) | 2,131 | 2,303 · 2,078 · 2,011 | ×0,47 (çıkarım bütün veriyi bir kez fazladan okuyor) |
| Parquet snappy | 0,310 | 0,303 · 0,303 · 0,323 | ×3,26 |
| Parquet zstd | 0,269 | 0,267 · 0,258 · 0,282 | ×3,75 |
| Parquet gzip | 0,249 | 0,250 · 0,270 · 0,227 | ×4,06 |

Beş okumanın sonucu birebir aynı (14 grup; toplam 200.700 5xx). Bu ilk ölçümde kodekler hep aynı sırayla ölçüldü (snappy önce) ve aralarındaki fark yaklaşık 60 ms'ydi. Sıra etkisini ayırmak için kodek okuma süresi ayrıca ölçüldü (`is/adim02_z2_kodek_okuma.py`): önce üç kodek birer kez ısındı, sonra 3 tur yapıldı ve her turda sıra döndürüldü.

| Kodek | S1: 5xx/yol_norm (2 sütun) ort. ± std | S2: 8 sütunu okuyan toplama ort. ± std |
|---|---|---|
| snappy | 0,302 ± 0,051 s | 0,439 ± 0,093 s |
| zstd | 0,297 ± 0,048 s | 0,471 ± 0,101 s |
| gzip | 0,283 ± 0,043 s | 0,443 ± 0,032 s |

Sıra döndürülünce kodekler arasındaki okuma farkı standart sapmanın içinde kalıyor; **bu veri boyutunda okuma hızı kodeği ayırt etmiyor**. S2'de betik "üç kodekte sonuç aynı mı? HAYIR" yazdı. Ayrı bir denetimle (`kanit/adim02-z2-kodek-s2-dogrulama.txt`) farkın yalnızca `sum(sure_ms)` ondalık toplamının son basamaklarında olduğu görüldü: 197041076,79999965 / 197041076,80000058 / 197041076,80000147. Decimal toplam üçünde de 197041076,8 ve öteki 8 değer birebir aynı. Fark kayan noktalı toplama sırasından geliyor; veri aynı.

**Pushdown (explain, `kanit/adim02-explain-z2.txt`):** iki planda da `PushedFilters: [IsNotNull(durum), GreaterThanOrEqual(durum,500)]` ve `ReadSchema: struct<yol:string,durum:bigint>` var. Spark 3.5 JSON kaynağında da filtreyi ve sütun budamasını planda gösteriyor. Ama JSON taraması `Batched: false`: her satırın bütün baytlarını S3'ten okuyup ayrıştırmak zorunda, yani 540 MB'ın tamamı okunuyor. Parquet taraması `Batched: true`: yalnızca `yol` ve `durum` sütun parçalarını vektörel okuyor. Hız farkı budan geliyor. Planlarda iki Exchange var: `hashpartitioning(yol_norm, 8)` groupBy için, `rangepartitioning(count DESC, 8)` orderBy için. Ayrıntılı yorum Adım 8'deki `explain-1.txt` ile yapılacak.

### 4. Z4 — nesne deposu ve dosya düzeni

Kaynak iskeletin çıktısı (2.994.058 satır, temizlenmiş). Aynı satırlar dört düzende yazıldı (`is/adim02_z4_dosya.py`). Sorgu süreleri 1 ısınma + 3 tekrarın ortalaması. Q1 bütün günleri, Q2 son 3 günü (`tarih >= 2026-12-06`) okuyor; ikisi de 5xx'i `yol_norm`'a göre sayıyor. Dört düzende sonuçlar aynı: Q1 toplam 200.267, Q2 42.217.

| Düzen | Dosya | Ort. dosya | Toplam bayt | Yazma ort. | Q1 ort. | Q2 ort. | S3 listeleme ort. |
|---|---|---|---|---|---|---|---|
| A iskelet: `tarih=/`, 8 dosya/gün | 112 | 0,490 MB | 54.867.857 | (iskelet) | 0,409 s | 0,154 s | 23,4 ms (113 nesne) |
| **B birleşik: `tarih=/`, 1 dosya/gün** | **14** | **3,282 MB** | **45.941.337** | 2,90 s | **0,221 s** | **0,119 s** | 12,6 ms (15 nesne) |
| C bölümsüz, 8 dosya | 8 | 6,364 MB | 50.908.954 | 3,27 s | 0,209 s | 0,214 s | 6,7 ms (9 nesne) |
| D `tarih=/saat=/`, 1 dosya/klasör | 336 | 0,180 MB | 60.336.606 | 11,42 s | 0,854 s | 0,389 s | 264,9 ms (337 nesne) |

- **Birleştirme (A → B):** dosya sayısı 112'den 14'e indi. Toplam boyut %16,27 küçüldü (daha büyük dosyada sözlük ve sıkıştırma daha verimli). Q1 0,409 s'den 0,221 s'ye indi (×1,85), Q2 0,154 s'den 0,119 s'ye (×1,29). Birleştirme işi 1 ısınma + 3 tekrarda ortalama 2,90 s sürdü (`repartition("tarih")` → `partitionBy("tarih")`).
- **Bölüm budaması (B ve C):** son 3 gün sorgusu B'de 0,119 s, C'de 0,214 s (×1,80). C'de tarih filtresi bütün dosyaları okuyor. Bütün günler sorgusunda C ile B aynı düzeyde (0,209 s ile 0,221 s).
- **Fazla ince bölüm (D):** 336 dosya, ortalama 0,180 MB. Q1 B'ye göre 3,86 kat yavaş. Listeleme B'ye göre 21 kat uzun. Toplam bayt da en büyük (60,34 MB): küçük dosyada her dosyanın kendi üst verisi ve sözlüğü var.
- Listeleme ölçümü SeaweedFS'e özgü ve nesne sayısıyla doğrusal değil: aynı 15 nesneli düzenler 2,1 ms (`deney/z2/snappy`) ile 12,6 ms (`deney/z4/birlesik`) arasında çıktı. Bu yüzden listeleme maliyeti için asıl ölçüt dosya sayısı.

**Önerilen ve onaylanan düzen (Üye C):** `s3://ham/log/tarih=YYYY-MM-DD/` (kitin üreticisi böyle yazıyor) ve `s3://islenmis/log/tarih=YYYY-MM-DD/`, gün başına tek dosya (yazmadan önce `repartition("tarih")`), zstd. Gerekçeler:
- İki toplu soru gün ve saat üzerinden soruluyor; geçmişe dönük sorgular tarih aralığıyla filtreleniyor ve budama ölçüldü (×1,80).
- Saklama 365 gün: süresi dolan gün tek bir önek silinerek atılır (`tarih=…/`). Bölümsüz düzende dosyaları yeniden yazmak gerekirdi.
- `saat=` alt bölümü dosyaları küçültüyor ve ölçülen bütün sürelerde kaybettiriyor.
- `ip` ya da `yol` sütununa göre bölümlemek: 2.000 IP ve 1.011 farklı yol binlerce küçük klasör demek. Çarpıklık yüzünden klasörler de çok dengesiz olur (en sık IP %27,81).
- Gerçek ölçekte gün başına tek dosya fazla büyük olur: 1× ölçekte günlük Parquet zstd 29,13 GB (hesap, Z1). Üretimde "gün başına sabit sayıda ve hedef boyutta dosya" kuralı uygulanır; hedef boyut ? (ders H4 ile karşılaştırılacak).

**Nesne deposunun HDFS'e göre bedeli (bizim sistemimizde):**
- *Listeleme maliyeti.* S3'te klasör yok, yalnızca önek var. Spark her sorguda önekteki nesneleri listeliyor ve her dosya için ayrı GET istekleri atıyor (alt bilgi + sütun parçaları). HDFS'te bu bilgi NameNode belleğinde duruyor. Ölçtüğümüz: dosya sayısı arttıkça listeleme ve sorgu uzuyor (D: 336 dosya, listeleme 264,9 ms, Q1 0,854 s). İskelet düzeni bir yılda 365 × 8 = 2.920 dosya üretir (hesap), birleşik düzen 365.
- *Atomik rename yok.* Spark'ın dosya yazıcısı çıktıyı geçici bir dizine yazıp sonunda yeniden adlandırarak "yayımlar". HDFS'te bu rename atomik ve ucuz. S3'te rename, dosya dosya kopyala + sil demek: hem atomik değil hem de veri boyutuyla orantılı. Kitte S3A'nın rename'siz commit ayarları (magic/directory committer) yok (`spark-defaults.conf` denetlendi).
- *Yarım kalan çıktının tehlikesi.* İskelet `mode("overwrite")` ile yazıyor. Bu kipte önce hedefteki eski veri siliniyor, sonra yeni dosyalar yazılıyor. İş yarıda kalırsa eski veri gitmiş, yeni veri yarım olur. Spark ile okurken `_SUCCESS` işaretine bakılmadığı için yarım klasör "geçerli tablo" gibi okunur ve sayımlar sessizce eksik çıkar. Bu, Delta tablosunun (Z7) atomik commit'iyle önlenir; yarıda kesme deneyi Adım 10'da yapılacak.

### 5. Z10 — kirli veri (toplu veride)

`analiz/adim02_kirli_veri.py`: her satır ham bayt olarak okundu ve `json.loads` ile çözüldü. 3.000.000 satırın hepsi çözüldü, beklenmeyen (fazladan) alan yok.

| Alan | Eksik (anahtar yok) | null | Boş metin | Tip hatası | Toplam | Oran |
|---|---|---|---|---|---|---|
| `olay_zamani` | 0 | 0 | 0 | 0 | 0 | %0,0000 |
| `ip` | 430 | 442 | 0 | 0 | 872 | %0,0291 |
| `yontem` | 444 | 374 | 0 | 0 | 818 | %0,0273 |
| `yol` | 451 | 438 | 0 | 0 | 889 | %0,0296 |
| `durum` | 460 | 468 | 0 | 0 | 928 | %0,0309 |
| `bayt` | 419 | 456 | 0 | 0 | 875 | %0,0292 |
| `sure_ms` | 418 | 458 | 0 | 0 | 876 | %0,0292 |
| `ajan` | 465 | 426 | 0 | 0 | 891 | %0,0297 |
| **En az bir alanı kirli satır** | | | | | **6.149** | **%0,2050** |

Alan toplamları (6.149) kirli satır sayısına eşit, yani her kirli satırda tek bir alan bozuk. `olay_zamani` hiç bozulmamış; bu yüzden iskeletin `dropna(subset=["olay_zamani"])` adımı hiçbir satır atmadı.

| Tekrar | Değer |
|---|---|
| Bayt bayt aynı fazladan satır | 5.942 (%0,1981) |
| Tam kayıt (bütün alanlar, anahtar sırasından bağımsız) aynı fazladan satır | 5.942 (bayt bayt sayımla aynı) |
| Tekrar eden olay (grup) / en çok kopya | 5.942 / 2 |
| Kopyası hemen bir önceki satır olan | 5.942 (hepsi ardışık) |
| Kirli olup tekrar eden | 15 |
| Benzersiz olay | 2.994.058 |
| `(olay_zamani, ip, yol, yontem)` dörtlüsü aynı ama başka alanı farklı satır | 12 (dörtlü anahtarla ayıklasaydık 12 gerçek olay silinirdi) |

**Olay başına bayt:** satır başına (satır sonu hariç) ortalama **179,05 B** (medyan 180, en küçük 138, en büyük 200; n = 3.000.000). Nesne baytı ÷ satır (satır sonu dahil) 180,05 B. Adım 1'deki 179,04 B (Kafka mesaj değeri, n = 3.008) ile fark +0,01 B (%+0,01). Z1 için toplu verideki 179,05 B kullanıldı.

### 6. Z3 — bölümleme

Veri: temizlenmemiş 3.000.000 satır (`deney/z2/snappy`). Bölüm numarası Spark'ın hash bölümlemesiyle aynı ifadeyle hesaplandı: `pmod(hash(anahtar), 8)`. Alt sınır sütunu: tek bir anahtarın payı p ise, hangi hash kullanılırsa kullanılsın o anahtarın bölümü en az p × 8 kat ortalama yük taşır.

| Aday | Farklı anahtar | En büyük anahtar | Payı | Alt sınır | 8 bölüm (satır) | En dolu ÷ ort. | En boş ÷ ort. |
|---|---|---|---|---|---|---|---|
| `ip` | 2.001 (null dahil) | 10.100.56.112 | %27,81 | 2,225 | 218.514 · 284.403 · 264.260 · 945.579 · 263.536 · 187.823 · 546.216 · 289.669 | **2,522** | 0,501 |
| `yol` | 1.012 (null dahil) | `/` | %5,15 | 0,412 | 176.792 · 468.972 · 309.992 · 605.215 · 312.293 · 622.678 · 175.555 · 328.503 | 1,660 | 0,468 |
| `yol_norm` | 14 (null dahil) | `/urun/{id}` | %38,46 | 3,077 | 0 · 1.461.405 · 154.019 · 615.606 · 153.696 · 461.619 · 0 · 153.655 | 3,897 | 0,000 |
| `tarih` | 14 | 2026-12-08 | %7,14 | 0,571 | 642.855 · 642.855 · 0 · 0 · 214.285 · 857.150 · 428.570 · 214.285 | 2,286 | 0,000 |
| **`ip+yol_norm`** | 25.654 | 10.100.56.112 + `/urun/{id}` | %10,70 | 0,856 | 491.711 · 251.206 · 322.483 · 296.527 · 405.188 · 368.548 · 547.323 · 317.014 | **1,460** | 0,670 |

Okuma notları:
- `yol` adayında en büyük pay yalnızca %5,15, ama 1,660 çıkıyor. Sebep: 11 sabit yolun her biri yaklaşık %5,1 ve bu az sayıdaki ağır anahtar 8 bölüme hash ile eşit düşmüyor. Sorun tek bir sıcak anahtar değil, ağır anahtarın az olması.
- `tarih` ve `yol_norm` adaylarında 14 anahtar var ve iki bölüm tamamen boş kalıyor.
- En sık 5 IP: %27,81 · %11,30 · %6,71 · %4,59 · %3,43, toplam %53,84. Adım 1'deki 60 sn'lik örnekte de aynı 5 IP aynı sıradaydı (%28,26 · %11,44 …).

**Sıcak nokta çözümü (ip için tuzlama), önce/sonra.** Tuz kayıttan deterministik üretiliyor: `pmod(hash(bütün alanlar), 8)`. Böylece aynı kaydın iki kopyası aynı tuza gidiyor ve iş yeniden çalışınca dağılım değişmiyor. Sıcak IP eşiği: payı 1/(2×8) = %6,25'ten büyük olanlar. Bu eşikle 3 IP seçildi: 10.100.56.112, 10.155.203.14, 10.59.12.90.

| Çeşit | 8 bölüm | En dolu ÷ ort. | En boş ÷ ort. |
|---|---|---|---|
| Önce: `ip` | (yukarıda) | 2,522 | 0,501 |
| (a) bütün IP'ler, `hash(ip, tuz 0–7)` | 388.326 · 263.247 · 270.223 · 446.055 · 385.530 · 378.955 · 511.874 · 355.790 | 1,365 | 0,702 |
| (b) yalnız sıcak IP'ler, `hash(ip, tuz 0–7)` | 440.694 · 246.469 · 325.849 · 468.177 · 361.658 · 470.157 · 409.021 · 277.975 | 1,254 | 0,657 |
| (c) yalnız sıcak IP'ler, bölüm = `(hash(ip) + tuz) mod 8` | 389.712 · 456.515 · 234.952 · 282.771 · 435.546 · 359.801 · 378.923 · 461.780 | **1,231** | 0,627 |
| (d) yalnız sıcak IP'ler, `hash(ip, tuz 0–63)` | 337.319 · 381.421 · 349.099 · 436.071 · 402.134 · 498.128 · 332.781 · 263.047 | 1,328 | 0,701 |

- (a) ve (b) 1'e inmiyor, çünkü bir IP'nin 8 alt anahtarı hash'le yine çakışıyor. Örneğin 10.59.12.90'ın 8 alt anahtarı yalnızca 5 farklı bölüme düştü.
- (c) alt anahtarları kesin olarak 8 ayrı bölüme yayıyor. Ölçülen en iyi sonuç bu, ama özel bir bölümleyici gerektiriyor.
- Tuzlu iki aşamalı IP sayımı (önce `(ip, tuz)`, sonra `ip`) doğrudan sayımla aynı sonucu verdi (null-güvenli join; 2.001 grup). İlk denetim "2 IP farklı" demişti; sebebi null IP grubunun eşittir-join'de eşleşmemesiydi.

**Tekrarların sonuca etkisi** (onaylı karar: tam kayıt üzerinden `dropDuplicates()`; 3.000.000 → 2.994.058, atılan 5.942 = %0,1981):

| Sonuç | Ayıklamadan önce → sonra | En büyük mutlak fark | En büyük göreli fark | İlk 10 sırası değişti mi? |
|---|---|---|---|---|
| Günün saati (TR, 24 kova) istek sayısı | 3.000.000 → 2.994.058 | saat 19: 239.232 → 238.752 (−480; %0,201) | saat 04: 36.732 → 36.649 (−83; %0,226) | hayır |
| Saatlik istek (tarih × saat, 336 kova) | aynı | 2026-11-25 18: 15.955 → 15.912 (−43; %0,270) | 2026-12-07 03: 1.373 → 1.366 (−7; %0,510) | **evet** |
| `yol_norm` başına 5xx | 200.700 → 200.267 | `/urun/{id}`: 77.345 → 77.198 (−147; %0,190) | `/yardim`: 10.380 → 10.350 (−30; %0,289) | **evet**: 3 yolun yeri değişti |
| `yol_norm` başına 4xx+5xx | 374.631 → 373.856 | `/urun/{id}`: 144.149 → 143.867 (−282; %0,196) | `/urunler`: 19.239 → 19.192 (−47; %0,244) | **evet**: 2 yolun yeri değişti |
| Genel 5xx oranı | %6,6921 → %6,6909 | | +0,0012 yüzde puan | — |

5xx sıralamasında önce 5.–7. sırada `/` (10.297), `/api/arama` (10.297) ve `/odeme` (10.291) vardı. Ayıklamadan sonra sıra `/api/arama` (10.276), `/odeme` (10.275), `/` (10.274) oldu. Bu yolların arasındaki fark en fazla 6 olay; yol başına atılan tekrar ise 16–30. **Tekrarlar toplamları yalnızca %0,2–0,5 şişiriyor ama birbirine yakın yolların sırasını değiştirmeye yetiyor.** "En çok hata üreten yollar" sorusu bu yüzden ayıklanmış veriyle cevaplanmalı. Oranlar (5xx oranı) neredeyse değişmiyor, çünkü tekrarlar her durum koduna orantılı dağılıyor.

**Yol normalleştirme ve ham yol düzeyi (onaylı karar 2).** 1.011 farklı ham yol (+ null) 13 `yol_norm`'a (+ null) iniyor. `/urun/{id}` (500 ham yol) trafiğin %38,46'sı; `/api/stok/{id}` 500 ham yol, 153.310 istek. Öteki 11 yolun her birinde 153.130–154.533 istek var. 5xx oranı bütün `yol_norm`'larda %6,58–%6,77 arasında. Ham yol düzeyinde belirgin aykırı tek yol görünmüyor: `/urun/{id}` içinde yol başına 5xx ortalama 154,7, en çok 195; `/api/stok/{id}` içinde ortalama 20,5, en çok 38. Oran bazında bakış (5xx ÷ istek) ve zamana göre bakış Adım 8'de yapılacak.

**İskelet denetimi.** İskeletin 6. adımı "en büyük anahtarın payı: %6.0" yazdı. Ancak pay son 3 günden (178.848), payda bütün tablodan (2.994.058) alınıyor: 178.848 / 2.994.058 = %5,97. Aynı filtreyle doğru pay 178.848 / 641.613 = **%27,87**. İskelet sıcak noktayı olduğundan 4,7 kat küçük gösteriyor; Adım 8'de düzeltilecek.

### 7. Z3 — çoğaltma, ağ bölünmesi, PACELC

Kitteki değerler canlı sistemden okundu (`kanit/adim02-cogaltma-kit.txt`). "Üretimde" sütunu öneridir; sınıflandırmalar genel bilgidir ve **ders slaytıyla karşılaştırılacak**.

| Bileşen | Kitte (kanıt) | Üretimde olması gereken | Gerekçe |
|---|---|---|---|
| Kafka 4.0.0 | 1 broker, 1 KRaft oylayıcısı; `web-loglari` 3 bölüm RF=1 (Isr: 1); `min.insync.replicas=1`, `default.replication.factor=1`, `unclean.leader.election.enable=false` | ≥3 broker (ayrı raf/AZ), 3 KRaft denetleyici, RF=3, `min.insync.replicas=2`, `acks=all` (üretici zaten böyle), unclean seçim kapalı | Bir broker ölünce yazma 2 ISR ile sürer, onaylanmış olay kaybolmaz. Bedeli: tepe yükte broker yazması RF=3 ile 53,72 MB/s (hesap, Z1). |
| S3 (SeaweedFS 4.48) | 1 veri merkezi, 1 raf, 1 veri düğümü; `ham`, `islenmis`, `tablolar` koleksiyonlarında `replication=000` (tek kopya) | Bulut S3 (sağlayıcı birden çok bölgede çoğaltır) ya da ≥3 düğümlü SeaweedFS (çoğaltma ya da silme kodlaması) | Ham veri 365 gün saklanıyor; tek diskte bir disk arızası bir yıllık ham veriyi götürür. |
| Elasticsearch 8.15.3 | tek düğüm (`cdfhilmrstw`, master), `discovery.type=single-node`, güvenlik kapalı, henüz indeks yok | 3 master-eligible düğüm (çoğunluk seçimi için tek sayı), birincil + ≥1 replika, güvenlik açık | Tek düğümde replika atanamaz; düğüm düşerse arama ve uyarı panosu kapanır. |

**Ağ bölünmesinde C mi A mı — karar (Üye A): alım C, sunum A.**
- **Kafka → C.** `acks=all` + `min.insync.replicas=2` ile bölünmede liderin tarafında yeterli ISR kalmazsa yazma reddedilir. Üretici tamponlar ve yeniden dener. Kart "%1 kayıp" sınırı veriyor ama ham veri 365 gün saklanıyor; sessiz kayıp yerine "bekle ve yeniden dene" seçildi. Zaman aşımına kadar dönmeyen olaylar kaybolur ve %1 sınırına sayılır; süre Z11 Kafka durdurma deneyinde (Üye C) ölçülecek.
- **S3 → C.** Kitte tek kopya olduğu için bölünme senaryosu yok. Üretimde nesne deposu yazmayı ancak çoğaltma tamamlanınca onaylamalı; toplu iş bölünmede beklemeli ve yeniden denemeli.
- **Elasticsearch ve sunum → A.** Kümede master seçimi çoğunluk ister; azınlık tarafında yazma reddedilir, okuma devam edebilir. Uyarı panosu bölünmede kapanmasın diye son bilinen sonucu "bayat (son güncelleme: …)" işaretiyle göstermeye devam eder. Gerekçe: kartta 600 s uyarı sınırı var; kapalı bir pano uyarıyı tamamen kaçırır.
- **PACELC (sınıflandırma ders slaytıyla karşılaştırılacak):** Kafka `acks=all` → PC/EC (bölünmede tutarlılık; normalde de onay bütün ISR'leri bekler, yani gecikmeyle ödenir). S3 → PC/EC. Elasticsearch, sunum açısından → PA/EL (arama yakın gerçek zamanlı, varsayılan yenileme 1 s). **Sistemin bütünü: alım hattı PC/EC, sunum PA/EL.**

### 8. Z1 — ölçek ve eşik kararı (Üye C) — `kanit/olcek-hesabi-v2.txt`

Girdiler: ortalama 25.000 olay/s, tepe ×4, 365 gün (kart); 179,05 B/olay (toplu, n = 3.000.000); Parquet ÷ JSON 0,0904 / 0,0753 / 0,0757 (Z2). Onaylı karar: Kafka ve akış tepeye, depolama ortalamaya göre planlanır.

| Ölçek | Tepe olay/s | Tepe MB/s (JSON) | Tepe Mbit/s | RF=3 broker yazma MB/s |
|---|---|---|---|---|
| 1× (kart) | 100.000 | 17,91 | 143,2 | 53,72 |
| 10× | 1.000.000 | 179,05 | 1.432,4 | 537,15 |
| 100× | 10.000.000 | 1.790,50 | 14.324,0 | 5.371,50 |

| Ölçek | Günlük JSON GB | Günlük Parquet GB (snappy / **zstd** / gzip) | 365 gün JSON TB | 365 gün Parquet TB (snappy / **zstd** / gzip) | zstd × 3 kopya TB |
|---|---|---|---|---|---|
| 1× | 386,75 | 34,98 / **29,13** / 29,29 | 141,16 | 12,77 / **10,63** / 10,69 | 31,90 |
| 10× | 3.867,48 | 349,78 / **291,29** / 292,90 | 1.411,63 | 127,67 / **106,32** / 106,91 | 318,96 |
| 100× | 38.674,80 | 3.497,80 / **2.912,91** / 2.929,02 | 14.116,30 | 1.276,70 / **1.063,21** / 1.069,09 | 3.189,63 |

Doğrusal kaba ölçekleme (ölçüm değil, ölçümden türetilmiş tahmin): Z2 sorgusu 3.000.000 satırda Parquet zstd ile 0,269 s sürdü. Süre satır sayısıyla doğrusal varsayılırsa bu makinede 1× ölçekte 1 günlük veri yaklaşık 194 s, 365 günlük veri yaklaşık 19,6 saat sürer; JSON'da 727 s ve 73,7 saat. Disk, bellek ve ağ sınırları doğrusallığı bozacağı için gerçek süre daha uzun olabilir.

**H1 eşik tablosu.** Ders slaytı elimizde olmadığı için genel kabul gören kaba eşikler kullanıldı; **ders slaytıyla karşılaştırılacak**. Ağ birimleri dönüşümdür: 1 Gbit/s = 125 MB/s.

| Ölçüt | Tek makine yeter (genel kaba eşik) | Dağıtık gerekir | Bizim değer (1×) | Sonuç |
|---|---|---|---|---|
| Veri hacmi | çalışma kümesi bir sunucunun belleğine (onlarca–yüzlerce GB) ya da disklerine (birkaç–onlarca TB) sığar | sığmaz ya da tek kopyada tutmak kabul edilemez | 365 gün: JSON 141,16 TB; Parquet zstd 10,63 TB; 3 kopya 31,90 TB | **dağıtık** (nesne deposu) |
| Giriş hızı | tek ağ kartının altında (1 GbE = 125 MB/s; 10 GbE = 1,25 GB/s) | kartı aşar | tepe 17,91 MB/s (143,2 Mbit/s); RF=3 broker yazma 53,72 MB/s | tek makineye sığar |
| İşlem süresi | iş, istenen sürede tek makinede biter | bitmez | 365 günlük basit sorgu ~19,6 saat (doğrusal tahmin, bu dizüstünde) | yıllık analiz için **dağıtık** |
| Hata toleransı | makinenin durması kabul edilebilir | kabul edilemez | 600 s uyarı sınırı, 365 gün saklama | **dağıtık** (çoğaltma) |

**Karar (Üye C): dağıtık.** 1× ölçekte giriş hızı tek makineye sığıyor. Ama 365 günlük saklama (Parquet'te bile 10,63 TB tek kopya), yıllık sorgu süresi ve hata toleransı tek makineyi dışarıda bırakıyor.

**İlk tıkanan bileşen.**
- *Kapasite açısından:* depolama. 365 gün ham JSON 141,16 TB; ham katman JSON olarak tutulursa ilk dolan yer `s3://ham`.
- *Hız açısından* (hipotez, Adım 14 tepe yük deneyinde ölçülecek): ham olaylar Elasticsearch'e indekslenirse tepe yükte 100.000 belge/s tek düğümü ilk zorlayacak bileşen olur; bu yüzden ES'e yalnızca toplulaştırılmış sonuç yazmak düşünülüyor (Z6). Kafka tarafında ip anahtarlı en sıcak bölüm (en dolu ÷ ort. 2,522) tek tüketiciye 2,5 kat yük bindirir; `ip+yol_norm` kararı bunu 1,460'a indiriyor.
- *Kitte yan gözlem:* toplu üretici 3.000.000 olayı 34,85 s'de yazdı (3.000.000 / 34,85 ≈ 86.083 olay/s, hesap). Tepe yük deneyinde hızın kendisi üretici tarafında sınır olabilir; deney tasarımında dikkate alınacak.

**10× ve 100× ölçekte mimari nasıl değişir?**
- **10×:** tepe 1.432 Mbit/s, 1 GbE kartı aşıyor; tek makinenin ağı ilk tıkanır. Kafka'da birden çok broker ve daha çok bölüm gerekir (RF=3 ile 537 MB/s yazma). Yıllık Parquet 106 TB (zstd) nesne deposunda; Spark kümesi (1 günlük veri bu makinede ~1.937 s, doğrusal tahmin). Elasticsearch'e yalnızca özet yazılır.
- **100×:** tepe 14,3 Gbit/s, 10 GbE'yi de aşıyor; RF=3 broker yazması 5,37 GB/s, onlarca broker demek. Yıllık Parquet 1,06 PB. Tarih önekiyle yaşam döngüsü kuralları (365 gün sonra silme, soğuk depolama sınıfı) ve ham katmanı sıkıştırarak tutma gerekir (ölçülmedi). Bölüm sayısı arttıkça `ip+yol_norm`'un %10,70'lik en büyük anahtarı darboğaz olur (alt sınır 0,107 × bölüm sayısı; 16 bölümde 1,71); o ölçekte tuzlama (çeşit c) gerekir.

## Sorumlu üye

- **Üye A:** Z2 (kodek kararı: zstd), Z3 (aday anahtarlar, tuzlama, tekrar etkisi; bölüm anahtarı kararı: `ip+yol_norm`; C/A kararı), Z10 (kirli veri sayımı, olay başına bayt).
- **Üye C:** Z1'in kalanı (Parquet oranı, H1 eşik kararı, ilk tıkanan bileşen, 10×/100×), Z4 (dizin düzeni kararı: `tarih=/` gün başına 1 dosya; küçük dosya birleştirme; HDFS'e göre bedel).
- **Ortak:** Z0 taslağı (`rapor-parcalari/mimari.md`; üç üyenin onayı bekleniyor), CLAUDE.md güncellemesi.

## Çalıştırılan komutlar

```bash
# Hazırlık
python3 (csv) → kanit/olcumler.csv'ye makine sütunu;  git commit e43704d
pip3 install --target <geçici>/pylib pypdf   # yönerge metnini okumak için (depoya girmez)
docker compose exec -T araclar python - (boto3: kovaları listele)        # ham/log boştu
# Toplu veri ve iskelet
docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 3000000 --gun 14   # süre: python3 perf_counter
docker compose exec -T araclar python analiz/adim02_s3_envanter.py ham/log/ ham/boyut/log/ --kaydet … --listeleme
docker compose exec -T spark spark-submit is/toplu_is.py --sablon log > kanit/adim02-toplu-is-iskelet.txt
docker compose exec -T araclar python analiz/adim02_s3_envanter.py islenmis/log/ tablolar/log/ --kaydet … --listeleme
# Z10
docker compose exec -T araclar python analiz/adim02_kirli_veri.py > kanit/adim02-kirli-veri.txt
# Z2
docker compose exec -T spark spark-submit is/adim02_z2_bicim.py > kanit/adim02-z2-bicim.txt          # 1. deneme AssertionError (Sorunlar 1)
docker compose exec -T spark spark-submit is/adim02_z2_kodek_okuma.py > kanit/adim02-z2-kodek-okuma.txt   # 1. deneme TypeError (Sorunlar 2)
docker compose exec -T spark python3 - (pyspark) > kanit/adim02-z2-kodek-s2-dogrulama.txt
# Z4
docker compose exec -T spark spark-submit is/adim02_z4_dosya.py > kanit/adim02-z4-dosya.txt
docker compose exec -T araclar python analiz/adim02_s3_envanter.py islenmis/deney/z4/… islenmis/deney/z2/… --kaydet … --listeleme > kanit/adim02-s3-deney.txt
# Z3
docker compose exec -T spark spark-submit is/adim02_z3_bolumleme.py > kanit/adim02-z3-bolumleme.txt
docker compose exec -T spark spark-submit is/adim02_z3_tuzlama_ek.py > kanit/adim02-z3-tuzlama-ek.txt
docker compose exec -T kafka kafka-topics.sh --describe --topic web-loglari; kafka-configs.sh --describe --entity-type brokers --entity-name 1 --all
docker compose exec -T kafka kafka-metadata-quorum.sh describe --status
docker compose exec -T s3 wget -qO- http://127.0.0.1:9333/dir/status;  curl localhost:9200/_cat/nodes · _cluster/health · _cat/indices
#   → kanit/adim02-cogaltma-kit.txt
# Z1
python3 analiz/adim02_olcek.py > kanit/olcek-hesabi-v2.txt
# Rapordaki farklı değer sayıları (yontem 2, ajan 6, yol 1.011, durum 6, ip 2.000)
docker compose exec -T araclar python - (DuckDB count DISTINCT) > kanit/adim02-farkli-deger.txt
# Sürümler
docker compose exec -T araclar python -c "confluent_kafka.version(), libversion()";  docker compose exec -T spark ls /opt/ivy/jars /opt/spark/jars
```

Yeni dosyalar: `analiz/olcum.py` (ölçüm yardımcısı: CSV'ye satır ekler, 1 ısınma + N tekrar), `analiz/adim02_s3_envanter.py`, `analiz/adim02_kirli_veri.py`, `analiz/adim02_olcek.py`, `is/adim02_z2_bicim.py`, `is/adim02_z2_kodek_okuma.py`, `is/adim02_z4_dosya.py`, `is/adim02_z3_bolumleme.py`, `is/adim02_z3_tuzlama_ek.py`, `rapor-parcalari/mimari.md`. `is/toplu_is.py` değiştirilmedi.

## Ölçümler

Bütün sayılar `kanit/olcumler.csv` dosyasında (bu adımda 319 satır; makine `Mac-M2-16GB`). Ham çıktılar `kanit/adim02-*.txt` dosyalarında. Özet:

| Ne | Koşul | Değer |
|---|---|---|
| Toplu üretim süresi | `--toplu 3000000 --gun 14`, tek çalıştırma | 34,85 s |
| Ham JSON | 14 dosya | 540.158.510 B; dosya ort. 38,583 MB |
| İskelet çıktısı | `toplu_is.py` olduğu gibi | 112 Parquet, 54.867.857 B, ort. 0,490 MB; duvar saati 34,07 s |
| Parquet ÷ JSON | snappy / zstd / gzip | 0,0904 / 0,0753 / 0,0757 |
| Parquet yazma (ort.) | snappy / zstd / gzip | 4,68 / 4,87 / 5,06 s |
| Z2 sorgusu (ort.) | JSON şemalı / çıkarımlı / snappy / zstd / gzip | 1,010 / 2,131 / 0,310 / 0,269 / 0,249 s |
| Kodek okuma, sıra döndürmeli (ort.) | S1: snappy / zstd / gzip | 0,302 / 0,297 / 0,283 s |
| | S2: snappy / zstd / gzip | 0,439 / 0,471 / 0,443 s |
| Birleştirme | 112 → 14 dosya | Q1 0,409 → 0,221 s; Q2 0,154 → 0,119 s; boyut −%16,27 |
| `tarih=/saat=/` | 336 dosya | Q1 0,854 s; listeleme 264,9 ms |
| Kirli satır | 3.000.000 satır | 6.149 (%0,2050); alan başına 818–928 |
| Tekrar | tam kayıt | 5.942 (%0,1981); benzersiz 2.994.058 |
| Olay başına bayt | toplu, n = 3.000.000 | 179,05 B (Adım 1: 179,04) |
| En dolu ÷ ort. (8 bölüm) | ip / yol / yol_norm / tarih / ip+yol_norm | 2,522 / 1,660 / 3,897 / 2,286 / 1,460 |
| Tuzlama, en dolu ÷ ort. | (a) / (b) / (c) / (d) | 1,365 / 1,254 / 1,231 / 1,328 |
| Tekrar etkisi | saatlik (336 kova) en büyük göreli; 5xx sıralaması | %0,510; 3 yolun yeri değişti |
| Kitteki çoğaltma | Kafka / S3 / ES | RF=1, min.insync=1 / replication 000 / tek düğüm |

## Kararlar, gerekçeleri ve alternatifleri

1. **Kodek: zstd** (Üye A'ya soruldu, onaylandı). Gerekçe: en küçük dosya (snappy'den %16,72 küçük; 1× ölçekte yılda 10,63 TB'a karşı 12,77 TB). Sıra döndürülünce okuma farkı gürültünün içinde. Yazma snappy'den 0,19 s (%4,1) yavaş. Alternatifler: snappy (Spark varsayılanı, yazması en hızlı); gzip (zstd ile aynı boyut, yazma %8,1 yavaş, zstd'ye üstünlüğü ölçülmedi).
2. **Bölüm anahtarı: `ip+yol_norm`** (Üye A'ya soruldu, onaylandı). Gerekçe: 1,460 (ip 2,522). Akış soruları IP başına sıra gerektirmiyor. Sıcak IP listesi tutmak gerekmiyor; en sade dengeli seçenek. Alternatifler: ip + sıcak IP tuzlama (c) 1,231 (en dengeli; ama özel bölümleyici ve güncel tutulması gereken bir sıcak IP listesi ister); ip (kod değişikliği yok, 2,522). Bilinen zayıflık: bölüm sayısı artınca en büyük anahtar (%10,70) sınırı yükselir. **Uygulama:** Kafka anahtarı kitin üreticisinde `ip`; Adım 11'de (Z8, Üye C) üretici değiştirilecek ve `uretici/` açılacak.
3. **S3 düzeni: `tarih=YYYY-MM-DD/`, gün başına tek dosya, zstd** (Üye C'ye soruldu, onaylandı). Gerekçe ve alternatifler yukarıda Z4 bölümünde. Uygulama Adım 8'de: `toplu_is.py` yazmadan önce `repartition("tarih")` yapacak.
4. **Ağ bölünmesi: alım C, sunum A** (Üye A'ya soruldu, onaylandı). Alternatifler: her yerde C (pano kapanır, 600 s uyarı kaçar); her yerde A (`acks=1` ya da unclean seçimle onaylanmış olay kaybolabilir, %1 kayıp sınırı riske girer).
5. **Z2 ve Z3 ölçümleri temizlenmemiş veride yapıldı.** Gerekçe: biçim karşılaştırmasında içerik aynı olmalı; tekrar etkisini ölçmek için de tekrarların verinin içinde durması gerekiyor. Z4 ise iskeletin temizlenmiş çıktısıyla yapıldı (birleştirme "önce"si o).
6. **Hash olarak Spark'ın Murmur3'ü kullanıldı** (`pmod(hash, 8)` = Spark HashPartitioning). Kafka'nın librdkafka bölümleyicisi başka bir hash kullanır; o yüzden bölüm numaraları birebir aynı olmaz. Ama sıcak anahtarın alt sınırı (pay × bölüm sayısı) hash'ten bağımsız.
7. **Tuz kayıttan deterministik üretildi** (`rand()` değil). Gerekçe: aynı kaydın kopyaları aynı tuza gider, iş yeniden çalışınca dağılım değişmez (idempotentlik).
8. **Üretici süresi tek çalıştırmayla ölçüldü.** Üretici her çalışmada `s3://ham/log/` içeriğini silip yeniden yazıyor. 1 ısınma + 3 tekrar, veriyi üç kez silmek demekti (kural 5); bu yüzden tekrarlanmadı.
9. **Kodek okuma süresi iki kez ölçüldü.** İlk ölçüm sabit sırayla (snappy önce) yapıldı; ikinci ölçüm sıra döndürülerek. Kodek kararı ikinci ölçüme dayandırıldı; iki ölçüm de raporda ve CSV'de.

## Sorunlar

1. `is/adim02_z2_bicim.py` ilk çalıştırmada `AssertionError` verdi: sütun ifadesi SparkSession açılmadan oluşturulmuştu. İfade fonksiyona taşındı. Hiçbir ölçüm alınmamıştı, CSV'ye bir şey yazılmamıştı.
2. `is/adim02_z2_kodek_okuma.py` ilk çalıştırmada `TypeError` (None ile metin sıralaması) verdi, çünkü sonuçta null `yol_norm` grubu var. Sıralama `key=str` ile düzeltildi. Çöken çalıştırmanın ekrana basılan S1 süreleri kullanılmadı ve CSV'ye yazılmadı.
3. S2'de "üç kodekte sonuç aynı mı? HAYIR" çıktı. Sebep `sum(sure_ms)` kayan nokta toplamının sırası; decimal toplamla doğrulandı (Z2 bölümü). Betik olduğu gibi bırakıldı, çıktısı ve açıklaması kanıtta.
4. İskelet ve Parquet yazan işler 1 GB'lık sürücü belleğinde bellek baskısı uyarıları verdi: `MemoryManager: Total allocation exceeds 95.00% (1,020,054,720 bytes) of heap memory · Scaling row group sizes to 95.00% for 8 writers` (iskelette 52 kez) ve `RowBasedKeyValueBatch: Calling spill()` (16 kez). İşler hatasız bitti. Sebep: `partitionBy("tarih")` ile her görev birden çok Parquet yazıcısı açıyor. `repartition("tarih")` her görevi tek tarihe indirerek bunu da azaltır (Adım 8).
5. İskeletin 6. adımındaki pay hesabı yanlış: pay ile payda farklı filtreden geliyor (%5,97 yazıyor, doğrusu %27,87).
6. SeaweedFS'te listeleme süresi nesne sayısıyla doğrusal değil (aynı 15 nesneli iki önek 2,1 ms ve 12,6 ms). Listeleme ölçümleri kaba kabul edildi; asıl ölçüt dosya sayısı.
7. `yonerge/` altında ders slaytı olmadığı için H1 eşik tablosu ve PACELC sınıflandırması genel bilgiyle yazıldı (işaretli). İndirilenler klasöründeki öteki PDF'lerin üst verisine bakma denemesi izin sisteminde reddedildi; talimat gereği yalnızca `yonerge/` kullanıldı.
8. Makinede bu projeye ait olmayan kapsayıcılara dokunulmadı.

## Eksik kalanlar

- **`ip+yol_norm` anahtarının uygulanması:** Kafka anahtarı hâlâ `ip` (kitin üreticisi). Adım 11'de üretici değiştirilecek (`uretici/` klasörü, Z8, Üye C ile). Tuzlamanın süreye etkisi ölçülmedi; yalnızca dağılım ölçüldü.
- **zstd ve `tarih=/` gün başına 1 dosya henüz toplu işte değil:** `is/toplu_is.py` değiştirilmedi (Adım 8). İskeletin pay hesabı hatası da Adım 8'de düzeltilecek.
- **H1 eşik tablosu, PACELC sınıflandırması ve Tuzak Köşesi** ders slaytıyla karşılaştırılmadı. Slaytlar `yonerge/` altına konursa karşılaştırılacak.
- **Z0 taslağının üç üyece onayı** (yönerge Adım 5 "bitti" ölçütü) alınmadı.
- Kafka'nın gerçek bölümleyicisiyle (librdkafka) dağılım ölçülmedi.
- Ham katmanın 365 gün JSON olarak mı yoksa sıkıştırılmış mı tutulacağı (Z1, Z4; Üye C) ölçülmedi ve karara bağlanmadı.
- Saat dilimi: `tarih=` klasörleri ve Spark `to_date` UTC'ye göre; "günün saati" TR saatine (UTC+3) göre sayıldı. Gün sınırının hangi saat dilimine göre çizileceği Adım 8'de kararlaştırılacak.
- `tarih=2026-12-07` dosyaları öteki günlerden biraz büyük (birleşik düzende 3.408.525 B, ötekiler 3.267.234–3.279.637 B). Gizli bir desen olabilir; Adım 8'de sorguyla bakılacak, şimdilik yorum yapılmadı.
- Deney çıktıları `s3://islenmis/deney/` altında duruyor (z2: 3 kodek, z4: 3 düzen). Silmek kural 5 gereği onay ister; şimdilik bırakıldı.
- Spark UI ekran görüntüsü bu adımda alınmadı (Adım 8).

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **"Parquet JSON'dan neden 13 kat küçük ve sorgu neden 4 kat hızlı? Explain'de JSON için de PushedFilters görünüyor."**
   Parquet sütun sütun saklıyor: `yol` 1.011, `ajan` 6, `yontem` 2 farklı değer aldığı için (`kanit/adim02-farkli-deger.txt`) sözlük ve tekrar kodlamasıyla çok küçülüyor; üstüne zstd sıkıştırıyor (540,16 MB → 40,68 MB). Spark 3.5 JSON planında da `PushedFilters` ve 2 sütunlu `ReadSchema` gösteriyor. Ama JSON taraması `Batched: false`: 540 MB'ın her baytını okuyup her satırı ayrıştırmak zorunda; filtre ancak ayrıştırmadan sonra uygulanıyor. Parquet ise yalnızca `yol` ve `durum` sütun parçalarını vektörel okuyor (`Batched: true`). Ölçüm: JSON 1,010 s, Parquet zstd 0,269 s. Şema çıkarımı bütün JSON'u bir kez daha okuduğu için iskeletteki gibi şemasız okumada süre 2,131 s.
2. **"Bölüm anahtarı neden ip değil? Tuzlama daha iyiyse neden onu seçmediniz?"**
   8 bölümde ip ile en dolu bölüm ortalamanın 2,522 katı: en sık IP tek başına %27,81, yani hangi hash olursa olsun en az 2,225. `ip+yol_norm` 1,460 veriyor ve akış sorularımız (5xx oranı, en yavaş yol) IP başına sıra istemiyor. Sıcak IP tuzlaması (c) 1,231 ile daha dengeli ama özel bölümleyici ve güncel tutulması gereken bir sıcak IP listesi istiyor; en sade dengeli çözümü seçtik. Zayıflığını da biliyoruz: en büyük `ip+yol_norm` anahtarı %10,70; bölüm sayısı 16'ya çıkarsa alt sınır 1,71 olur, o noktada tuzlamaya geçilir.
3. **"Bir olay iki kez gelirse sonucunuz değişiyor mu?"**
   Toplu veride 5.942 tekrar var (%0,1981), hepsi bir önceki satırın bayt bayt kopyası. Ayıklamazsak saatlik istek sayıları %0,2–0,5 şişiyor. Genel 5xx oranı ise yalnızca 0,0012 yüzde puan değişiyor, çünkü tekrarlar her durum koduna orantılı. Ama "en çok hata üreten yollar" sıralamasında 5.–7. sıradaki üç yol yer değiştiriyor: aralarındaki fark en fazla 6 olay, yol başına tekrar ise 16–30. Bu yüzden bütün alanlar üzerinden `dropDuplicates()` ile ayıklıyoruz. Olay kimliği yok; `(olay_zamani, ip, yol, yontem)` dörtlüsüyle ayıklasaydık 12 gerçek olayı da silerdik.
