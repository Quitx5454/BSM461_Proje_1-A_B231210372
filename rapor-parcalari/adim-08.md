# Adım 8 — Z0 mimari ve garanti tablosu

> **Güncel onay:** Bu adımın yazılmasından sonra üç üyenin mimari şema onayı kullanıcı tarafından doğrulandı. Aşağıdaki “bekliyor” ifadeleri bu adımın tarihsel durumudur; nihai rapor ve YZ beyanı onayları ayrı olarak beklemektedir.

## Yapılanlar

`rapor-parcalari/mimari.md`, gerçekleşen toplu ve iki aşamalı akış yolunu, veri depolarını, sorgu çıkışlarını ve bağlantı bazında garanti sınırlarını gösterecek şekilde güncellendi. Önceki taslaktaki uygulanmamış Kafka→ham S3, Delta→ES ve kesintide önbellekten sunma varsayımları mevcut sistem bağlantısı gibi gösterilmedi.

## Sorumlu üye

Ortak; Üye A, Üye B ve Üye C. Şema ve garanti tablosunun grup onayı henüz tamamlanmadı. OpenAI Codex belge hazırlığında kullanıldı.

## Çalıştırılan komutlar

Mevcut `adim-03.md`–`adim-07.md`, Z8 ve Z11 kanıtları ile çalışma dosyaları incelendi; yeni yük veya kesinti deneyi yapılmadı. Git fark ve boşluk denetimi uygulandı.

## Ölçümler

Yeni ölçüm alınmadı. Önceki Windows-Yerel kanıtlarından: 71 bölümde 20.038 mesajlık dağılımda en dolu bölüm/ortalama 8,21; seçilen 10 dk watermark deneyinde iki testte eksik gözlenmedi; ES kesintisi ardından iki türde 15 ve 155 belge referansla eşleşti. Koşullar ve sınırlamalar `adim-04.md` ve `adim-06.md` içindedir.

## Kararlar, gerekçeleri ve alternatifleri

Sistemin gerçek akışı ve hedef üretim topolojisi açıkça ayrıldı. Tek Kafka broker ve tek ES düğümü yerine çok düğüm/çoğaltma bir üretim alternatifidir, burada kurulmamıştır. Sunumda bayatlık işareti vardır fakat ES kapalıyken çalışan önbellek yoktur. Tek testte başarılı checkpoint toparlanması, tüm hata koşullarında tam bir kez işleme garantisi olarak yorumlanmaz.

## Sorunlar

71 bölümün 100.000 olay/s kapasiteyi karşıladığı ölçülmedi ve anahtar dağılımı çarpıktır. Z11 raporu bu iki kırılma riskini ayrıntılandırır.

## Eksik kalanlar

Üç üyenin şema üzerindeki onayı bekliyor. Üretim çoğaltma ve güvenlik hedefleri uygulanmadı; istenen bu çalışma kapsamında test edilmedi.

## PDF yönergesiyle madde madde karşılaştırma

Depoda yok sayılan `yonerge/Proje-Odevi.pdf` bulunamadı; kullanıcının sağladığı `Downloads/Proje-Odevi (2).pdf` dosyası doğrudan okundu (27 sayfa; özellikle sayfa 10–11, 13, 15–18, 20 ve 22). Aşağıda **karşılandı**, rapor parçaları/kanıt kapsamındadır; bunların nihai rapora aktarılması henüz yapılmadı.

| PDF gereksinimi | Durum | Kanıt veya kalan iş |
|---|---|---|
| Z10: kişisel veriyi ve yapılan işlemi açıklayan KVKK notu | Karşılandı | `adim-07.md`: gerçek işlem, ham katman riski, önerilen anahtar politikası |
| Z10: kusurlu kayıt sayıları ve her kusura yapılan işlem tek tabloda | Karşılandı | `adim-07.md`; ilk 3 milyonun ölçümleri, ek parti ayrı açıklanır |
| Z10: iki toplu soruya güncel iki grafik ve her biri için bulgu | Karşılandı | Delta v2 G1/G2 ve bulgu cümleleri `adim-07.md` |
| Z10: bunların nihai raporun 10. bölümüne alınması | Bekliyor | Rapor parçaları hazır, nihai rapor henüz birleştirilmedi |
| Z0: her kutuda ürün adı ve sürüm, doldurulmuş şema | Karşılandı | `mimari.md` ve bileşen tablosu; gerçek akış gösterildi |
| Z0: her ok için kopya, sıra ve ağ bölünmesi davranışı | Karşılandı | `mimari.md` garanti tablosu; ölçülen ve beklenen ayrılmıştır |
| Z0: yerel sadeleştirmeler ve üretim karşılığı | Karşılandı | `mimari.md` yerel/üretim karşılaştırması |
| Z0: üç üyenin şema üzerinde anlaşması (Adım 5) | Bekliyor | Üye A, B ve C onayları henüz alınmadı |
| Z0: şema ve tablonun nihai raporun 3. bölümüne alınması | Bekliyor | Nihai rapor henüz birleştirilmedi |
| Sunumun şemayla başlaması | Bekliyor | Sunum bu adımın kapsamı dışındadır |

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Tek broker'da `acks=all` kaç kopya demek? Bu kurulumda bir; çoğaltma sağlamaz.
2. Bölümler arası sıralama var mı? Hayır; aynı anahtarın bölüm içi sırası korunur.
3. ES kapalıyken son sonuç görüntülenir mi? Mevcut istemcide önbellek yok; servis erişilemez.
