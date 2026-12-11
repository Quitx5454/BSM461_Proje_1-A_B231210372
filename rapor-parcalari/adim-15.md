# Adım 15 — Öncelikli rapor geliştirmesi

## Yapılanlar

İçindekiler ve giriş, geliştirilmiş mimari gösterimi, uyarı gecikmesi, Spark UI ve explain örnekleri, gerçek ES sorgu ve yanıtları, Z11 karşılaştırma tablosu, ChatGPT beyanı, sonuç ve hedef tablosu eklendi; mevcut Kibana görüntüsü PDF'de büyütüldü. Önceki PDF `rapor-taslak-17-sayfa.pdf` adıyla korundu.

## Sorumlu üye

Ortak; beyan ve nihai içerik grup incelemesini bekler.

## Çalıştırılan komutlar

Mevcut rapor üreticisinin geçici kopyasıyla PDF oluşturuldu; pypdf ve pypdfium2 ile sayfa/metin ve görsel kontrol yapıldı. Mevcut proje kaynak kodları değiştirilmedi.

## Ölçümler

Rapor ekler dahil 20 sayfa; 25 sayfa sınırının altındadır. 36,851 saniye mevcut hafif yük deneyinden alınmıştır, yeni deney yapılmadı. İçindekiler PDF sayfalarıyla karşılaştırıldı.

## Kararlar, gerekçeleri ve alternatifleri

Kapsam kullanıcı talebiyle öncelikli eklemelerle sınırlı tutuldu. Rapor kaynağı düzenlenebilir; eski PDF üreticisi aynı şema ve görsel boyutunu üretmez, bu sürüm geçici uyarlamayla oluşturuldu.

## Sorunlar

Yeniden PDF üretiminde şema, görsel ölçeği ve içindekiler sayfaları ayrıca kontrol edilmelidir. Kibana ekranının özgün çözünürlüğü büyütüldüğünde ayrıntı okunabilirliğini sınırlar.

## Eksik kalanlar

Bağımsız kurulum testi, fiili katkı doğrulaması, nihai rapor/YZ beyanı onayları ve teslim commit kimliği bekliyor. GitHub'a gönderim, etiket, sunum ve teslim yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **36,851 saniye neyi gösterir?** Hafif yükte tek pencerenin bitişinden ilk sonuca kadar süreyi.
2. **100.000 olay/s doğrulandı mı?** Hayır; bölüm hesabı doğrusal bir tahmindir.
3. **Bağımsız test tamamlandı mı?** Hayır; rehber hazır, sonuç bekleniyor.
