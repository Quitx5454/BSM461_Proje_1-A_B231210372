# Sunum konuşma notları — 10 dakika

Süreler planlamadır; gerçek prova henüz yapılmadı. Sorular 10–12. dakikadadır.

## 1 — Mimari · Osman · 1 dakika 15 saniye

E-ticaret loglarını iki ayrı hatla işliyoruz. Üstteki akış hattında üretici Kafka'ya yazar; Spark temizleme, tekrar ayıklama ve IP maskelemesi sonrası S3'e aktarır. İkinci akış pencere özetlerini Elasticsearch'e yazar ve Kibana sunar. Checkpoint, akış işlerinin ilerlemesini kaydeder. Altta batch üreticisi ham S3'e yazar; Spark temizleyip Delta tabloları oluşturur, grafikler buradan üretilir. İki hattın bağlantıları şemada görüldüğü gibidir.

## 2 — Senaryo · Osman · 45 saniye

Senaryoda ortalama 25 bin, tepede 100 bin olay/s ve 600 saniyelik uyarı hedefi var. Geciken veride en çok yüzde bir kayıp, p99 için 50 ms ve ham veri için 365 gün hedefleniyor. Batch'te saatlik trafiği ve hatalı yolları, akışta 5xx eşiğini ve yavaş yolları soruyoruz. Bunlar hedeflerdir; hepsi üretim ölçeğinde doğrulanmış sonuç değildir.

## 3 — Depolama kararı · Osman · 1 dakika 30 saniye

Mac'teki aynı veriyle JSON ve üç Parquet kodeğini karşılaştırdık. Zstd, JSON'a göre yaklaşık yüzde 92,5 ve snappy'ye göre yüzde 16,7 daha küçüktü. Dönüşümlü okuma sonuçlarının farkı ölçüm saçılımı içindeydi; bu yüzden depolama kazancıyla zstd seçildi. Küçük dosyaları birleştirdiğimiz örnekte 112 dosya 14'e indi. Şimdi geç veri kararını Belkıs anlatacak.

## 4 — Watermark · Belkıs · 1 dakika 30 saniye

Penceremiz beş dakika, her dakika güncelleniyor. Watermark, olay zamanına göre ne kadar gecikmiş veriye alan tanındığıyla ilgilidir. İki dakikada yüzde 5 geç veri örneğinde yüzde 2,375; yüzde 30 örneğinde yüzde 14,570 tekil olay eksik kaldı. On dakikada yüzde 5 deneyinde net sayılar eşitti; yüzde 30 deneyinde kaynak ve çıktı kümeleri karşılaştırıldı, eksik veya fazla bulunmadı. Sayı eşitliği tek başına küme eşitliği kanıtı değildir. Bu genel kayıpsızlık garantisi değildir. Hafif yükte bir pencerenin ilk sonucu bitişinden 36,851 saniye sonra kaydedildi; tepe yük testi değildir.

## 5 — Akış demosu · Belkıs · 1 dakika

Üretici, Kafka, Spark, temiz S3 ve pencere analizini göster. Bağımsız testte 3.007 Kafka kaydı okundu ve 7 tekrar ayıklandı; ekrandaki gerçek ES sonuçları bu testten. Hazırlıklar önceden yapılmışsa demo rehberindeki salt okunur komutlarla konu, sonuçlar ve dashboard'u göster; aksi durumda gerçek kanıt ekranlarını aç. Canlı demo veya ekran kaydı henüz hazırlanmadı. 71 bölüm tek bölüm hızından hesaplanan başlangıç tahminidir, 100 bin olay/s kanıtlanmadı. Elasticsearch ve kırılma deneyi için sözü Zekiye'ye bırakıyorum.

## 6 — Pano · Zekiye · 1 dakika

Pano son pencerenin 5xx oranını, yüzde 15 eşiği, trafiği ve yavaş yolları gösterir. Sonuç geçici olabilir; eski veriye bayat işareti koyulur. Üstteki zaman/KQL filtreleri Vega sorgularına uygulanmaz. Küçük indeks ve tek seri istemciyle üç sorgunun p99 değerleri 20,66, 8,88 ve 15,33 ms; hepsi bu koşullarda 50 ms altındadır.

## 7 — Kırılma · Zekiye · 2 dakika

Gerçek deneyde Elasticsearch yazma öncesinde durduruldu; Spark yazma hatası verdi. ES geri açıldığında aynı checkpoint ile devam edildi ve deterministik belge kimlikleri tekrar yazmayı idempotent hâle getirmeye yardımcı oldu. 15 oran ve 155 yol belgesi referansla eşleşti: eksik, fazla ve farklı içerik sıfır. İlk kontrol otomasyonundaki hata nedeniyle toplam toparlanma süresini bilmiyoruz; düzeltilmiş otomasyon uçtan uca tekrarlanmadı. Bu sonuç her arıza anı için exactly-once garantisi vermez. Sıcak bölüm, kısa watermark, yarım Parquet ve healthcheck diğer kırılma noktalarıdır.

## 8 — Bulgu · Zekiye · 1 dakika

Delta v2'de 3.206.125 temiz kayıt var. Türkiye saatiyle 19'da günlük ortalama 18.258, 03'te 1.404 istek görülüyor; fark yaklaşık 13 kat. Bu, kapasitenin sadece günlük ortalamayla planlanmaması gerektiğini gösterir. Tepe kapasitesi ve üretim güvenliği hâlâ doğrulanmış değildir. Sorularınızı alabiliriz.

Toplam planlanan anlatım: 10 dakika. Süre dağılımı Osman 3:30, Belkıs 2:30, Zekiye 4:00.
