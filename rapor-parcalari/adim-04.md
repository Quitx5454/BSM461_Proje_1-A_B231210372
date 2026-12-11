# Adım 4 — Z8 akış hattı ve ölçümlerin sınırları

## Yapılanlar

Yönerge Adım 11 ve Z8, sağlanan 27 sayfalık PDF'den okundu. Kit üreticisinin `uretici/uretici.py` kopyasında log Kafka anahtarı IP ve `yol_norm` JSON dizisine değiştirildi. Spark işi Kafka'yı okur, zorunlu alanları olmayanları filtreler, tam kayıt üzerinden watermark içinde tekrar ayıklar, IP'yi HMAC ile maskeler ve S3 Parquet'e yazar. İkinci akış beş dakikalık kayan pencerelerde 5xx oranını ve yol başına ortalama/p95 gecikmeyi hesaplar. Hata oranında durum null olan kayıtlar paydadan çıkarılır. `--es-cikti` ile sonuçlar pencere ve yol kimliğinden türetilen belge kimliğiyle Elasticsearch'e de yazılır.

## Sorumlu üye

Üye C; uygulama ve deneylerde OpenAI Codex kullanıldı. Kararlar kullanıcı tarafından onaylandı.

## Çalıştırılan komutlar

Komutlar ve kullanım için README §7; deneylerde `--grup B231210372`, `MAKINE=Windows-Yerel`, `--deney gec05/gec30`, `--max-offsets 3000 --available-now`, 10 dakikalık deneme watermark'ı kullanıldı. Üretici her iki oranda `--hiz 500 --sure 30` çalıştı. Yeniden başlatmada ilk iş kapsayıcıda `timeout -s TERM 25` ile kesildi, aynı checkpoint ile tekrar çalıştırıldı. `is/adim04_sayim.py` Kafka ile S3'ü karşılaştırdı. Kapasite için `z8-hiz-deneyi` konusu ve dört bağımsız S3 yolu kullanıldı.

## Ölçümler

- Tek bölümde 20.038 mesajla temizleme ve S3 yazma hızı: ısınma 1.600,10; üç tekrar 1.424,67 / 1.457,73 / 1.356,03; ortalama 1.412,81 mesaj/s. Bu ölçüm yalnızca temizleme aşamasıdır, uçtan uca akış kapasitesi değildir. Kaynak: `kanit/adim04-kapasite-*-temizle-progress.jsonl`, `kanit/olcumler.csv`.
- Aynı veriyle, S3'ten okuyan iki pencere sorgusu birlikte ve Elasticsearch/kanıt yazımı açıkken, üç tekrarda hata oranı sorgusu 1.060,27 / 1.092,73 / 944,88 (ortalama 1.032,62), yol sorgusu 998,50 / 1.102,98 / 1.134,60 (ortalama 1.078,69) kayıt/s işledi. Bu sorgular aynı temiz olayları ayrı ayrı okur; hızları toplanmaz. Çalışmalar temizleme aşamasından sonra ayrı yürütülmüştür; canlı uçtan uca kapasite veya Kafka bölümü başına ölçeklenme testi değildir. Kaynak `kanit/adim04-kapasite-*-analiz-progress.jsonl`.
- %5 geç veri: üretici 15.000 olay; Kafka 15.030 mesaj; 13 kusurlu mesaj, 30 tekrar, 14.987 geçerli tekil olay; S3 14.987. Watermark nedeniyle atılan 0.
- %30 geç veri: üretici 15.000 olay; Kafka 15.025 mesaj; 10 kusurlu mesaj, 25 tekrar, 14.990 geçerli tekil olay; S3 14.990. Watermark nedeniyle atılan 0. Her iki deney 30 saniyelik üretim ve 10 dakika watermark ile sınırlıdır; kayıp sınırı için genel kanıt değildir. Kaynak: `kanit/adim04-gec*-sayim.json` ve progress dosyaları. İlk %5 temizleme denemesi sırasında diğer üretici de çalışmıştı; o denemenin hızları kapasite karşılaştırmasında kullanılmaz.
- Aynı veride 2 dakika watermark: %5 deneyinde S3 14.631, uzun watermark'a göre 356 (%2,375) tekil kayıt eksik; %30 deneyinde 12.806, 2.184 (%14,570) eksik. Watermark operatörü sırasıyla 358 ve 2.187 mesaj attı; atılan mesajlara tekrarlar da dahil olabileceğinden tekil olay farkından farklıdır. Kanıt `kanit/adim04-kisa*-sayim.json` ve progress dosyaları.
- Yeniden başlatma: 14.987 tekil kayıt karşılaştırıldı; eksik 0, fazla 0. Yalnızca ilk partinin commit öncesi kesilmesi denendi. Kanıt `kanit/adim04-yeniden-baslatma.txt` ve `kanit/adim04-yeniden01-sayim.json`.
- 71 bölümlü konuda küçük deneme: üretici 1.000 olay bildirdi, Spark 1.001 mesaj okudu; ilk partide 52,66 mesaj/s. Küçük tek parti sonucu ile yukarıdaki büyük tek bölüm deneyi doğrudan kapasite kıyaslaması yapılamaz.
- Aynı 71 bölümlü konuda ayrı ek parti: 20.038 mesajın 2.317'si (%11,56) en dolu bölüme düştü; en dolu/ortalama 8,21. Önceki küçük testte 1.001 mesajdan 118'i en dolu bölüme gitmişti (8,37 kat). Bu iki ölçüm anahtar çarpıklığının önemini gösterir; tüm tepe yüklerde aynı dağılımı garanti etmez. Kanıt `kanit/adim04-kafka-dagilim71.json`.
- Tek bir uyarı denemesinde 19:31–19:36 UTC penceresinin ilk update kanıtı pencere sonundan 36,851 saniye sonra yazıldı; 972 durumlu istekte 37 hata, oran %3,807 ve %15 eşiği aşılmadı. Üretici 1.000 olay bildirdi. Kanıt `kanit/adim04-uyari01-oran-sonuc.jsonl`. Bu, hafif yükte tek örnektir; sürekli veya tepe yükte 600 saniye sınırına uyum kanıtı değildir.
- Aynı denemede henüz kesinleşmemiş 19:35–19:40 UTC penceresinin ilk güncellemesinde `/api/arama` 59 istekte ortalama 185,45 ms ve yaklaşık p95 675,7 ms; `/hesabim` 45 istekte ortalama 117,12 ms ve yaklaşık p95 373,1 ms ölçüldü. İlk sıradaki yol `/api/arama`dır. Kanıt `kanit/adim04-uyari01-yollar-sonuc.jsonl`; geç kayıtlarla sonuç değişebilir.
- Elasticsearch denemesinde 15 oran ve 155 yol belgesi yazıldı; eşleme alanları arasında ham `ip` bulunmadı. Aynı belgeler aynı kimliklerle tekrar yazıldığında sayılar değişmedi. Bu tekrar deneyi Spark işi çökertilerek yapılmadı; yalnızca belge yazımının idempotentliğini sınar. Kanıt `kanit/adim04-es-kontrol.json` ve `kanit/adim04-es-tekrar.json`.

