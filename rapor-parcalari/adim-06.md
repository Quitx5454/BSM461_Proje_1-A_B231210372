# Adım 6 — Z11 kırılma değerlendirmesi ve gerçek kesinti deneyi

## Yapılanlar

Yönerge Adım 14 ve Z11 (PDF s. 15 ve 20) kontrol edildi: en az üç kırılma noktası ve en az bir gerçek deney istenir. Aşağıda beş nokta ve doğrudan gözlem/hipotez ayrımı yer alır. Kullanıcının onayıyla yalnızca Elasticsearch kısa süre durduruldu; diğer proje servisleri durdurulmadı, mevcut veri ve checkpoint'ler silinmedi. Z8 raporundaki Z6/Z9 çelişkisi düzeltildi. Pencere sorgusuna zaman ve bayatlık değerlendirmesi eklendi.

## Sorumlu üye

Z11 derlemesi ortak; Kafka/akış Üye C, S3 deneyleri Üye B, kapasite değerlendirmesi Üye A. Yeni Elasticsearch kesinti deneyinde OpenAI Codex kullanıldı ve durdurma kullanıcı tarafından onaylandı.

## Çalıştırılan komutlar

`python analiz/adim06_es_kesinti.py`, içinde sırasıyla `docker compose stop elasticsearch`, `docker compose start elasticsearch`, ayrı checkpoint ile `spark-submit is/akis_hat.py --asama analiz --deney z11-es-kesinti01 --girdi-deney uyari01 --esik 0.15 --es-cikti --available-now`; deneyde ilk iş yazım öncesi kontrollü bekletildi. Ayrı karşılaştırma: `docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim06_es_karsilastir.py`. Zaman durumu için `analiz/adim06_zaman_test.py` ve `analiz/adim06_sorgu_kontrol.py`; servis son kontrolü `analiz/adim06_servis_durum.py`. İlgili Docker komutları proje servisleriyle sınırlıdır.

## Ölçümler

| Deney veya önceki kanıt | Ölçülen/gözlenen sonuç | Koşul ve kapsam |
|---|---|---|
| Elasticsearch kesildi | İlk Spark yazımı `URLError: Name or service not known` ile başarısız; servis açıldıktan sonra aynı checkpoint ile iş tamamlandı | Windows-Yerel; ES HTTP isteğinden hemen önce durduruldu; kısmi bulk kabulü denenmedi |
| ES yeniden çalışma doğruluğu | Oran: 15 referans / 15 çıktı; yollar: 155 / 155; her ikisinde eksik 0, fazla 0, içerik farkı 0 | ID ve içerik karşılaştırması; yayın zamanı farklı olabildiği için hariç; `kanit/adim06-es-karsilastirma.json` |
| Spark yeniden çalışma ilk veri partisi | Oran 22.418 ms, yollar 22.521 ms; her sorgu 999 girdi okudu | Progress `triggerExecution`; toplam kesinti veya servisin toparlanma süresi değildir |
| Kontrol betiği hatası | `_refresh` gövdeli POST HTTP 400; gövdesiz POST ile doğrulama başarılı | İlk betik süreleri yalnızca bellekte tuttuğundan toplam kesinti/toparlanma süresi kaydedilemedi; `kanit/kirilma-deneyi-elasticsearch.txt` |
| Bağımsız son kontrol | Düzeltilen gerçek `es` ve `snapshot` fonksiyonları iki deney indeksinde başarılı; 15/15 ve 155/155 belge, eksik/fazla/içerik farkı 0; olmayan indeks HTTP 404 | Elasticsearch durdurulmadı; gerçek karşılaştırma betiği ayrı kanıt adıyla tekrar çalıştırıldı; `kanit/adim06-son-kontrol-test.json`, `kanit/adim06-es-karsilastirma-tekrar.json` |
| Kafka sıcak bölüm | 20.038 mesajın 2.317'si en dolu bölümde; en dolu/ortalama 8,21 | Önceki Windows-Yerel, 71 bölüm, `kanit/adim04-kafka-dagilim71.json`; tepe yük deneyi değil |
| Geç veri / watermark | 2 dk watermark ile %5 geç veri denemesinde 356/14.987 (%2,375) tekil olay eksik; %30 denemesinde 2.184/14.990 (%14,570) | Önceki Windows-Yerel, 30 saniye üretim; 10 dk ile iki deneyde eksik görülmedi |
| S3 checkpoint yeniden başlatma | 14.987 geçerli tekil kayıtta eksik 0, fazla 0 | Önceki Windows-Yerel; ilk parti commit öncesi iş kesildi; S3 servisi kesilmedi |
| Delta / çıplak Parquet | Delta 4/4 kesmede önceki 3.000.000 satır sağlam; Parquet commit ortası 642.855 satır (%21,4) hatasız göründü | Önceki Mac-M2-16GB deneyleri; süreleri Windows ile karşılaştırılmaz; `kanit/delta-atomik-*.txt` |
| Zaman durumu | 5 deterministik sınır senaryosu başarılı; gerçek ES yanıtında 13 yol ve oran sonucu bayat | Windows-Yerel; `kanit/adim06-zaman-testi.json`, `kanit/adim06-servis-sorgu.json` |

