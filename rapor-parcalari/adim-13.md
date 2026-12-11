# Adım 13 — Z12 nihai rapor taslağı

> Güncelleme: Kullanıcı üç üyenin mimariyi onayladığını bildirdi ve kapak bilgilerini sağladı. Nihai rapor/YZ beyanı onayları, fiili katkıların doğrulanması ve bağımsız kurulum testi henüz bekliyor; aşağıdaki eski durum bu adımın tarihsel kaydıdır.

## Yapılanlar

Yönergenin 21–22 ve 25. sayfaları kontrol edilerek Z0–Z12 içerikleri `rapor-taslak.md` içinde rapor sırasıyla derlendi; senaryo kartı, gerçek yerel mimari şema ve garanti tablosu, ölçüm tabloları, Kibana görüntüsü, iki güncel grafik, kırılma deneyleri, YZ kullanım beyanı, kaynakça, veri sözlüğü ve katkı beyanı alanları hazırlandı. `analiz/rapor_pdf_olustur.py` taslak PDF oluşturur ve mevcut çıktı dosyasını ezmeyi reddeder. PDF her sayfada taslak olarak işaretlidir.

## Sorumlu üye

Ortak; OpenAI Codex taslağın hazırlanmasında kullanıldı. Claude Code'un önceki adımlardaki kullanımı ve Codex'in sonraki kullanımı raporun YZ beyanında açıkça yazıldı. Üyelerin gerçek katkıları ve onayları kendilerince doğrulanmalıdır.

## Çalıştırılan komutlar

`python -m pip install --target <geçici-dizin> reportlab`; `python analiz/rapor_pdf_olustur.py BSM461_Proje_1-A_B231210372.pdf`; `python analiz/rapor_dogrula.py` (pypdf; `MAKINE=Windows-Yerel`). Bağımlılıklar `rapor-gereksinimler.txt` dosyasında sabitlenmiştir. İlk çıktı görsel/şema düzenlemesinden önce `rapor-ilk-taslak.pdf` olarak korundu.

## Ölçümler

Windows-Yerel yapısal kontrol: toplam 17 PDF sayfası, çıkarılabilen gerçek metinde en küçük punto 11, üç gömülü raster görsel ve ayrıca vektör mimari şema; gerekli bölüm başlıkları eksik 0; katkı bölümü son sayfada. Sonuçlar `kanit/adim13-rapor-dogrulama.json` ve `kanit/olcumler.csv` içindedir. 17 sayfa ekler dahil toplamdır, dolayısıyla 25 sayfa sınırının altındadır. Bu kontrol raporun bütün iddialarının veya görsel yerleşiminin insan incelemesinin yerine geçmez.

## Kararlar, gerekçeleri ve alternatifleri

Üyelerin kimlik ve katkıları uydurulmadı; Üye A/B/C ve açık doldurma alanları kullanıldı. Kapaktaki teslim commit'i, etiket oluşmadan bilinmediği için bekliyor. PDF bir teslim artefaktı olarak yerelde bırakıldı; kaynak ve üretici betiği tekrar düzenlenebilir durumdadır. Ölçülmüş ve tahmini değerler, yerel deney ve üretim hedefleri ayrıldı.

## Sorunlar

Mevcut belge nihai teslim değildir: üye bilgileri, beyan ve onaylar, teslim hash'i ve grup kontrolü eksiktir. Temiz ortam denemesi ve bağımsız Kibana içe aktarımı yapılmadı. Rapor oluşturma paketleri bu Windows makinesinde geçici dizine kuruldu; başka ortamda gereksinim dosyasıyla kurulmalıdır. PDF içeriği ve resimlerin baskıdaki görünümü üyelerce ayrıca gözden geçirilmelidir.

## Eksik kalanlar

Üye adları/numaraları ve gerçek katkılar; üç üyenin mimari, rapor ve katkı beyanı onayı; teslim etiketi ve commit kimliği; temiz ortam doğrulaması; nihai PDF'nin bu bilgilerle yeniden oluşturulması, sunum ve SABİS teslimi bekliyor. Bu adımda GitHub'a gönderim veya etiket oluşturma yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Raporun tamamı ölçüm mü? Hayır; senaryo sayıları ve türetilmiş kapasite tahminleri deney ölçümlerinden ayrı gösterilir.
2. Yapay zekâ nasıl kullanıldı? Claude Code ilk aşamalarda, Codex sonraki deney, kod ve rapor taslağında kullanıldı; grup çıktılardan sorumludur.
3. Bu PDF teslim için hazır mı? Hayır; üye katkı ve onayları, teslim hash'i ve temiz ortam kontrolü eksik olan taslaktır.
