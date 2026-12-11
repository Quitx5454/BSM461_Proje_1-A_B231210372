# BSM 461 BÜYÜK VERİYE GİRİŞ

## 1. Kapak ve senaryo kartı

**Web Sunucu Log Analizi ve Pano**

Sakarya Üniversitesi · Bilgisayar Mühendisliği

Ders: BSM 461 — Büyük Veriye Giriş · Öğretim üyesi: Dr. Öğr. Üyesi Sümeyye Kaynak

Şablon 1 · Şube 1-A · Grup kodu B231210372 · Teslim tarihi: 11 Aralık 2026

| Grup üyesi | Öğrenci numarası |
|---|---|
| Osman Oğuzhan Kırık | B231210372 |
| Belkıs Nilay Yılmaz | B231210376 |
| Zekiye Nur Kırat | B231210388 |

Depo: https://github.com/Quitx5454/BSM461_Proje_1-A_B231210372
Teslim etiketi commit kimliği: **BEKLİYOR — teslim etiketi oluşturulduğunda grup tarafından yazılacak.**

| Senaryo | Değer |
|---|---|
| Sistem | E-ticaret sitesi web sunucuları |
| Ortalama / tepe hız | 25.000 istek/s / 100.000 istek/s (4 kat) |
| Uyarı süresi / kayıp sınırı | En çok 600 s / geç kalıp sayıma girmeyen en çok %1 |
| Geç veri | Olayların %5'i en fazla 10 dakika gecikir |
| Ham veri saklama hedefi | 365 gün |
| Servis sorgusu hedefi | p99 en çok 50 ms |

**İnceleme taslağı:** Mimari şemanın üç üye tarafından onaylandığı kullanıcı tarafından bildirildi. Bağımsız küçük veri testi yapıldı; nihai rapor, YZ ve bireysel katkı beyanı onayları ile teslim commit kimliği bekliyor. Bu alanlar tamamlanmadan belge nihai teslim olarak kabul edilmemelidir. [K1, K19]

## İçindekiler

1. Kapak ve senaryo kartı — 1

2. Özet ve giriş — 3

3. Mimari ve garanti tablosu — 4

4. Ölçek ve eşik kararı — 5

5. Depolama — 6

6. Bölümleme, çoğaltma ve tutarlılık — 7

7. Toplu hat — 8

8. Akış hattı — 9

9. Servis deposu, arama ve pano — 10

10. Veri kalitesi ve bulgular — 12

11. Bu sistem nerede kırılır? — 14

12. Yapay zekâ kullanım beyanı — 16

Sonuç ve senaryo hedefleri — 17

Kaynakça — 18

Ek A. Veri sözlüğü — 19

13. Katkı beyanı ve grup onayı — 20

## 2. Özet ve giriş

Proje, sentetik web loglarını Kafka üzerinden alan, Spark Structured Streaming ile temizleyen ve pencereleyen; S3 uyumlu SeaweedFS, Delta Lake ve Elasticsearch kullanan bir büyük veri hattıdır. Toplu analizler günün saatine göre trafik değişimini ve en çok 5xx üreten yolları; akış analizleri son beş dakikada 5xx oranının %15'i aşıp aşmadığını ve en yavaş yolları yanıtlar. Kibana, Elasticsearch pencere özetlerini tamamlayıcı bir panoda gösterir.

Üç bulgu öne çıkar: güncel Delta v2'de 3.206.125 temiz kayıt vardır; 71 bölümlü örnekte en dolu Kafka bölümü ortalamanın 8,21 katına ulaşmıştır; küçük tek istemcili ES deneyinde üç sorgunun p99 gecikmesi 20,66 / 8,88 / 15,33 ms olup senaryonun 50 ms hedefinin altında kalmıştır. Bunlar aynı koşullarda tüm üretim yükünü kanıtlamaz. Mac-M2-16GB ve Windows-Yerel ölçümleri ayrı kaydedilmiştir; makinelerin süreleri karşılaştırılmaz. [K2, K3, K4]

### Giriş

E-ticaret sunucularının yoğun logları, hataların erken tespiti ve hizmet hızının değerlendirilmesi için hem geçmişe dönük hem de sürekli analiz gerektirir. Bu projede batch hattı saatlik trafiği ve en çok hata üreten yolları; akış hattı son beş dakikadaki 5xx oranını ve en yavaş yolları inceler. Amaç, senaryo hedeflerini yerel ortamda değerlendirirken ölçülen sonuçları üretim ölçeğindeki doğrulanmamış hedeflerden ayırmaktır.

## 3. Mimari ve garanti tablosu — Z0

[[MIMARI]]

**Şekil 1.** Gerçek yerel veri yolları. Kafka'dan ham S3'e çalışan bir köprü veya Delta'dan Elasticsearch'e otomatik aktarım kurulmuş gibi gösterilmemiştir.

