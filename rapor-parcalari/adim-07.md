# Adım 7 — Z10 KVKK ve güncel grafikler

## Yapılanlar

Kişisel veri akışı ve kirli veri işlemleri değerlendirildi; güncel `log_olay` Delta v2 üzerinden T1 ve T2 yeniden sorgulandı. Önceki Mac kanıtları değiştirilmedi. G1: `kanit/adim07-g1-guncel.png`; G2: `kanit/adim07-g2-guncel.png`; özet veriler ve bulgular aynı önekli CSV ve JSON dosyalarındadır.

## Sorumlu üye

Üye A; OpenAI Codex belge, kod ve analizde kullanıldı. Ham veri saklama hedefi kullanıcı tarafından onaylandı.

## Çalıştırılan komutlar

`docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/adim07_guncel_ozet.py`; Windows PowerShell'de `$env:MAKINE='Windows-Yerel'; python analiz/adim07_grafikler.py`. Spark çıktı bilgisi sürüm 2 ve 3.206.125 kayıttır; `adim07-surum.json` bu konsol sonucundan ayrıca oluşturuldu. Grafik kodu sonraki çalıştırmalarda mevcut kanıtların üzerine yazmaz.

## Ölçümler

Windows-Yerel güncel Delta v2: 3.206.125 temiz kayıt. Saatlik günlük ortalama en yüksek Türkiye saatiyle 19'da 18.258,43; en düşük 03'te 1.404,07 istek; tepe/dip oranı 13,00. G1, günün saatlerine göre günlük ortalama istek sayısını gösterir; ek parti mevcut güne yazıldığı için bu karşılaştırmanın veri kapsamı göz önünde tutulmalıdır.

G2, durum kodu bulunan kayıtlarda en çok 5xx üreten normalleştirilmiş yolları gösterir: `/urun/{id}` 82.552 hata ile ilk sıradadır; bu yolun 5xx oranı %6,697 ve genel oran %6,681'dir. Çok hata sayısı tek başına yüksek hata oranı anlamına gelmez. Sayılar ve saat/yol özetleri `kanit/olcumler.csv` içinde `Windows-Yerel` etiketiyle yer alır. Delta v2'de 600 ve üzeri kod **0**; eski `>=500` ile doğru `500–599` sayımı da 214.136'dır (`kanit/adim07-durum-kontrol.json`). Sonraki sorgularda doğru aralık kullanılır. Tekrar çalıştırılan özetlerin 24 saat ve 14 yol grubunda fark yok (`kanit/adim07-dogrulama-karsilastirma.json`); mevcut grafik ve sayılar değişmedi. Tarihsel Adım 2 deney betikleri eski deney tanımıyla korunur, bunlar güncel üretim sorgusu değildir.

## Kararlar, gerekçeleri ve alternatifleri

| Veri / konum | Uygulanan işlem ve risk | Saklama ve önerilen kontrol |
|---|---|---|
| Sentetik ham IP, Kafka anahtarı ve ham S3 logları | Ham IP yerelde bulunur; gerçek veriyle kullanılırsa kişiyle ilişkilendirilebilir | Senaryo hedefi 365 gün; üretimde erişim kısıtı, şifreleme ve süre sonunda kontrollü silme hedeflenir. Yerelde süre otomatik uygulanmış veya bu kontroller etkin değildir |
| Temiz Delta ve temiz akış | HMAC-SHA256 ile IP maskelenir, ham IP temiz olaydan çıkarılır | Sabit gizli anahtarla üretilen değer ilişkilendirmeyi mümkün kıldığından anonimleştirme olarak sunulmaz; anahtar ayrı ve sınırlı erişimle yönetilmelidir |
| Toplu karantina | `hat_ortak.karantina`, IP varsa HMAC ile `ip_maskeli` üretir ve ham `ip` sütununu atar. Diğer olay alanları ve kaynak dosya yolu kalır | Karantina yine hassastır; erişim, şifreleme ve yaşam döngüsü ayrıca uygulanmalıdır |
| Akış checkpoint / durum | Tekrar ayıklama maskelemeden önce tam kayda uygulanır; Spark durumunda ham IP bulunabilir | Checkpoint temiz çıktı ile aynı gizlilik düzeyinde sayılmaz; erişim ve şifreleme üretimde uygulanmalıdır |
| ES pencere özetleri ve grafikler | Ham IP sunulmaz; toplulaştırma veri paylaşımını azaltır | Küçük gruplarda yeniden tanımlama ihtimali ayrıca değerlendirilmeli; toplulaştırma tek başına mutlak anonimlik kanıtı değildir |

Toplu hatta `olay_zamani`, `ip` veya `yontem` eksikliği karantinaya alınır; `bayt`, `ajan`, `yol`, `durum`, `sure_ms` eksikliği kurallara göre null kalır. İlk 3.000.000 ham olayda 1.690 kirli, 5.937 tekrar ve 2.992.373 temiz; ek partide 126 kirli, 407 tekrar ve 213.752 temiz kaydedildi. Akış hattında zorunlu alanı eksik olaylar filtrelenir; ayrı akış karantinası uygulanmış sayılmaz. Ayrıntı ve ölçüm koşulları `adim-03.md` ve `adim-04.md` dosyalarındadır.

Tek tablo hâlindeki ilk veri kalitesi sayımı aşağıdadır; oranlar 3.000.000 ham kayda göredir, ek parti bu satırlara dahil değildir. Bazı kusurlar aynı kayıtta bulunabileceğinden satırları toplamak toplam kusurlu kayıt vermez. Tam kayıt tekrarlarının 5'i karantinadadır; temiz tarafta 5.937 ayıklanmıştır.

