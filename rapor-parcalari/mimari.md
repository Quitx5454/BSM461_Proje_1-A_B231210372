# Z0 — Mimari ve garanti tablosu

Grup B231210372 · Şube 1-A · Ortak · 11 Aralık 2026

Bu şema mevcut yerel uygulamayı gösterir. Üç grup üyesinin mimari şemayı onayladığı kullanıcı tarafından doğrulanmıştır. Nihai rapor ve yapay zekâ beyanının onayları ayrıca beklemektedir.

```mermaid
flowchart LR
  U["Sentetik web log kaynağı<br/>Python 3.12.16"] --> T["Toplama: confluent-kafka 2.6.1<br/>librdkafka 2.6.1"]
  T -->|"ip+yol_norm anahtarı"| K["Kafka 4.0.0 web-loglari<br/>71 bölüm · RF 1"]
  K --> C["Spark 3.5.3 akış temizleme<br/>tam kayıt tekrar ayıklama<br/>HMAC ile IP maskeleme"]
  C -->|"checkpoint"| S["SeaweedFS 4.48 S3<br/>temiz akış Parquet"]
  S --> A["Spark 3.5.3 akış analizi<br/>5 dk pencere · 1 dk kayma<br/>10 dk watermark"]
  A -->|"belirli kimlikle güncelle"| E["Elasticsearch 8.15.3<br/>oran ve yol özetleri"]
  E --> P["Python 3.12.16 sorguları<br/>Kibana 8.15.3 tamamlayıcı pano"]
  U -->|"ayrı toplu üretim"| H["SeaweedFS 4.48 S3<br/>ham JSONL"]
  H --> B["Spark 3.5.3 toplu işleme<br/>temizleme ve karantina"]
  B --> D["Delta Lake 3.2.1 tabloları<br/>log_olay, log_karantina<br/>T1/T2 özetleri"]
  D --> G["Windows Python 3.12<br/>Matplotlib 3.10.0 grafikleri"]
```

Kafka'dan ham S3'e çalışan bir köprü veya toplu Delta tablolarından ES'e otomatik aktarım gösterilmemiştir; bunlar mevcut uygulamada doğrulanmış bağlantılar değildir. ES'e akış yazımı ilgili seçenekle çalıştırılır. Üretici ve uygulama ayrıntıları `adim-04.md` ve `adim-05.md` içindedir.

## Garanti tablosu

| Bağlantı | Yerelde kopya ve sıralama | Kesintide gerçekleşen veya beklenen davranış | Sınır / üretim hedefi |
|---|---|---|---|
| Kaynak → toplama | Aynı süreçte bellek; kaynak üretim sırası, olay zamanı sırası garanti değil | Süreç kesilirse bellekteki üretilmemiş veya gönderilmemiş kayıtların devamı garanti değil | Üretimde kalıcı yerel log/toplayıcı ayrı tasarlanmalı |
| Üretici → Kafka | RF=1; aynı `ip+yol_norm` anahtarı aynı bölümde, sıra bölüm içinde; bölümler arasında küresel sıra yok | Broker yokken üretici hata verebilir; veri kaybı koşula bağlıdır | `acks=all` tek kopyayı çoğaltmaz. RF=3, ISR≥2 tasarım hedefi; yerelde uygulanmadı |
| Kafka → Spark temizleme | Kafka tek kopya; bölüm içinde ofset sırası, olay zamanı sırası değil | Kafka'ya erişim kesilirse tüketim ilerlemez, gecikme birikebilir | Eksik alanlar filtrelenir, tekrar ayıklama watermark ile sınırlıdır |
| Spark temizleme → S3 | S3 tek kopya; çıktıda küresel sıra garantisi yok | Checkpoint ile yeniden başlatma belirli kesme senaryosunda denendi | 14.987 geçerli tekil olay eşleşti; her arızada tam bir kez garantisi değil |
| S3 → Spark pencere analizi | S3 tek kopya; olay zamanı sırası garanti değil | S3 okunamazsa analiz ilerlemez; servis durdurma deneyi yapılmadı | 5 dk/1 dk pencere, 10 dk watermark; geç olaylar eksik kalabilir |
| Spark pencere analizi → ES | ES tek düğüm, replika 0; belgeler pencere/yol kimliğiyle güncellenir, çıktı sırası garanti değil | ES durduğunda yazma hata verdi; kontrollü yeniden başlatmada 15 ve 155 özet referansla eşleşti | Kısmi bulk, uzun kesinti ve tüm hata anları denenmedi |
| ES → sorgu | ES'in mevcut verisi okunur; bayatlık ve geçicilik bilgisi istemcide işaretlenir | ES yokken istemci yanıt veremez | Son sonucu önbellekten sunan erişilebilirlik hedefi uygulanmadı |
| Üretici → ham S3 | SeaweedFS `replication=000`; JSONL nesnesi içinde yazılan satır sırası, nesneler arası garanti yok | Depoya erişim yoksa yazma tamamlanamaz; S3 servis kesintisi denenmedi | Tek kopya; üretimde çoğaltma hedefi |
| Ham S3 → Spark toplu | S3'te tek kopya; Spark dosyalar arası sıra garanti etmez | Okuma erişim hatası nedeniyle iş başarısız olabilir; servis durdurma deneyi yapılmadı | Tek depoya bağımlılık |
| Spark toplu → Delta | SeaweedFS tek kopya; sonuç sırasız | Önceki atomiklik deneyinde Delta eski tutarlı sürümü korudu; düz Parquet kısmi sonuç gösterdi | Tek makine ve belirli kesme anları; S3 servis durdurma deneyi yapılmadı |
| Delta → Python grafik | Delta/S3 tek kopya; toplulaştırma sırasız, grafik sonuçta sıralanır | S3 erişilemezse yeni okuma başarısız olabilir; önce üretilmiş yerel grafik dosyası ayrıca bulunabilir | Önceden üretilmiş grafik canlılık garantisi vermez |