**Şema açıklaması:** Üst sıra akış hattıdır: JSON → Kafka (71 bölüm, RF=1, anahtar IP+yol) → Spark Structured Streaming (temizleme, tekrar ayıklama ve HMAC) → S3 temiz Parquet → pencereli analiz → Elasticsearch → Kibana. Akış aşamaları checkpoint kullanır. Alt sıra toplu hattır: üretici → S3 ham JSON → Spark Batch (karantina, temizleme ve birleştirme) → Delta tabloları → Python grafikleri. Karantina ayrı Delta tablosudur. Bileşen sürümleri ve yerel sınırlar aşağıdadır.

Yerel bileşenler Kafka 4.0.0, Spark 3.5.3, Delta Lake 3.2.1, SeaweedFS 4.48, Elasticsearch ve Kibana 8.15.3'tür. Akışta `ip+yol_norm` anahtarlı Kafka olayı temizlenir, tekrar ayıklanır ve IP maskelendikten sonra S3 Parquet'e yazılır; ikinci Spark işi bu veriden pencere özetleri üretir. Toplu üretici ham JSONL'yi ayrı yoldan S3'e yazar; Spark boyut tablosuyla birleştirip Delta tabloları oluşturur. Kibana ES'teki pencere özetlerini okur. [K5, K6]

| Bağlantı | Yerel kopya ve sıra | Kesinti / sınırlama |
|---|---|---|
| Üretici → Kafka | RF=1; sıra aynı bölüm içinde | Tek broker kaybına dayanıklı değil; `acks=all` çoğaltma sağlamaz. |
| Kafka → Spark → S3 | S3 tek kopya; olay zamanı sıralı değil | Checkpoint ile belirli bir kesme anı denendi; tüm hat için tam bir kez kanıtlanmadı. |
| S3 → akış → ES | ES tek düğüm, replika 0; deterministik özet kimliği | ES kesintisinde yazma hata verdi; belirli tekrar denemesinde referanslar eşleşti. |
| ES → sorgu/pano | Son bilinen indeks verisi; sonuçlar geçici işaretlenir | ES kapalıyken bu istemcide önbellekten sunum yoktur. |
| Ham S3 → Spark → Delta | SeaweedFS `replication=000`; Spark genel sıra vermez | Delta belirli kesmelerde eski tutarlı sürümü korudu; S3 servis durdurması ayrıca denenmedi. |

**Tablo 1.** Yerel garantiler. Üretimde RF=3, ISR≥2, çok düğüm ve güvenlik önerilir; yerelde uygulanmamıştır. Alımda tutarlılık, sunumda erişilebilirlik hedeflenir; yerel tek düğüm kesintisiz sunum sağlamaz. Üç üyenin mimari onayı kullanıcı tarafından bildirildi. [K5]

## 4. Ölçek ve eşik kararı — Z1

Senaryo ortalama 25.000 olay/s ve dört kat tepeyle 100.000 olay/s belirtir. Üç milyon ham kayıtta olay başına ortalama 179,05 B ölçülmüştür. Ortalama hızla 25.000 × 179,05 × 86.400 yaklaşık 386,75 GB/gün; 365 günde yaklaşık 141,16 TB ham JSON hesaplanır. Ölçülen zstd/JSON oranı 0,0753 ile yılda yaklaşık 10,63 TB Parquet tahmin edilir. Bunlar senaryo ve ölçümden türetilmiş hesaplardır, üretilmiş 365 günlük veri değildir. [K1, K7]

| Ölçek | Tepe olay/s | Yıllık JSON | Yıllık zstd Parquet |
|---|---:|---:|---:|
| 1× | 100.000 | 141,16 TB | 10,63 TB |
| 10× | 1.000.000 | 1.411,63 TB | 106,32 TB |
| 100× | 10.000.000 | 14.116,30 TB | 1.063,21 TB |

**Tablo 2.** Ondalık birimlerle kapasite tahmini. Alım ve akış tepeye, depolama ortalamaya göre planlandı. Bir makine yerine dağıtık depolama/işleme önerilir. Dersin H1 eşik tablosuyla karşılaştırma doğrulanmadığından bu karar makine kaynakları ve hacim üzerinden yapılan açık bir değerlendirmedir. [K7]

## 5. Depolama — Z2, Z4, Z7

Mac-M2-16GB üzerinde aynı 3.000.000 ham kayıtta JSON ve Parquet biçimleri ölçüldü. Dosyalar tarih bölümüne ayrıldı; zstd, snappy'den daha küçük olduğu ve dönüşümlü okuma deneyinde büyük bir hız farkı görülmediği için seçildi. Üç tekrarlı ilk sorgu ölçümleri aynı makinedeki farklı biçimleri karşılaştırır. [K8]

