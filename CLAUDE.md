# BSM 461 Büyük Veriye Giriş — Dönem Projesi (Şablon 1: Web sunucu log analizi)

## Proje bilgileri
- GRUP_KODU: `B231210372` (dosyalarda ve üretici komutlarında kullanılabilir)
- Şube: 1-A. Depo ve dosya adlarında şube yazımı teslimden önce kesinleşecek; o zamana kadar depo ya da dosya adında şube kullanılmaz.
- Üyeler: üç kişi. Ad ve numaralar en sona kadar yazılmaz; her yerde **Üye A, Üye B, Üye C** kullanılır. İsimler en sonda kapak ve katkı beyanına eklenecek.
- Son teslim: **11 Aralık 2026 Cuma 23.59**. Rapor ve sunum PDF SABIS'e, kod ve kanıtlar açık GitHub deposuna, `teslim` etiketiyle.
- Yönerge: `yonerge/Proje-Odevi.pdf` (27 sayfa; depoya girmez, `.gitignore`'da).
- Kit: https://github.com/sumeyyekaynak/bsm461-proje-kit (içeriği depo kökünde).

## Kararlar
- Şablon 1 (log). Hocanın kiti kullanılacak.
- Elasticsearch hem servis deposu hem arama olacak. Kibana ve MongoDB yok. Grafikler Python ile.
- Akış soruları: (1) Son 5 dakikada 5xx oranı eşiği aştı mı? (2) Hangi yol en yavaş?
- Toplu sorular: (1) Günün saatine göre trafik nasıl değişiyor? (2) En çok hata üreten yollar hangileri?
- İstekleri karşılayan en sade çözüm. Yönergede olmayan bileşen eklenmez.

### Üyelerin onayladığı kararlar (Adım 2 başında)
1. **Tekrar ayıklama tam kayıt üzerinden yapılır** (bütün alanlar). Gerekçe: olay kimliği yok; `(olay_zamani, ip, yol, yontem)` tekil değil (Adım 1'de 64 çift).
2. **Yol normalleştirme:** sayısal kimlik içeren yol parçaları `{id}` olur (`/urun/12` → `/urun/{id}`, `/api/stok/32` → `/api/stok/{id}`). Analizler `yol_norm` üzerinden yapılır; toplu hatta ham `yol` düzeyinde aykırı tek bir yol var mı diye ayrıca bakılır.
3. **Kapasite:** Kafka ve akış katmanı tepeye (100.000 olay/s), depolama ortalamaya göre planlanır. Gerekçe: 600 sn uyarı sınırı; ortalamaya göre planlanırsa tepe saatte gecikme birikir.

### Adım 2 kararları (ölçümler: `rapor-parcalari/adim-02.md`)
4. **Parquet kodeği: zstd** (Üye A). snappy'ye göre %16,7 küçük; okuma farkı ölçüm gürültüsünün içinde.
5. **Bölüm anahtarı: `ip+yol_norm`** (Üye A). 8 bölümde en dolu ÷ ortalama 1,460 (`ip`: 2,522). Kafka anahtarı kitin üreticisinde `ip`; değiştirmek için üretici değiştirilecek (`uretici/` açılır), uygulama Adım 11'de (Z8, Üye C ile).
6. **S3 düzeni: `tarih=YYYY-MM-DD/`, gün başına tek dosya** (Üye C). Yazmadan önce `repartition("tarih")`; iskeletin 112 küçük dosyası birleştirilir.
7. **Ağ bölünmesi: alım C, sunum A** (Üye A). Kafka ve S3 tutarlılığı seçer (üretimde RF=3, `min.insync.replicas=2`, `acks=all`); Elasticsearch ve grafikler son bilinen sonucu "bayat" işaretiyle göstermeye devam eder. PACELC: alım PC/EC, sunum PA/EL.

## İş bölümü
- **Üye A:** Z2, Z3, Z10 ve tepe yük kırılma deneyi
- **Üye B:** Z5, Z6, Z7 ve S3'ü durdurma deneyi
- **Üye C:** Z1, Z4, Z8, Z9 ve Kafka'yı durdurma deneyi
- **Ortak:** Z0, Z11'in derlenmesi, Z12, rapor, sunum

## Kalıcı kurallar (her adımda uyulur)
1. Ölçülmeyen hiçbir sayı yazılmaz. Her ölçüm `kanit/olcumler.csv` dosyasına eklenir: tarih, adım, ne ölçüldü, koşul, tekrar no, değer, birim, makine. Bu bilgisayar için makine değeri `Mac-M2-16GB`; başka üyenin bilgisayarında alınan ölçümde o makinenin adı yazılır. Başarısız deney de olduğu gibi raporlanır.
2. Veri desenleri `uretici.py` kodundan çıkarılmaz, veriye sorgu atılarak bulunur. Koda yalnızca parametreleri anlamak için bakılabilir.
3. Her üretici komutunda `--grup B231210372` kullanılır.
4. `docker-compose.yml` içindeki JVM ayarları (`JAVA_TOOL_OPTIONS`, `ES_JAVA_OPTS`, `CLI_JAVA_OPTS`, `KAFKA_HEAP_OPTS`) silinmez. Bu dosyada değişiklik gerekirse önce sorulur.
5. `down -v`, veri ya da konu silme, GitHub'a gönderme gibi işlemlerden önce sorulur. Bu projeye ait olmayan konteynerlere dokunulmaz (yalnızca `bsm461-*`).
6. Ölçüm sırasında başka ağır iş çalıştırılmaz.
7. Önemli bir kararda (bölüm anahtarı, pencere, watermark gibi) seçenekler ve ölçümler kısaca gösterilir, karar o bileşenin sorumlusuna sorulur.
8. Üye adları ve numaraları şimdilik yok. Dosyalarda Üye A, B, C denir. GRUP_KODU kullanılabilir.
9. Yalnızca istenen adım yapılır, sonra durulur. Adım sonunda yerel commit atılır.
10. Her adımın sonunda `rapor-parcalari/adim-NN.md` yazılır. Adım raporunun tamamı yalnızca bu dosyaya yazılır; terminale en fazla 8 satır özet verilir. Başlıklar: Yapılanlar / Sorumlu üye / Çalıştırılan komutlar / Ölçümler / Kararlar, gerekçeleri ve alternatifleri / Sorunlar / Eksik kalanlar / Hocanın sorabileceği 3 soru ve kısa cevapları.

## Klasör düzeni (yönerge Bölüm 7)
- `README.md`, `docker-compose.yml` (kitten; değişiklik README'de yazılır), `is/` Spark işleri, `analiz/` Python analiz betikleri, `kanit/` (ortam.png, senaryo.txt, spark-ui-*.png, explain-*.txt, olcumler.csv, kirilma-deneyi.*), `rapor-parcalari/` adım raporları.
- `uretici/` yalnızca kitin üreticisi değiştirilirse açılır.
- Büyük ham veri depoya konmaz; üretici komutu (`--grup B231210372`) yazılır.
