# Bağımsız temiz ortam testi — sonuç

Durum: **TAMAMLANDI — batch adımı ilk denemede hata verdi, tek satırlık düzeltmeyle geçti; düzeltme sonradan depoya işlendi (`3a706aa`)**

| Alan | Sonuç |
|---|---|
| Testi gerçekleştiren | Zekiye Nur Kırat |
| Test tarihi ve saat dilimi | 11.12.2026, yaklaşık 15:30–16:32, Türkiye saati (UTC+3). Veri zaman damgaları UTC'dir. |
| İşletim sistemi ve sürümü | Windows 11 Pro, 10.0.26300 |
| İşlemci ve RAM | Intel Core i7-13620H (13. nesil), 15,7 GB RAM; Docker'a ayrılan yaklaşık 7,6 GB |
| Docker ve Compose sürümü | Docker 29.5.2, Compose v5.1.4 (Git 2.52.0) |
| Test edilen Git commit kimliği | `8565e7677378cbc70e6bcf7dff0ad79abe31a95f` (streaming-development). Batch'in ikinci denemesi bu commit + o sırada commit edilmemiş tek satırlık düzeltmeyle yapıldı. Aynı düzeltme sonradan `3a706aa` olarak commit edildi ve batch bir kez daha çalıştırıldı (`duzeltme-sonrasi/`). |
| Test veri seti ve komutları | Toplu: 10.000 olay, 1 gün (20 tekrar içerir). Akış: saniyede 50 olay, 60 saniye, 3.000 olay. `MAKINE=Zekiye-Bagimsiz`. Komutlar rehberin 4–7. bölümlerindeki gibidir. |
| Kafka / S3 / Spark / ES / Kibana durumu | Kafka, S3, ES `healthy`; Spark ve araçlar `Up`; `s3-kur` `Exited (0)`; Kibana `available`. `dogrula.py` ve `dogrula_spark.py` geçti. |
| Batch sonucu, ham/temiz/karantina sayıları | 1. deneme: çıkış kodu **1**. 2. deneme (düzeltmeli): çıkış kodu 0. Ham 10.000 · temiz 9.972 · karantina 8 (ip 5, yontem 3) · ayıklanan tekrar 20. |
| Delta tablo ve sorgu sonucu | Dört sorgu çıkış kodu 0 (1. denemeden sonra). `log_olay` 9.972 satır, geçmişte v0 WRITE (2. denemeden sonra v1 eklendi). T1 örneğinde `std` NULL (tek gün). T2 ilk satır: `/urun/{id}`, TR, veri-merkezi: 2.177 istek, 121 adet 5xx. |
| Streaming: hata oranı ve yavaş yollar | Konu 71 bölüm. Temizleme ve analiz çıkış kodu 0; Spark 3.007 kayıt okudu, 7 tekrar ayıkladı. 16 oran penceresinden 1'inde %15 eşiği aşıldı (13:16–13:21 UTC: %21,2). Son pencere (13:21–13:26 UTC): %3,1. Son pencerede en yavaş yollar: `/api/arama` 147,6 ms, `/hesabim` 106,8 ms, `/urun/{id}` 54,6 ms. |
| Elasticsearch arama ve aggregation | `adim05_servis.py` ve `servis_sorgu.py` çıkış kodu 0. Hedef indekslerde 16 oran, 191 yol belgesi. p50 / p95 / p99 (ms), her sorgu 300 tekrar: son hata 12,4 / 24,0 / 25,4; yol arama 10,1 / 21,0 / 23,4; yol toplama 4,8 / 19,2 / 21,3. Dev Tools'ta iki sorgu da `200 OK`. Toplamadaki belge sayısı tekil istek sayısı değildir. |
| Kibana içe aktarma ve dashboard | 5 nesne (4 görselleştirme, 1 pano) üzerine yazmadan aktarıldı. Rehberdeki arayüz yolu yerine aynı dosya Saved Objects içe aktarma API'sine (`_import`) gönderildi. Dört panel açıldı; kontrol anında veri durumu `GÜNCEL` idi. |
| Karşılaşılan hatalar ve çözümleri | Aşağıdaki "Hatalar" bölümü. |
| Kanıt dosyaları / ekran görüntüleri | Aşağıdaki "Kanıtlar" bölümü. |
| Genel test sonucu ve kapsam | Kurulum ve küçük veriyle işlev testi geçti; teslim edilen kodda 1 günlük batch için bir hata bulundu. Bu test 100.000 olay/s kapasite, gecikme hedefi veya 71 bölümün tepe kapasitesi testi değildir. |

## Hatalar

1. **Batch, 1 günlük veride duruyor.** `is/toplu_hat.py`, 159. satır: `TypeError: type NoneType doesn't define __round__ method`. Tek günde her saat için tek değer olduğundan `std` NULL oluyor. Tablolar hatadan önce yazılmıştı; `adim03-t2.csv`, T2 analizi, çarpıklık ölçümü ve süre kayıtları üretilmemişti.
   - Çözüm: `std` boşsa `round()` çağrılmıyor (`06-duzeltme.diff`). Önce test kopyasında denendi, çıkış kodu 0. Ekibin isteğiyle depodaki koda uygulandı (`3a706aa`) ve 1 günlük veriyle yeniden çalıştırıldı, çıkış kodu 0 (`duzeltme-sonrasi/sonuc.md`). Yalnız batch adımı tekrarlandı.
2. **İlk kurulum uzun sürdü.** İnternet yavaştı (paket indirmede yaklaşık 128 kB/s); `docker compose up` yaklaşık 25 dakika sürdü, hatasız bitti.
3. **Akış üreticisinde geçici uyarı.** `Coordinator load in progress` uyarısı kendiliğinden yeniden denendi; 3.000 olayın tamamı gönderildi.

Not: `olcumler.csv` iki batch denemesinin satırlarını da içerir. Bazı koşul açıklamalarında `14 gun` yazar; bu test 1 günlüktür.

## Kanıtlar

Bu klasörde:

- `01-servis-durumu.png` — servis durumu
- `02-batch-sonucu.png`, `04-batch-hata.txt` — batch sonucu ve hata
- `06-duzeltme.diff` — 159. satırdaki düzeltme (depoya `3a706aa` ile uygulandı)
- `duzeltme-sonrasi/` — düzeltme depoya işlendikten sonraki batch tekrarı
- `03-akis-sonuclari.png` — iki akış sorusunun sonuçları
- `04-es-arama-toplama.png` — Elasticsearch arama ve toplama
- `05-pano-ust.jpg`, `05-pano-durum.jpg` — Kibana panosu

`ham-ciktilar/` klasöründe: komut çıktıları (`02`–`14` numaralı `.txt` kayıtları), `adim03`–`adim05` ölçüm dosyaları, sorgu planları (`explain-1.txt`, `explain-2.txt`) ve `olcumler.csv`.