| Biçim | Toplam boyut | Aynı sorgu ortalaması |
|---|---:|---:|
| JSON, elle şema | 540.158.510 B | 1,010 s |
| Parquet snappy | 48.852.647 B | 0,310 s |
| Parquet zstd | 40.683.645 B | 0,269 s |
| Parquet gzip | 40.908.672 B | 0,249 s |

**Tablo 3.** Mac-M2-16GB; 3.000.000 ham satır; biçim ölçümleri. Kodek okuma sırası döndürülerek de sınandı: snappy/zstd/gzip için bir sorguda 0,302 / 0,297 / 0,283 s; fark ölçüm saçılımı içinde değerlendirildi. Açıklama planlarında `PushedFilters` ve `ReadSchema` görüntülendi; Parquet sütun seçimine olanak sağlar. Tarih başına birleştirme örneğinde 112 dosya 14'e indi; Q1 0,409 s'den 0,221 s'ye düştü. Gerçek ölçekte gün başına tek dosya boyut nedeniyle ayrıca gözden geçirilmelidir. [K8, K9]

Toplu temiz veri `s3a://tablolar/log_olay`, karantina `log_karantina`, sorgu özetleri `log_t1_saat` ve `log_t2_hata_yol` Delta tablolarındadır. İlk sürüm v0'da 2.992.373 temiz kayıt, ek partiden sonra v1'de 3.206.125 kayıt; OPTIMIZE sonrası v2'de aynı sayıda kayıt vardır. Z7 deneyinde Delta yazması kesildiğinde önceki 3.000.000 satırlı deney sürümü 4/4 kesmede sağlam kaldı; çıplak Parquet commit ortasında 642.855 satırla (%21,4) eksik sonuç gösterebildi. Bu atomiklik bulgusu belirli deney kesmelerine aittir; S3 servis kesintisi testi değildir. [K10]

## 6. Bölümleme, çoğaltma ve tutarlılık — Z3

Mac verisinde sekiz bölüme Spark hash dağıtımında yalnız `ip` kullanımı en dolu/ortalama oranını 2,522, `ip+yol_norm` 1,460 yaptı. Alternatif tuzlama daha dengeli dağılım sağlayabilir ancak aynı IP/yol için sıra korunmasını zorlaştırır; grup bileşik anahtarı seçti. Daha sonra Windows-Yerel 71 bölümlü Kafka denemesinde 20.038 mesajın 2.317'si en dolu bölüme düştü: 2.317 ÷ (20.038 / 71) = 8,21. Bu hâlâ sıcak bölüm riskidir. [K8, K3]

Tek broker, tek Kafka kopyası ve tek SeaweedFS düğümü yerel kitin sadeleştirmeleridir. `acks=all` ve idempotent üretici tekrar denemelerinde yardımcı olur ama RF=1 ile broker kaybına dayanıklılık vermez ve aynı içeriğin bağımsız gönderimlerini tekilleştirmez. Üretim hedefi üç broker, RF=3 ve en az iki eşzamanlı kopyadır; kurulmamış ve ağ bölünmesi altında doğrulanmamıştır. PACELC hedefi alımda PC/EC, sunumda PA/EL'dir; mevcut ES istemcisi kesintide önbellekten sonuç sunmaz. [K5, K3]

## 7. Toplu hat — Z5

Spark ham şemalı JSON'u okur; olay zamanı, IP veya yöntem eksik/geçersiz ise satırı karantinaya ayırır. Tam kaydı esas alarak tekrarları ayıklar, sayısal yol parçalarını `{id}` biçimine getirir, `ip_bilgisi` ile sol birleştirme yapar, IP'yi HMAC-SHA256 ile maskeler ve ham IP sütununu temiz tablodan çıkarır. T1 Türkiye saatine göre trafik, T2 normalleştirilmiş yola göre 5xx analizidir. Durum kodu null ise oran paydasına girmez. [K10, K11]

Mac üzerinde 3.000.000 ham satırla broadcast join açık ve kapalı üçer tekrar karşılaştırıldı. T2 zinciri ortalaması sırasıyla 4,271 s ve 4,694 s; açık planda `BroadcastHashJoin`, kapalı planda `SortMergeJoin` gözlendi. Shuffle Exchange sayısı 3 ve 5 olarak raporlandı; sonuçlar aynıydı. Örnek planlarda hash bölümleme groupBy için, sıralama Exchange'i sıralı sonuç için gerekir. Spark UI ve planlar `kanit/` içindedir. Ölçüm bu tek makinenin deney koşuluyla sınırlıdır. [K10, K12]

**Explain örnekleri:** Açık plan `BroadcastHashJoin LeftOuter BuildRight (10)`; kapalı plan `SortMergeJoin LeftOuter (13)` ve ek `Exchange` işlemleri içerir. Bunlar aynı sonuç için farklı fiziksel yürütme stratejileridir. [K12]

![Spark UI](kanit/spark-ui-1.png)

**Şekil 2.** Spark UI ekranı, Mac-M2-16GB toplu hat kanıtı. [K12]

