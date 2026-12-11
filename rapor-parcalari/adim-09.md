# Adım 9 — Sıfırdan kurulum yönergeleri ve servis ön kontrolü

## Yapılanlar

Teslim öncesi denetimin birinci görevi kapsamında README'deki üretici açıklaması, temiz ortam koşulları ve Z8→Z6/Z9 indeks zinciri güncellendi. `es01` akışı `z8-es01-*` kaynaklarını oluşturacak şekilde sırayla anlatıldı. `.env` örneği mevcut anahtarın üzerine yazmayı reddeder. Veri/kanıt değiştiren komutların yanında uyarı vardır. `analiz/adim05_servis.py`, iki hedefin yokluğunu ve iki kaynağın dolu ve en fazla 1.000 belge olduğunu herhangi bir hedef indeks oluşturmadan denetler.

## Sorumlu üye

Ortak; Z6 Üye B, Z8/Z9 Üye C. OpenAI Codex kod, test ve belgelerde kullanıldı.

## Çalıştırılan komutlar

`docker compose exec -T araclar python analiz/test_adim05_on_kontrol.py` ve mevcut proje indeksleriyle `docker compose exec -T araclar python analiz/adim05_servis.py` çalıştırıldı. İkinci komut, ön kontrolde mevcut hedefi algılayıp beklenen hatayla durdu; indeks oluşturma veya ölçüm yazma aşamasına geçmedi. Git farkları kontrol edildi.

## Ölçümler

Yeni performans ölçümü alınmadı. Beş yapay ön kontrol senaryosu başarılı: mevcut hedef, eksik ikinci kaynak, iki dolu kaynak, boş kaynak ve 1.000'den fazla belge. Gerçek ES üzerinde mevcut hedefin reddi görüldü. Bu testler ayrı bir temiz ortamdan tam kurulum deneyi değildir ve `olcumler.csv` dosyasına yeni performans değeri eklenmedi.

## Kararlar, gerekçeleri ve alternatifleri

Yeni mimari bileşen eklenmedi. Mevcut `es01` indeks adları kullanıldı; farklı bir deney adı seçmek, servis kurulum betiğini de buna göre parametrelemeyi gerektirirdi. Ön kontrol kısmi hedef oluşması riskini kaynak eksikliği ve önceden var olan hedefler için azaltır; işlem sırasında ağ hatası veya eşzamanlı başka yazma gibi durumlarda atomik işlem değildir. Mevcut veriyi silen otomatik düzeltme yapılmaz.

## Sorunlar

README'deki tam toplu üretim, grafik ve servis ölçüm komutları verileri veya kanıt dosyalarını değiştirebilir; yalnız ayrı ve boş ortam için belgelenmiştir. İkinci Compose projesi aynı host portlarıyla çakışabilir. Ön kontrolden sonra kesinti olursa kısmi hedefler kalabilir ve elle inceleme gerekir.

## Eksik kalanlar

Başka bir grup üyesinin yalnız README ile ayrı, temiz ortamda baştan sona çalıştırması henüz yapılmadı. İki kaynak indeksin oluşturulması ve gerçek dolu kaynaklardan hedefe kopyalama, bu adımda temiz ortamda uçtan uca sınanmadı. Geçmiş deneyleri ve mevcut kanıtları korumak için yeniden üretilmedi. Üç üyenin Z0 onayı, diğer denetim maddeleri ve teslim süreçleri bu görevin dışındadır.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Neden kaynakları önce kontrol ediyorsunuz? Eksik kaynakla hedef indeks oluşturup sonraki denemeyi engelleme riskini azaltmak için.
2. Ön kontrol tüm arızalarda atomik mi? Hayır; sonrasındaki işlem veya ağ hatasında kısmi sonuç kalabilir.
3. Sıfırdan kurulum doğrulandı mı? Hayır; bu adımda yalnız kontrollü ön testler yapıldı; bağımsız temiz ortam denemesi bekliyor.
