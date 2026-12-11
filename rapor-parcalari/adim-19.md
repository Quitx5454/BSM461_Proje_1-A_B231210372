# Adım 19 — Sunumun son düzenlemesi

## Yapılanlar

Yönergenin 4, 21 ve 23. sayfalarındaki omurga ve sunum kuralları kontrol edildi. Mimari slaytta checkpoint, watermark, karantina ve ayrı ES/Kibana kutuları görünür yapıldı. Geç veri zaman çizelgesi, gerçek akış ekranının ilgili bölümü ve büyütülmüş Kibana görüntüsü eklendi. ES deneyinde checkpoint ve deterministik kimlik belirtildi; ondalıklar Türkçe biçime çevrildi.

## Sorumlu üye

Ortak. Anlatım dağılımı ve planlanan süreler değiştirilmedi.

## Çalıştırılan komutlar

Sunum üretici betiği geçici yeni adla çalıştırıldı; PDF sayfaları pypdfium2 ile görsel incelendi, PPTX yapısı python-pptx ile kontrol edildi. Önceki PDF/PPTX ayrı dosyalara kopyalandı.

## Ölçümler

Sekiz PDF sayfası ve sekiz PPTX slaytı doğrulandı; slayt dışına taşan nesne bulunmadı. Yeni deney veya performans ölçümü yapılmadı.

## Kararlar, gerekçeleri ve alternatifleri

%5 deneyindeki net sayı eşitliği, %30 deneyindeki kaynak/çıktı kümesi karşılaştırmasından ayrı gösterildi. Akış görseli gerçek ES pencere sonuçlarının kırpılmış görünümüdür; 3.007 okunan ve 7 tekrar bilgisi ham Spark ilerleme kaydına dayanır.

## Sorunlar

PowerPoint uygulaması sunum dosyasını kilitlemişti; kullanıcı kapattıktan sonra güncel dosyalar yerleştirildi. Mevcut ekran görüntülerinin çözünürlüğü küçük yazıları sınırlar.

## Eksik kalanlar

Canlı demo provası ve yedek video henüz yapılmadı. Rapor ve beyan onayları, teslim etiketi ve SABİS yüklemesi bekliyor. GitHub'a gönderim yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **%5 sayı eşitliği neyi kanıtlar?** Net sayıların eşit olduğunu; tek başına küme eşitliğini kanıtlamaz.
2. **ES tekrar yazımı nasıl desteklenir?** Aynı checkpoint ve deterministik belge kimliğiyle; tüm arıza koşullarında exactly-once kanıtlanmadı.
3. **Slayttaki akış ekranı canlı mı?** Hayır; bağımsız test sırasında alınan gerçek sonuç ekranıdır.