Yeni sayılar `kanit/olcumler.csv` içinde `Windows-Yerel` etiketiyle kayıtlıdır. Deneyler ölçekli üretim sistemi kanıtı değildir.

## Kararlar, gerekçeleri ve alternatifleri

| Kırılma noktası ve tetikleyici | Belirti, etki, veri ve tespit | Çözüm, maliyet ve kanıt türü |
|---|---|---|
| **Kafka sıcak bölüm:** sık `(ip, yol_norm)` ve 71 bölüm | **Gözlem:** en dolu/ortalama 8,21. **Beklenti:** tek bölümde lag, gecikme ve geç veri atılması artabilir; tepe yükte doğrudan kayıp ölçülmedi. Partition offset farkı, input/process hızı ve watermark sayaçları izlenir. | Mevcut anahtar aynı anahtarda sıralamayı korur; kullanıcı korumayı seçti. Tuzlama yükü dağıtabilir ancak aynı anahtarın küresel sırası bozulur, yeniden birleştirme ve durum maliyeti artar. Daha çok bölüm, aynı tek sıcak anahtarı bölmez. Yatay tüketici ölçekleme farklı bölümlerde paralellik sağlar; broker/ağ/makine maliyeti ve bir sıcak bölüm sınırı sürer. Gerçek 100.000 olay/s doğrulanmadı. |
| **Elasticsearch kesintisi:** tek düğüm kapanır | **Gözlem:** Spark yazımı hata verdi; arama o sırada kullanılamadı; tekrar çalıştırmada test belgeleri eşleşti. **Beklenti:** sonuçlar gecikir/bayatlar; daha uzun kesinti veya kaynak saklama sınırı veri kaybı riski doğurabilir. Spark hata kaydı, ES health ve checkpoint izlenir. | Aynı checkpoint'ten tekrar başlat; deterministik belge kimliği aynı pencereyi günceller. Üretimde replika ve birden çok düğüm kullanılabilir; ek bellek, disk ve ağ maliyeti vardır. Kısmi bulk ve tüm çökme anları test edilmedi. |
| **Kısa watermark / geç olay:** gecikme sınırı aşılır | **Gözlem:** 2 dk seçeneği %5 deneyinde %2,375 kayıpla %1 sınırını aştı; 10 dk testinde eksik görülmedi. **Etki:** olaylar sayımdan düşebilir; oran/uyarı yanlış olabilir. `numRowsDroppedByWatermark`, tekil girdi-çıktı farkı ve olay gecikmesi izlenir. | 10 dk ve update seçildi; daha az test kaybı karşılığında durum belleği büyür ve sonuç uzun süre değişebilir. Append ile kesin pencere daha geç çıkar; tüm gerçek gecikme dağılımı ölçülmedi. |
| **S3 yazısı kesintisi / atomik olmayan Parquet:** yazma commit sırasında kesilir | **Önceki Mac gözlemi:** çıplak Parquet yarım sonucu hata vermeden gösterebildi; Delta eski sağlam sürümü sundu. **Etki:** eksik/yanıltıcı toplu rapor, tutarlılık kaybı; satır sayısı, Delta history ve iş hata kaydı kontrol edilir. S3 servisinin yeni durdurma deneyi bu adımda yapılmadı. | Delta commit ve sürüm okuması; daha fazla metadata ve işlem maliyeti. Eski veri dosyaları saklanır, VACUUM çalıştırılmadı. |
| **S3 healthcheck yanlış adresi:** IPv6 `localhost` uyuşmazlığı | **Önceki Mac gözlemi:** servis `unhealthy`, bağlı servisler başlamadı. **Etki:** veri alımı/iş gecikir; veri kaybı gözlenmedi. `docker compose ps` ve healthcheck çıktıları gösterir. | Projede onaylı `127.0.0.1` kontrolü; IPv4'e bağlılık ve ortam değişiminde kontrolü gözden geçirme maliyeti. Kanıt Adım 1 Sorunlar. |