## Kararlar, gerekçeleri ve alternatifleri

Kullanıcı %15 hata eşiğini seçti: toplu genel oran %6,69, bazı saatler yaklaşık %25. Kullanıcı 71 bölüm seçti: 100.000 / 1.412,81 = 70,78, yukarı yuvarlanır. Sonraki testte iki pencere sorgusunun ayrı hızları daha düşüktür; ayrıca 71 bölümde en dolu/ortalama 8,21 ölçülmüştür. Kullanıcı sıralama garantisi için `ip+yol_norm` anahtarını korumayı seçti. Bu nedenle yalnızca temizleme hızına ve eşit dağılıma dayanan 71 bölüm hesabı tam hat için yetersiz ve iyimserdir. Bu sorguların S3'ten ölçülen hızları doğrudan Kafka bölüm başına hıza çevrilemez; gerçek tepe kapasitesini doğrulamaz. Yerel broker tek olduğundan RF=1 ve `acks=all` broker kaybına dayanıklılık sağlamaz; üretim RF=3/ISR=2 planı bu testte kurulmamıştır. Bölüm içinde sıra korunur, bölümler arasında küresel sıra yoktur. İdempotent üretici yeniden denemelerde yinelenen Kafka yazımını azaltır; uygulamanın ayrı ayrı ürettiği aynı olayları ayıklamaz. Maliyet onay bekleme ve ek koordinasyondur.

Kullanıcı 5 dakika pencere, 1 dakika kayma, 10 dakika watermark ve update seçimini onayladı. İki dakikalık watermark, %5 deneyinde %1 kayıp sınırını aştı; on dakikalık deneylerde tekil kayıt farkı görülmedi. Update ile sonuç değişebilir; append kesinleşmiş sonuç için watermark ilerlemesini bekler.

## Sorunlar

Konsol/kanıt çıktısı idempotent değildir; Elasticsearch belge kimlikleri deterministiktir. Z8 deneme indeksleri otomatik eşleme kullanırken, sonradan Z6/Z9 kapsamında açık eşlemeli servis indeksleri ve sorguları tamamlanmıştır (bk. `adim-05.md`). İki akış birbirinden bağımsızdır; sonuçlar geç gelen kayıtlarla değişebilir ve boş akışta bayat kalabilir. Tam kayıt üzerinde ayıklama yalnızca watermark kapsamındaki tekrarlar için geçerlidir; aynı içeriğe sahip iki ayrı gerçek olay ayırt edilemez. Durum deposu checkpoint'inde ayıklama anahtarının parçası olarak ham IP bulunabilir; erişim kontrolü gerekir. 71 bölümlü küçük testte tek broker üzerinde ek Kafka tüketici havuzu uyarısı görüldü.

## Eksik kalanlar

**Sonraki doğrulama:** `%30` deneyinin mevcut Kafka/S3 kayıtları ve S3'ten ayrı checkpoint'le yeniden okunan pencereleri Adım 10'da karşılaştırıldı; `adim-10.md` özgün geliş sırasının yeniden oynatılmadığını ve testin sınırlarını açıklar.

Uyarı gecikmesinin tekrarlı ve yük altında ölçümü; sürekli akışta iki soru dahil uçtan uca kapasite; yeniden başlatmanın başka kesme anları ve Elasticsearch'ü de içeren kesinti testi; sıfırdan çalıştırma. Sıcak bölüm riski seçilen anahtarla devam eder. Bu nedenle tepe kapasitesinin karşılandığı veya uçtan uca tam bir kez garantilendiği söylenemez. Eski Mac kanıtları ve mevcut kullanıcı değişiklikleri korunmuştur.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Neden 71 bölüm? Tek bölümde ölçülen temizleme hızından senaryo tepe hızına bölerek başlangıç tahmini yaptık; çok bölümlü tepe kapasitesi doğrulanmadı.
2. Tekrar ile kayıp nasıl ayrıldı? Ham Kafka kayıtları tam kayıt olarak tekilleştirildi, kusurlular ayrıldı ve kalanlar S3 kayıtlarıyla karşılaştırıldı.
3. Checkpoint tek başına tam bir kez midir? Hayır; çıktı tarafının atomik veya idempotent olması gerekir. Deney yalnızca belirtilen kesme anında temiz S3 çıktısını doğrular.
