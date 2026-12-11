# Adım 12 — Kanıt ve Git teslim kontrolü

## Yapılanlar

Windows explain planları eski Mac planlarına dokunulmadan incelendi; ayrı Windows kanıtları olarak teslim kapsamına seçildi. Kibana için son pano resmi ve saved object dışa aktarımı, önceki ara dosyalardan ayrıldı. Seçilmiş kritik ölçümler, grafik kaynakları ve rapor sayıları karşılaştırıldı. İlk denetim raporundaki kurulum, Z8 ve Z9 durumları güncellendi.

## Sorumlu üye

Ortak; OpenAI Codex kanıt karşılaştırması ve belge güncellemesinde kullanıldı.

## Çalıştırılan komutlar

`git status --short`, `git diff --no-index`, yerel Python ile CSV/JSON/PNG ve son saved object dışa aktarımı kontrolleri, `git diff --cached --check`. İki Windows planı gizli anahtarın tamamı ve en az 16 karakterlik parçaları ile yaygın kişisel yol biçimleri açısından kontrol edildi; değerler yazdırılmadı.

## Ölçümler

Yeni performans veya üretim ölçümü yapılmadı. Önceki CSV'deki 300'er sorgu sonucu JSON ile yuvarlama hassasiyetinde eşleşti; üç p99 20,66 / 8,88 / 15,33 ms. 71 bölüm ve 8,2098 çarpıklık hesabı, 3.206.125 kayıt ve grafik CSV sonuçları, Z8 14.990 kayıt/16 oran/203 yol penceresi ve Z11 15/155 karşılaştırması mevcut kanıtlarla eşleşti. Pano dışa aktarımı 5 nesne ve 0 eksik referans bildirir; üç son PNG dosyası biçim kontrolünden geçti. Ayrıntı `teslim-oncesi-denetim.md`.

## Kararlar, gerekçeleri ve alternatifleri

`kanit/explain-1-windows.txt` ve `kanit/explain-2-windows.txt` Windows'a özgü geçmiş plan kanıtları olarak ayrı adlarıyla Git'e alınır. Mac planları değiştirilmez. Pano için `adim11-kibana-pano-teslim.png` ve `adim11-kibana-dashboard-teslim.ndjson` son sürümlerdir; ara sürümler yerelde bırakılır, silinmez ve bu commit'e girmez. İlk yükleme ekranı çalışan pano kanıtı değildir.

## Sorunlar

Explain planları eski deneyin çıktılarıdır; son kodla yeniden alınmış oldukları iddia edilmez. `git diff --cached --check` bu iki özgün plan dosyasında satır sonu boşlukları ve dosya sonunda boş satırlar bildirdi; kanıt bütünlüğünü korumak için dosyalar düzenlenmedi. Diğer değişikliklerin boşluk kontrolü temizdir. Anahtar taraması tüm Git geçmişini veya bütün gizli veri türlerini kapsamaz. Kritik değerlerin kontrolü bütün rapor sayılarının eksiksiz otomatik denetimi değildir.

## Eksik kalanlar

Başka üyenin temiz ortam kurulumu ve Kibana'ya dışa aktarımın içe alınması denenmedi; mimari ve katkı beyanları için üç üye onayı bekleniyor. Nihai rapor, sunum, GitHub gönderimi ve SABİS teslimi bu adımda yapılmadı. Z8 tepe kapasitesi ve uçtan uca exactly-once doğrulanmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Windows explain neden ayrı? Önceki Mac kanıtını korumak ve hangi ortamda alındığını karıştırmamak için.
2. CSV p99 nasıl kontrol edildi? Her sorgunun 300 Windows tekrarında nearest-rank yüzdelik, özet JSON'la karşılaştırıldı.
3. Dışa aktarma temiz ortamda doğrulandı mı? Dosyanın beş nesnesi ve referansları kontrol edildi; başka Kibana'ya içe aktarım denenmedi.