## Sorunlar

Gerçek kesintide ES'e HTTP isteği **başlamadan hemen önce** servis kesildi; ağ üzerinde yarım kalmış bir bulk işlemi denenmedi. Z8 temizleme katmanının S3 checkpoint deneyi ile bu ES deneyinin kapsamları farklıdır. Her iki ayrı test birlikte tüm hattın her arızada tam bir kez çalıştığını kanıtlamaz. Kontrol betiğinin `_refresh` HTTP 400 hatası ve süre kaybı yukarıda açıklandı. Düzeltilen yardımcılar ve karşılaştırma kodu bağımsız olarak gerçek indekslerle doğrulandı; **düzeltilmiş kesinti otomasyonu uçtan uca yeniden çalıştırılmadı**. Yeni kontrollü 71 bölümlü tepe yük/lag deneyi yapılmadı; mevcut ölçümler tekrar kullanılmaktadır.

Sorguda `gecici=true`, watermark'tan kesinleşme bilgisi okunmadığı için her zaman temkinli döner; duvar saatinden kesinleşme çıkarılmaz. `bayat=true`, sorgu anında pencere bitişi veya son yayın zamanı 600 saniyeden eskiyse; gelecekte yayın/başlangıç varsa `bayat=null` ve `gelecek_zaman` döner. ES tamamen kapalıysa bu istemci son yanıtı önbellekten sunmaz. Sınır 600 saniye senaryonun uyarı süresine dayalı bir gösterim kuralıdır, gözlenen kesinleşme ölçümü değildir.

## Eksik kalanlar

Çok bölümlü gerçek tepe yük/lag, ES kısmi bulk kabulü sırasında çökme, uzun kesinti ve uçtan uca tam bir kez garantisi doğrulanmadı. Kullanıcı isteği doğrultusunda Z10, Z0, Z12 ve sunum/teslim bu adımda yapılmadı. Elasticsearch tekrar çalışıyor ve healthy; Kafka ve S3 healthy, Spark ve araçlar running (bunların Compose healthcheck'i yok). `kanit/adim06-servis-son.json`.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. 71 bölüm neden tepeyi garanti etmiyor? Ölçülen dağılım çok çarpık; aynı sıcak anahtar tek bölüme düşer ve test 100.000 olay/s hızında yapılmadı.
2. ES gidince veri kesin kayboldu mu? Bu kontrollü denemede ilk yazı hata verdi, aynı checkpoint ile tekrar sonrası 170 özet referansla eşleşti; daha uzun veya farklı kesintiler için genellenemez.
3. Delta neden çıplak Parquet'ten daha güvenliydi? Ölçülen kesintilerde işlem günlüğü önceki tutarlı sürümü korudu; çıplak klasörde kısmi dosyalar hatasız okunabildi.
