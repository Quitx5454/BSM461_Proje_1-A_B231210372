# Adım 18 — Sunum hazırlığı

## Yapılanlar

Yönergenin 21 ve 23. sayfaları doğrudan okundu. İlk sayfası gerçek sistem mimarisi olan 8 slaytlık PDF ve düzenlenebilir PPTX; konuşma notları, demo rehberi ve 30 soruluk soru-cevap dosyası hazırlandı. Slaytların tümü görsel olarak incelendi, kaynak deney sonuçlarıyla karşılaştırıldı.

## Sorumlu üye

Ortak: Osman slayt 1–3, Belkıs 4–5, Zekiye 6–8 için planlandı. Bu plan bireysel katkı onayı değildir.

## Çalıştırılan komutlar

`python analiz/sunum_olustur.py`; PDF sayfaları pypdfium2 ile görüntülendi; PPTX python-pptx ve PDF pypdf ile açılarak slayt sayıları ve metinler kontrol edildi. Yeni deney çalıştırılmadı.

## Ölçümler

PDF/PPTX 8 slayttır; planlanan anlatım süresi 10 dakika ve soru-cevap 2 dakikadır. Bu süre prova ile ölçülmüş değildir. Kullanılan tüm performans değerleri önceki kanıtlardandır.

## Kararlar, gerekçeleri ve alternatifleri

İlk slayt gerçek batch ve akış mimarisini gösterir. Canlı demo rehberi ayrı boş ortamda yeni veriyi, ana sistemde ise salt okunur incelemeyi tarif eder; ekran görüntüleri yedektir.

## Sorunlar

Ekran görüntüsündeki küçük metinlerin okunabilirliği özgün çözünürlükle sınırlıdır. PowerPoint masaüstü uygulaması mevcut olmadığı için PPTX kütüphaneyle açıldı; masaüstü uygulamasında görsel kontrol yapılmadı.

## Eksik kalanlar

Gerçek sunum provası ve canlı demo veya yedek video henüz yapılmadı. Grup üyelerinin nihai rapor/YZ/fiilî katkı onayları, teslim etiketi ve SABİS yüklemesi bekliyor. GitHub'a gönderim yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **71 bölüm 100.000 olay/s sağlar mı?** Doğrulanmadı; doğrusal ilk tahmindir.
2. **ES kesintisinden toparlanma kaç saniye?** Toplam süre bilinmiyor; 170 belge karşılaştırmada eşleşti.
3. **Watermark neden 10 dakika?** Kısa deneylerde iki dakikalık ayar %1 kayıp hedefini aştı; 10 dakika genel kayıpsızlık garantisi değildir.