## 8. Akış hattı — Z8

Kafka `web-loglari` konusu yerelde 71 bölüm ve RF=1 ile kuruldu. Bölüm sayısı, tek bölüm temizleme/S3 yazma hızının üç tekrar ortalamasından türetildi: 100.000 / 1.412,81 ≈ 70,78; yukarı yuvarlayınca 71. Bu doğrusal ve eşit dağılım varsayan **başlangıç tahminidir**; 100.000 olay/s uçtan uca kapasite ölçülmemiştir. İki pencere sorgusu ayrı tüketim yaptığı için hızları toplanmaz. [K3]

Akış beş dakikalık pencereyi her dakika günceller; 10 dakika watermark ve %15 5xx uyarı eşiği kullanır. Tekrar ayıklama tam kayıt üzerinden ve watermark kapsamındadır; olay kimliği bulunmadığından aynı içeriğe sahip ayrı gerçek olaylar ayırt edilemez. ES belge kimliği pencere ve yoldan türetilir. Checkpoint ve idempotent yazma belirli tekrar denemelerini destekler; her olayı ve her arıza anını kapsayan uçtan uca exactly-once veya genel at-least-once garanti kanıtlanmamıştır. [K3, K13]

**Uyarı gecikmesi:** Windows-Yerel hafif yükte tek denemede 19:31–19:36 UTC penceresinin ilk sonucu, pencere bitişinden 36,851 saniye sonra kaydedildi. 972 durum kodu bilinen isteğin 37'si 5xx idi (%3,807); %15 eşik aşılmadı. Bu tek ölçüm 600 saniyenin altındadır; tepe yükte uçtan uca uyarı garantisi değildir. [K3]

| Geç veri / watermark | Gözlem — Windows-Yerel |
|---|---|
| %5, 10 dk | 14.987 geçerli tekil olay ve 14.987 temiz S3 kaydı; net fark 0 |
| %30, 10 dk | 14.990 geçerli tekil olay; sonradan Kafka/S3 `exceptAll` karşılaştırmasında eksik 0, fazla 0 |
| %5, 2 dk | 356 / 14.987 (%2,375) tekil olay eksik |
| %30, 2 dk | 2.184 / 14.990 (%14,570) tekil olay eksik |

**Tablo 4.** 30 saniyelik üretim deneyleri; 10 dakikalık testte eksik görülmemesi genel kayıpsızlık garantisi değildir. `%30` için mevcut S3 çıktısı ayrı checkpoint ile yeniden okununca 16 oran ve 203 yol penceresi toplu referansla eşleşti. Bu tekrar orijinal olay geliş sırasını yeniden oynatmaz. S3 yeniden başlatma deneyinde ilk parti commit öncesi kesilerek 14.987 tekil olayda eksik/fazla 0 bulundu; başka kesme anları genellenmez. [K3, K13]

## 9. Servis deposu, arama ve pano — Z6, Z9

Elasticsearch, olayları değil pencere başına oran ve yol özetlerini saklar. Oran, yol arama ve yavaş yollar sorguları için hedef p99 ≤50 ms'dir. Tek ES düğümü üzerinde 15 oran ve 155 yol belgesiyle; her sorguda 20 ısınma ve 300 seri isteğin ardından istemci tarafı p99, sırasıyla 20,66 / 8,88 / 15,33 ms ölçüldü. Yüksek eşzamanlılık, büyük indeks veya gerçek istemci ağı sınanmadı. [K4]

Mapping `dynamic: strict` ile beklenmeyen alanı reddeder; pencere ve yayın zamanı `date`, yol `keyword`, sayılar `long`, oran/süre `double`, eşik `boolean`dır. `yol_norm` tam eşleşme/toplama için keyword, isteğe bağlı metin alt alanında `standard` analizör kullanır. Bir yol araması ve `terms`/`avg` toplaması gerçekleştirildi. Özet model ham IP içermez, ancak tekil ham olay aramasını da sağlamaz. [K4]

**Gerçek arama:** `z6z9-es01-yollar` indeksinde `yol_norm=/api/arama` ve `window.end=2026-12-10T19:40:00.000Z` için `bool.filter` ve iki `term` koşulu kullanıldı. Bir belge bulundu: 59 istek, ortalama 185,45 ms, yaklaşık p95 675,7 ms. [K4]

`{"size":10,"query":{"bool":{"filter":[{"term":{"yol_norm":"/api/arama"}},{"term":{"window.end":"2026-12-10T19:40:00.000Z"}}]}}}`

**Gerçek toplama:** Aynı pencere için `terms(yol_norm)` gruplaması ve `avg(ortalama_ms)`, ortalama süreye göre azalan sıralamayla çalıştırıldı. İlk iki sonuç `/api/arama`: 185,45 ms ve `/hesabim`: 117,12 ms; her grupta bir pencere özeti belgesi vardır. Değerler olayların tüm zamanlardaki sıralaması değildir. [K4]