Alım için tutarlılık, sunum için erişilebilirlik bir **üretim hedefidir**; kararın PACELC gösterimi alım PC/EC, sunum PA/EL'dir. Tek düğümlü yerel kurulum ağ bölünmesine dayanıklılık veya sonucun önbellekten sunulmasını kanıtlamaz. 71 bölüm tek bölümlü ön ölçümden doğrusal kapasite tahminidir, 100.000 olay/s tam hat kapasitesi doğrulanmadı. Sıcak bölüm 20.038 mesajlık deneyde ortalamanın 8,21 katıdır; `adim-06.md` kırılma değerlendirmesine bakınız.

## Güvenlik ve onay

Yerelde Kafka PLAINTEXT, Elasticsearch güvenliği kapalı ve ham S3 erişim/şifreleme kontrolleri üretim düzeyinde değildir. Çok düğüm, TLS, kimlik doğrulama, yetkilendirme ve şifreleme üretim hedefleridir; uygulanmış gibi değerlendirilmez. Kişisel veri sınırları `adim-07.md` dosyasındadır. Üretim topolojisi doğrulaması yapılmadı.

## Ayrıntılı bileşenler ve veri katmanları

| Bileşen ve yerel sürüm | Gerçek yapılandırma / görev |
|---|---|
| Kafka 4.0.0, confluent-kafka/librdkafka 2.6.1 | Tek broker, KRaft; `web-loglari` 71 bölüm, RF=1. Anahtar `ip+yol_norm`, üretici `acks=all` ve idempotent. Bölüm içi sıra var, bölümler arası yok. |
| Spark 3.5.3 / Java 17, Delta Lake 3.2.1, hadoop-aws 3.3.4 | Yerel `local[*]`, sürücü 1 GiB, shuffle 8; tek makinenin CPU, bellek ve diski sınırlayıcıdır. Akışta tekrar ayıklama watermark ile sınırlıdır. |
| SeaweedFS 4.48, S3 API | Ham: `s3a://ham/log/tarih=.../` ve boyut tablosu `s3a://ham/boyut/log/`; işlenmiş: `s3a://islenmis/` ve `s3a://islenmis/z8/<deney>/olaylar`; tablolar: `s3a://tablolar/`. Yerel çoğaltma `000`. |
| Delta tabloları | `s3a://tablolar/log_olay`, `s3a://tablolar/log_karantina`, `s3a://tablolar/log_t1_saat`, `s3a://tablolar/log_t2_hata_yol`; toplu veri Delta v2'ye ulaşmıştır. |
| Elasticsearch 8.15.3 | `z6z9-es01-oran` ve `z6z9-es01-yollar` özetleri; `dynamic: strict`, tarih `date`, yol `keyword`, sayı `long`, oran/süre `double`, eşik `boolean`. `yol_norm` metin alt alanında `standard` analizör; kesin eşleşme ve toplama ana `keyword` alanında. |
| Python | Üretici/araçlar Python 3.12.16; güncel Z10 grafikleri Windows Python 3.12 ve Matplotlib 3.10.0 ile. |
| Kibana 8.15.3 | ES pencere özetlerinden 5xx oranı, %15 eşik, en yavaş yollar, durum kodu bilinen trafik ve tazelik. İsteğe bağlı `pano` profili; [adım 11](adim-11.md). |

## Yerel kurulum ve üretim hedefi

| Yerel sınırlama | Önerilen üretim hedefi; doğrulanmış uygulama değil |
|---|---|
| Tek Kafka broker, RF=1 | En az 3 broker, RF=3, `min.insync.replicas=2`, `acks=all`; ISR yetersizse yazmayı reddetme |
| Tek SeaweedFS düğümü ve `replication=000` | Çok düğümlü çoğaltma veya çok bölgeli nesne deposu; TLS ve yetki denetimi |
| Tek ES düğümü, replika 0 ve güvenlik kapalı | Çok düğüm, replika, kimlik doğrulama ve TLS; arama önbelleği ve bayatlık davranışı ayrıca tasarlanır |
| Spark yerel 1 GiB sürücü | Dağıtık Spark kaynakları ve durum deposu, gerçek iş yüküyle kapasite ölçümü |

Bu öneriler tek makinedeki deney sonuçlarından çıkarılmış tasarım hedefleridir; çoğaltma, ağ bölünmesi ve üretim gecikmesi ayrıca doğrulanmalıdır. Akıştaki iki checkpoint ve deterministik ES belge kimliği belirli tekrar denemelerini destekler, tüm hata anlarında uçtan uca exactly-once garantisi kanıtlanmış değildir.
