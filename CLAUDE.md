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

## İş bölümü
- **Üye A:** Z2, Z3, Z10 ve tepe yük kırılma deneyi
- **Üye B:** Z5, Z6, Z7 ve S3'ü durdurma deneyi
- **Üye C:** Z1, Z4, Z8, Z9 ve Kafka'yı durdurma deneyi
- **Ortak:** Z0, Z11'in derlenmesi, Z12, rapor, sunum

## Kalıcı kurallar (her adımda uyulur)
1. Ölçülmeyen hiçbir sayı yazılmaz. Her ölçüm `kanit/olcumler.csv` dosyasına eklenir: tarih, adım, ne ölçüldü, koşul, tekrar no, değer, birim. Başarısız deney de olduğu gibi raporlanır.
2. Veri desenleri `uretici.py` kodundan çıkarılmaz, veriye sorgu atılarak bulunur. Koda yalnızca parametreleri anlamak için bakılabilir.
3. Her üretici komutunda `--grup B231210372` kullanılır.
4. `docker-compose.yml` içindeki JVM ayarları (`JAVA_TOOL_OPTIONS`, `ES_JAVA_OPTS`, `CLI_JAVA_OPTS`, `KAFKA_HEAP_OPTS`) silinmez. Bu dosyada değişiklik gerekirse önce sorulur.
5. `down -v`, veri ya da konu silme, GitHub'a gönderme gibi işlemlerden önce sorulur. Bu projeye ait olmayan konteynerlere dokunulmaz (yalnızca `bsm461-*`).
6. Ölçüm sırasında başka ağır iş çalıştırılmaz.
7. Önemli bir kararda (bölüm anahtarı, pencere, watermark gibi) seçenekler ve ölçümler kısaca gösterilir, karar o bileşenin sorumlusuna sorulur.
8. Üye adları ve numaraları şimdilik yok. Dosyalarda Üye A, B, C denir. GRUP_KODU kullanılabilir.
9. Yalnızca istenen adım yapılır, sonra durulur. Adım sonunda yerel commit atılır.
10. Her adımın sonunda `rapor-parcalari/adim-NN.md` yazılır ve aynısı ekrana basılır. Başlıklar: Yapılanlar / Sorumlu üye / Çalıştırılan komutlar / Ölçümler / Kararlar, gerekçeleri ve alternatifleri / Sorunlar / Eksik kalanlar / Hocanın sorabileceği 3 soru ve kısa cevapları.

## Klasör düzeni (yönerge Bölüm 7)
- `README.md`, `docker-compose.yml` (kitten; değişiklik README'de yazılır), `is/` Spark işleri, `analiz/` Python analiz betikleri, `kanit/` (ortam.png, senaryo.txt, spark-ui-*.png, explain-*.txt, olcumler.csv, kirilma-deneyi.*), `rapor-parcalari/` adım raporları.
- `uretici/` yalnızca kitin üreticisi değiştirilirse açılır.
- Büyük ham veri depoya konmaz; üretici komutu (`--grup B231210372`) yazılır.