`{"size":0,"query":{"term":{"window.end":"2026-12-10T19:40:00.000Z"}},"aggs":{"yollar":{"terms":{"field":"yol_norm","size":20,"order":{"ortalama_sure":"desc"}},"aggs":{"ortalama_sure":{"avg":{"field":"ortalama_ms"}}}}}}`

Yönergenin Şablon 1 pano ifadesini tamamlamak için mevcut ES özetlerini kullanan Kibana 8.15.3 panosu eklendi. Hata oranı, %15 eşik, durum kodu bilinen trafik ve son pencerenin yavaş yolları gösterilir. Grafikteki örtüşen pencereler toplanarak tekil trafik bulunmaz; üstteki zaman/KQL filtresi Vega sorgularına uygulanmaz. Pencere bitişi veya yayın zamanı 600 saniyeden eskiyse bayat; kesinleşme bilgisi bulunmadığından sonuç geçici gösterilir. ES kapalıyken önbellek yoktur. Bağımsız ortamda beş pano nesnesi API ile içe aktarıldı; arayüzden içe aktarma denenmedi. [K6, K19]

![Kibana panosu](kanit/adim11-kibana-pano-teslim.png)

**Şekil 3.** Kibana panosu, eski pencere verisini bayat ve kesinleşmesi bilinmeyen olarak gösterir. Ekran Windows-Yerel ortamından alınmıştır. [K6]

## 10. Veri kalitesi ve bulgular — Z10

İlk 3.000.000 ham kayıt örneğinde alan bazlı kusurlar ve uygulanan işlem Tablo 5'tedir; kusurlar aynı satırda bulunabileceği için satırlar toplam kusurlu sayısı olarak toplanmaz. Karantinada IP varsa maskelenir ve ham IP sütunu atılır; diğer alanlar kalabilir. Akışta zorunlu alanı eksik olaylar filtrelenir, ayrı akış karantinası yoktur. [K10, K11]

| Kusur | Ham sayı | İşlem |
|---|---:|---|
| IP eksik/null | 872 | Karantina |
| Yöntem eksik/null | 818 | Karantina; IP maskelenir |
| Yol / durum / süre eksik-null | 889 / 928 / 876 | Null bırakılır; ilgili analiz kuralı uygulanır |
| Bayt / ajan eksik-null | 875 / 891 | Null bırakılır |
| Olay zamanı eksik/geçersiz; boş metin/tip hatası | 0 | Bu örnekte gözlenmedi; geçersiz olay zamanı karantinaya alınır |
| Tam kayıt fazla kopyası | 5.942 | 5.937 temiz taraftan ayıklanır; 5 karantinada kalır |

**Tablo 5.** İlk 3.000.000 ham kayıt; Mac deneyinin alan bazlı sayımları. Ek partide 126 karantina, 407 temiz tarafta tekrar ve 213.752 temiz ek kayıt raporlandı. [K10, K11]

Gerçek IP bir kişiyle ilişkilendirilebiliyorsa kişisel veri niteliği taşıyabilir. Ham Kafka anahtarı ve ham S3 IP içerir; temiz veride HMAC ile takma adlandırma yapılır. Bu işlem anonimleştirme değildir. Tekrar ayıklama checkpoint'i ham alanlar içerebilir. 365 gün saklama senaryo hedefidir; yerelde erişim kısıtı, şifreleme ve otomatik silme üretim düzeyinde uygulanmış değildir. Anahtar döndürme, yetkili saklama ve sızıntı sonrası müdahale Adım 7'de **önerilen politika** olarak açıklanır. [K11, K17]

![Güncel saatlik trafik](kanit/adim07-g1-guncel.png)

**Şekil 4.** Delta v2'de günlük ortalama saatlik istek en yüksek TR saatiyle 19'da 18.258,43; en düşük 03'te 1.404,07'dir. [K11]

![Güncel 5xx yol grafiği](kanit/adim07-g2-guncel.png)

**Şekil 5.** `/urun/{id}` 82.552 adet 5xx ile ilk sıradadır; yolun %6,697 hata oranı, genel %6,681 oranına yakındır. Yüksek hata sayısı tek başına yüksek hata oranı anlamına gelmez. [K11]

## 11. Bu sistem nerede kırılır? — Z11

En az üç kırılma noktası tetikleyici, gözlem, tespit ve öneriyle değerlendirilmiştir. Ölçülmüş sonuçlar ile beklenen etkiler ayrılmıştır. Windows-Yerel ve Mac-M2-16GB süreleri karşılaştırılmamıştır. [K14]