| Kusur | Ham kayıt | İşlem |
|---|---:|---|
| Eksik/null `ip` | 872 | Karantina, kalan IP maskelenir |
| Eksik/null `yontem` | 818 | Karantina, IP maskelenir |
| Eksik/null `olay_zamani` veya çevrilemeyen tarih | 0 | Karantina kuralı |
| Eksik/null `yol` | 889 | Null bırakılır, bilinmiyor grubu |
| Eksik/null `durum` | 928 | Null bırakılır, oran paydasına girmez |
| Eksik/null `sure_ms` | 876 | Null bırakılır |
| Eksik/null `bayt` | 875 | Null bırakılır |
| Eksik/null `ajan` | 891 | Null bırakılır |
| Boş metin veya tip hatası | 0 | Bu örnekte yok |
| Tam kayıt tekrarının fazla kopyası | 5.942 | Temizde 5.937 ayıklanır, karantinadaki 5 saklanır |

### Önerilen anahtar yönetimi ve döndürme politikası

Bu bir **üretim önerisidir**, yerel uygulamada otomatik döndürme yoktur. Yetkili güvenlik sorumlusu anahtarları gizli anahtar yönetim servisinde saklar; yalnızca ilgili işlerin hizmet kimliklerine en az yetki verir, erişimi denetler ve anahtarı depoya, loga veya rapora yazmaz. Önceden belirlenmiş kurum takviminde, yetki değişikliğinde, şüpheli erişimde veya sızıntıda döndürme değerlendirilir; belirli bir süre uygulanmış sayılmaz.

Yeni anahtar aynı IP için eski değerden farklı takma ad üretir; sürüm bilgisi tutulmazsa dönemler arası birleştirme bozulabilir. Analiz ihtiyacına göre yetkili ve denetimli bir geçiş eşlemesi oluşturulabilir veya erişimi sınırlandırılmış ham veriden yeni anahtarla geçmiş veri yeniden işlenebilir; her iki seçeneğin ek risk ve maliyeti vardır. Süresi dolan geçiş eşlemesi ve eski anahtar, geri yükleme ve yasal saklama gereksinimleri değerlendirildikten sonra güvenli biçimde kaldırılır. Sızıntıda erişim iptal edilir, olay kaydı ve etki değerlendirmesi yapılır, yeni anahtar üretilir, ilgili işler ve gerekliyse geçmiş veriler yeniden işlenir; bildirim yükümlülükleri ayrıca değerlendirilir. Bu önlemler burada uygulanmadı.

KVKK açısından IP ve bağlanabilir kayıtlar gerçek kişilerle ilişkilendirilebildiğinde kişisel veridir. Veri minimizasyonu, amaçla sınırlama ve güvenlik tedbirleri değerlendirilmelidir; 365 gün senaryo gereği olup her gerçek kullanım için hukuki saklama süresinin otomatik kanıtı değildir. [KVKK Kurumu açıklamaları](https://www.kvkk.gov.tr/Icerik/4196/Kisisel-Verilerin-Korunmasi-Kanunu-Hakkinda-Sikca-Sorulan-Sorular) ve [silme/yok etme/anonimleştirme yönetmeliği](https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK) esas alınmıştır. Anahtar döndürme ve yeniden işleme planı ile yedekler/checkpoint'ler dahil silme prosedürü üretimde ayrıca tasarlanmalıdır; yapılmış değildir.

## Sorunlar

`araclar` konteynerindeki grafik denemesi Matplotlib bulunmadığından başarısız oldu; mevcut Windows Python kurulumu ile grafik üretimi başarılıdır. Sorgu konteynerde çalıştı. Önceki grafikler ve deney sonuçları korunmuştur.

Düzeltilmiş özet betiği Docker'da `spark-submit is/adim07_guncel_ozet.py --onek adim07-dogrulama` ile, önceki kanıtlar korunarak çalıştırıldı. `is/adim07_durum_kontrol.py` ve `is/adim07_5xx_sinir_test.py` ayrı veri okumalı/küçük sentetik testlerdir. `analiz/adim07_dogrulama.py` iki özetin tüm gruplarını karşılaştırır.

Sınır testinde 499, 500, 599, 600 ve null için hem toplu hem akış ifadesi iki 5xx ve dört durumlu kayıt saydı (`kanit/adim07-5xx-sinir-test.json`). Bu test akış işinin tamamının yeniden çalıştırılması değildir.

## Eksik kalanlar

Gerçek kişisel veri için hukuki dayanak, bilgilendirme, uygulanabilir saklama/silme politikası ve teknik erişim/şifreleme tedbirleri gerçek kullanım öncesinde ayrıca belirlenmelidir. Yerel denemede bu üretim tedbirleri uygulanmadı veya doğrulanmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. HMAC neden anonimleştirme değildir? Aynı anahtar ve ek bilgiyle kayıtlar ilişkilendirilebilir; bu nedenle takma adlı veri kabul edilir.
2. Neden en çok hata üreten yol en yüksek hata oranına sahip olmak zorunda değil? Daha fazla trafik aynı hata oranında daha fazla hata üretebilir.
3. 365 gün uygulanıyor mu? Senaryonun üretim hedefi olarak seçildi; yerel otomatik silme ve erişim/şifreleme kontrolleri uygulanmadı.
