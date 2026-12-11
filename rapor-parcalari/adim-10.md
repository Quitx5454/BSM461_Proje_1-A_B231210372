# Adım 10 — Z8 %30 geç veri pencere doğrulaması

## Yapılanlar

Önceki `%30` geç veri deneyi `z8-gec30` Kafka konusu ve `s3a://islenmis/z8/gec30/olaylar` temiz çıktısı üzerinden incelendi. Temiz S3 verisi yeni `gec30kontrol01` deney adına ve ayrı checkpoint'lere sahip gerçek Spark Structured Streaming analiziyle yeniden okundu. İki sorgunun sonuçları, aynı S3 olaylarıyla bağımsız toplu hesaplanan beş dakikalık/1 dakikalık kayan pencerelerle karşılaştırıldı. Hata oranı ve %15 eşik bayrağı da ayrıca kontrol edildi. Önceki deneyin checkpoint ve kanıtları değiştirilmedi.

## Sorumlu üye

Üye C; OpenAI Codex deney, kod ve raporlamada kullanıldı.

## Çalıştırılan komutlar

- `docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/akis_hat.py --asama analiz --deney gec30kontrol01 --girdi-deney gec30 --esik 0.15 --watermark '10 minutes' --available-now`
- `docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/adim10_gec30_kontrol.py`
- `docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim10_oran_kontrol.py`
- `docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim10_progress_kontrol.py`

Çalıştırmadan önce kaynak Kafka konusunun bulunduğu, kaynak S3 yolunun dolu ve yeni deney yolunun boş olduğu kontrol edildi. Yeni çıktılar `kanit/adim04-gec30kontrol01-*` ve `kanit/adim10-*` dosyalarıdır; ölçümler `kanit/olcumler.csv` içinde `Windows-Yerel` etiketlidir.

## Ölçümler

| Kontrol | Sonuç ve kapsam |
|---|---|
| Kafka → S3 | 15.025 Kafka mesajı; 15.015 geçerli mesaj; 14.990 geçerli tekil olay ve 14.990 temiz S3 kaydı. IP, aynı mevcut gizli anahtarla maskelendikten sonra bütün alanlarda `exceptAll` karşılaştırması: eksik **0**, fazla **0**. |
| Hata pencereleri | Toplu referans ve akışta **16/16** pencere; pencere başlangıcı/bitişi, durumlu istek ve 5xx sayılarında fark **0**. Pencere güncellemelerinin 16'sında oran ve `%15` eşik hesabı hatası **0**. |
| Yol pencereleri | Toplu referans ve akışta **203/203** pencere-yol grubu; istek sayısı, ortalama ve yaklaşık p95 karşılaştırmasında eksik/farklı ve fazla/farklı **0**. Kayan noktalı değerler altı ondalık basamağa yuvarlanarak karşılaştırıldı. |
| Analiz watermark sayaçları | İki sorgunun her biri 14.990 kayıt okudu, her birinde watermark nedeniyle atılan kayıt **0**; her sorguda bir dolu ve bir boş parti gözlendi. |

Kaynaklar: `kanit/adim10-gec30-karsilastirma.json`, `kanit/adim10-oran-hesap-kontrol.json`, `kanit/adim10-progress-ozet.json` ve ayrıntılı JSONL çıktıları. Pencereler örtüştüğünden pencere sayımları toplanıp tekil olay sayısı gibi yorumlanmaz.

## Kararlar, gerekçeleri ve alternatifleri

Mevcut olaylar yeniden üretilmedi; mevcut temiz veri yeni analiz checkpoint'leriyle okundu. Toplam sayılar yerine `exceptAll` ile çokluklar da dikkate alınarak kayıtlar karşılaştırıldı. Pencerelerde yalnızca son güncelleme toplu referansla kıyaslandı; oran ve eşik her yazılan güncellemede denetlendi. Önceden seçilen 10 dakika watermark, 5 dakika pencere ve %15 eşik değiştirilmedi.

## Sorunlar

Bu analiz, önceki temiz çıktıyı S3 dosyalarından **yeniden okur**; özgün `%30` deneyindeki Kafka olay geliş ve parti sıralamasını analiz katmanında yeniden üretmez. İki sorgu mevcut S3 girdisini bir dolu partide işlediği için sonuçlar çok partili, sürekli akışta geç verinin tüm pencere etkilerini kanıtlamaz. `exceptAll` karşılaştırması deney anında Kafka'da tutulan mevcut kayıtlar içindir; daha önce silinmiş veya süresi dolmuş Kafka verisi hakkında kanıt değildir. Durum ve zaman alanları S3 şemasına göre karşılaştırılır; ham IP kanıta yazılmaz.

## Eksik kalanlar

Özgün geliş sırasını ve zamanlamayı koruyan sürekli iki aşamalı `%30` pencere deneyi, tam uçtan uca yük ve farklı kesinti anları sınanmadı. Önceki S3 yeniden başlatma deneyinde ilk parti commit öncesi kesme için 14.987 olayda eksik/fazla 0 gözlenmiştir; bunun dışındaki arızalar ve ES kısmi bulk kabulü için genelleme yapılamaz. Uçtan uca exactly-once ve 100.000 olay/s kapasite kanıtlanmış değildir; 71 bölüm ilk tahmindir ve sıcak bölüm riski sürer. Z12, teslim ve diğer düzeltme görevleri bu adımda yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Aynı kayıt sayısı neden yeterli değil? Bir eksik ve bir fazla kayıt toplamı değiştirmeyebilir; `exceptAll` her iki yönü ve tekrar çokluğunu kontrol eder.
2. `%30` geç veride kayıp olmadığı kesin mi? Bu deneyde mevcut Kafka/S3 içeriği ve yeniden okunan pencere sonuçları eşleşti; özgün çok partili geliş sırasındaki tüm durumları kanıtlamaz.
3. Checkpoint exactly-once garantiler mi? Tek başına hayır; kaynak sınırları, tekrar ayıklama ve çıktı davranışı da gerekir; denenen kesme anlarıyla sınırlı kanıt vardır.