| Kırılma | Gözlem ve etki | Tespit ve öneri |
|---|---|---|
| Kafka sıcak bölüm | En dolu bölüm 8,21 kat; lag riski | Bölüm lag'ı izlenir; tuzlama sıra bedeliyle değerlendirilir. |
| Geç veri | 2 dk watermark ile %2,375 ve %14,570 eksik | Tekil fark ve watermark sayacı; 10 dk daha fazla durum tutar. |
| ES kesintisi | Yazma hata verdi; yeniden başlatmada 170 belge eşleşti | Checkpoint ve belge karşılaştırması; toparlanma süresi bilinmiyor. |
| Parquet yarım yazma | 642.855 satırlık kısmi sonuç; Delta eski sürümü korudu | Satır sayısı ve history; Delta metadata maliyeti. |
| S3 healthcheck | IPv6 çözümlemesi unhealthy durumuna yol açtı | Healthcheck incelenir; 127.0.0.1 kullanıldı; veri kaybı gösterilmedi. |

**Tablo 6.** Ölçülen gözlem ile olası etki ayrılır; ayrıntılar aşağıdadır. [K14]

### 11.1 Kafka sıcak bölümü ve geç veri

**Tetikleyici:** Aynı bileşik anahtarın yoğun kullanılması. **Gözlem:** 71 bölümlü küçük deneyde en dolu bölüm ortalamanın 8,21 katıdır. **Beklenen etki:** gecikme ve bölüm lag'ı büyüyebilir; 100.000 olay/s'te doğrudan kayıp ölçülmedi. **Tespit:** bölüm ofset farkı, giriş/işleme hızı ve watermark sayaçları izlenir. **Öneri:** anahtarı koruyan ölçekleme veya sıralama bedeli kabul edilirse tuzlama ölçülür; aynı sıcak anahtar sadece bölüm sayısı artırılarak dağıtılamaz. [K3, K14]

**Tetikleyici:** Olayların seçilen watermark'tan daha geç gelmesi. **Gözlem:** 2 dakika watermark %5 geç veri testinde %2,375, %30 testinde %14,570 tekil olayı kaçırdı; 10 dakika deneyinde temiz S3 sayısında eksik görülmedi. **Etki:** uyarı oranı eksik hesaplanabilir. **Tespit:** `numRowsDroppedByWatermark`, tekil kaynak-çıktı farkı ve olay gecikmesi. **Öneri:** 10 dakika seçildi; daha fazla durum belleği ve sonuçların daha uzun değişebilmesi bedeli vardır. [K3]

### 11.2 Gerçek Elasticsearch kesintisi

**Tetikleyici ve gözlem:** Kullanıcı onayıyla ES, Spark'ın HTTP yazma isteğinden hemen önce durduruldu. İlk yazma `URLError: Name or service not known` ile başarısız oldu. Servis geri açılıp aynı checkpoint ile tekrar çalıştırılınca 15 oran ve 155 yol belgesi referanslarla eşleşti; eksik, fazla ve içerik farkı sıfırdı. **Tespit:** Spark hatası, ES sağlık durumu ve belge kimliği/içeriği karşılaştırması. **Öneri:** checkpoint'ten yeniden başlatma ve deterministik kimlikle yazma; üretimde çok düğüm ve replika ayrıca ölçülmelidir. [K14]

İlk kontrol otomasyonundaki `_refresh` isteği HTTP 400 verdi ve süreler kaydedilemedi. Düzeltilmiş yardımcılar mevcut deney indekslerinde kesinti tekrar edilmeden bağımsız sınandı. **Düzeltilmiş kesinti otomasyonu uçtan uca tekrar çalıştırılmadı; toplam toparlanma süresi bilinmiyor.** Kısmi bulk kabulü, uzun kesinti ve her arıza anında tam bir kez işleme sınanmadı. [K14]

[[PAGEBREAK]]

### 11.3 Nesne deposu ve yarım yazma

**Tetikleyici:** Toplu yazmanın commit sırasında kesilmesi. **Mac gözlemi:** Çıplak Parquet klasörü 642.855 satırlık kısmi sonucu hata vermeden sunarken Delta deneme tablosu önceki tutarlı sürümü korudu. **Etki:** eksik veri tam rapor gibi sunulabilir. **Tespit:** dosya/satır sayısı, iş hata kaydı ve Delta history. **Öneri:** Delta işlem günlüğü ve sürüm kontrolü; metadata ve depolama maliyeti vardır. Deneyde S3 servisi durdurulmadı; o arıza için sonuç uydurulamaz. [K10, K14]

**Gerçek kurulum sorunu:** SeaweedFS healthcheck'i `localhost` üzerinden IPv6 adresine çözülünce servis unhealthy görünmüş, bağlı servisler başlamamıştı. Healthcheck `127.0.0.1` ile düzeltilmiştir. Bu olayda veri kaybı gösterilmedi. Yerel ES/Kibana güvenliği de kapalıdır; gerçek kişisel veri için güvenlik ve erişim kontrolleri uygulanmadan üretim uygunluğu iddia edilemez. [K14]

## 12. Yapay zekâ kullanım beyanı — Z12

**Claude Code:** Depodaki ilk aşama kayıtlarına göre ortam kurma, veri tanıma, ölçek ve toplu hat adımlarında kod, analiz ve rapor parçalarının hazırlanmasında kullanılmıştır. **OpenAI Codex:** Windows-Yerel devamında Z8 akış, Z6/Z9 servis ve arama, Z11 deney/inceleme, Z10/Z0 belge, Kibana panosu, kanıt denetimi ve bu rapor taslağının hazırlanmasında kullanılmıştır. Araçlar kod ve metin taslakları ile hesap/kontrol işlemlerinde kullanıldı; tüm ölçümler ilgili deney kanıtlarına dayanır. Bu beyanın kapsamı ve üyelerin nihai incelemesi grup tarafından onaylanmalıdır. [K2, K3, K4, K6, K14]

**ChatGPT:** Teknik mentorluk, kavram açıklama, mimari karar değerlendirme, hata analizi, istem hazırlama ve rapor incelemede kullanıldığı kullanıcı tarafından bildirildi. Beyanın kapsamı grup tarafından doğrulanmayı bekler.

Mimari seçimler ve sonuçların savunulması grup üyelerinin sorumluluğudur. Yapay zekâ kullanımı, denenmemiş bir testin veya üretim özelliğinin uygulanmış gösterilmesi için gerekçe değildir. Üç üye bu metni ve tüm sayıları teslim öncesinde kontrol etmelidir.

## Sonuç ve senaryo hedefleri

Batch hattı trafik ve hata üreten yolları, streaming hattı 5xx eşiği ve yavaş yolları mevcut deney verisi üzerinde yanıtladı. Delta sürümleme ve pencere özetleri yeniden üretim ve sorgulama sağlar; sıcak bölüm, tek düğüm ve gerçek tepe yükün sınanmamış olması temel sınırlardır. Gelecekte çok düğümlü kurulum, sıcak anahtar yönetimi, güvenlik ve tepe yükte kapsamlı ölçüm değerlendirilmelidir.

| Hedef | Sonuç ve kapsam | Durum |
|---|---|---|
| 100.000 olay/s tepe | 71 bölüm doğrusal hesap; uçtan uca ölçüm yok | Doğrulanmadı |
| 600 saniye uyarı | 36,851 s; hafif yükte tek ilk pencere | Örnek altında; tepe doğrulanmadı |
| En fazla %1 kayıp | 2 dk ile %2,375 / %14,570; 10 dk örneklerinde eksik görülmedi | Yalnız deney koşullarında |
| p99 en çok 50 ms | 20,66 / 8,88 / 15,33 ms; küçük indeks, seri istemci | Ölçülen koşullarda karşılandı |
| 365 gün ham veri | Senaryo hedefi; otomatik saklama ve silme yerelde yok | Üretim hedefi, uygulanmadı |

**Tablo 7.** Hedefler, ölçümlerin kapsamı ve mevcut uygulama durumu. [K1, K3, K4]

### Bağımsız kurulum ve küçük veri testi

Zekiye Nur Kırat, Windows 11 üzerinde `8565e76` sürümünü ayrı ortamda sınadı: servisler, Kafka akışı, Elasticsearch sorguları ve Kibana panosu küçük veriyle çalıştı. Tek günlük 10.000 ham olayla ilk batch denemesinde standart sapma NULL olduğundan `round()` hata verdi. `3a706aa` düzeltmesi NULL değeri boş bırakır; sonrasında aynı veriyle yalnız batch tekrarlandı ve çıkış kodu 0, temiz 9.972, karantina 8, ayıklanan tekrar 20 olarak kaydedildi. Akış, ES ve Kibana düzeltmeden sonra tekrar edilmedi. Kibana nesneleri arayüz yerine API ile aktarıldı. Bu işlev testi kapasite veya performans hedefini kanıtlamaz; ilk hata ve ham çıktılar korunmuştur. [K19]

## Kaynakça

- [K1] `kanit/senaryo.txt` — B231210372 senaryo kartı.
- [K2] `kanit/olcumler.csv` — deney koşulları, tekrarlar ve makine etiketleri.
- [K3] `rapor-parcalari/adim-04.md`; `kanit/adim04-kafka-dagilim71.json` — akış ve bölümleme deneyleri.
- [K4] `rapor-parcalari/adim-05.md`; `kanit/adim05-servis-arama.json` — servis modeli, sorgular ve p99.
- [K5] `rapor-parcalari/mimari.md` — yerel mimari ve garanti tablosu.
- [K6] `rapor-parcalari/adim-11.md`; `kanit/adim11-kibana-dogrulama.json` ve pano görüntüsü.
- [K7] `kanit/olcek-hesabi-v2.txt` — ölçek varsayımları ve hesaplar.
- [K8] `rapor-parcalari/adim-02.md`; `kanit/adim02-z2-bicim.txt` — biçim, kodek ve bölümleme.
- [K9] `kanit/adim02-z4-dosya.txt`; `kanit/adim02-explain-z2.txt` — dosya düzeni ve plan.
- [K10] `rapor-parcalari/adim-03.md`; `kanit/adim03-z7-ekle.txt`; `kanit/delta-atomik-*.txt` — toplu hat ve tablo deneyleri.
- [K11] `rapor-parcalari/adim-07.md`; `kanit/adim07-grafik-bulgular.json` — KVKK, kalite ve güncel grafikler.
- [K12] `kanit/adim03-broadcast-olcum.txt`; `kanit/explain-1.txt`; `kanit/explain-2.txt`; `kanit/spark-ui-*.png`.
- [K13] `rapor-parcalari/adim-10.md`; `kanit/adim10-gec30-karsilastirma.json`.
- [K14] `rapor-parcalari/adim-06.md`; `kanit/kirilma-deneyi-elasticsearch.txt`; `kanit/adim06-son-kontrol-test.json`.
- [K15] BSM461 proje yönergesi, 27 sayfa, Şablon 1 ve Bölüm 3–10; ders materyali, depoya eklenmemiştir.
- [K16] Başlangıç kiti: https://github.com/sumeyyekaynak/bsm461-proje-kit
- [K17] KVKK Kurumu, kişisel verilerin silinmesi/yok edilmesi/anonim hâle getirilmesi yönetmeliği: https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK
- [K18] Elastic, Vega görselleştirmeleri: https://www.elastic.co/docs/explore-analyze/visualize/custom-visualizations-with-vega
- [K19] `kanit/bagimsiz-test/bagimsiz-test-sonucu.md`; `kanit/bagimsiz-test/duzeltme-sonrasi/sonuc.md` ve ilgili ham çıktılar — bağımsız küçük veri testi.

## Ek A. Veri sözlüğü ve tekrar üretimi

| Alan | Tip | Anlam / işlem ve örnek |
|---|---|---|
| `olay_zamani` | zaman | Olay zamanı; örnek `2026-12-09T11:41:23.039Z`; geçersizse karantina |
| `ip` | metin | Ham katmanda sentetik IP; temiz çıktıda HMAC takma adı |
| `yontem` | metin | HTTP yöntemi; örnek `GET`; eksikse karantina |
| `yol` / `yol_norm` | metin | İstek yolu; örnek `/urun/12` → `/urun/{id}` |
| `durum` | tamsayı | HTTP yanıtı; örnek 200; 500–599 5xx, null paydadan çıkarılır |
| `bayt` / `sure_ms` | sayı | Yanıt boyutu / süre; örnek 6026 B / 40,2 ms; eksikse null |
| `ajan` | metin | İstemci bilgisi; örnek `curl/8.4`; eksikse null |

**Tablo 8.** Log alanları. Kurulum ve çalıştırma komutları `README.md` dosyasındadır. Komutların bazıları mevcut verileri veya kanıtları değiştirebilir; ayrı boş ortam önkoşulu geçerlidir. Bağımsız küçük veri testi ve ilk batch hatası K19'da belgelenmiştir.

## 13. Katkı beyanı ve grup onayı

Bu bölüm grup tarafından doğrulanıp doldurulacaktır. Aşağıdaki dağılım kullanıcının bildirdiği teknik ve sunum sorumluluğudur; hangi işi kişinin fiilen yaptığı veya nihai onayı olarak kabul edilmez.

| Üye | Teknik ve sunum sorumluluğu | Gerçek katkı ve onay |
|---|---|---|
| Osman Oğuzhan Kırık — B231210372 | Toplu işleme ve depolama: Z1–Z5, Z7; join, Delta ve atomiklik değerlendirmeleri | **FİİLİ KATKI VE NİHAİ ONAY BEKLİYOR** |
| Belkıs Nilay Yılmaz — B231210376 | Akış ve veri mühendisliği: Kafka/Z3, Z8, geç veri, checkpoint, maskeleme ve KVKK | **FİİLİ KATKI VE NİHAİ ONAY BEKLİYOR** |
| Zekiye Nur Kırat — B231210388 | Servis, arama ve dayanıklılık: Z6, Z9, ES, Kibana ve bağımsız test | **FİİLİ KATKI VE NİHAİ ONAY BEKLİYOR** |
| Ortak | Z0, Z10 bulgular, Z11 derlemesi, Z12, rapor ve sunum | **NİHAİ RAPOR/BEYAN ONAYLARI BEKLİYOR** |

Mimari şemanın onayı kullanıcı tarafından doğrulandı. Nihai rapor, yapay zekâ beyanı ve bireysel katkı beyanları henüz üyelere onay için sunulmamıştır. Zekiye Nur Kırat'ın bağımsız küçük veri testi ve düzeltme sonrası yalnız batch tekrarı K19'da belgelenmiştir.
