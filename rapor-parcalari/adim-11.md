# Adım 11 — Z9 tamamlayıcı Kibana panosu

> Güncelleme: Üç üyenin mimari şema onayı daha sonra kullanıcı tarafından doğrulandı; aşağıdaki eksik listesi bu adımın tarihsel durumudur.

## Yapılanlar

PDF yönergesinin Şablon 1 tanımındaki arama/pano ifadesi nedeniyle, Adım 5'teki Elasticsearch arama ve toplama sorgularına tamamlayıcı bir pano eklendi. Mevcut Compose dosyasında `pano` profili ve Elasticsearch ile aynı sürümde Kibana 8.15.3 bulundu; Compose değiştirilmedi. Elasticsearch'teki `z6z9-es01-oran` ve `z6z9-es01-yollar` yeniden kullanıldı. Kibana'da dört yeni görsel ve bir pano kaydedildi: 5xx oranı ile %15 eşik, durum kodu bilinen trafik, son pencerenin en yavaş yolları ve veri zamanı/durumu. Kullanıcı bu mimari eklemeyi onayladı; AGENTS ve CLAUDE kararları birlikte güncellendi.

## Sorumlu üye

Z9 Üye C; OpenAI Codex pano, doğrulama ve dokümantasyonda kullanıldı.

## Çalıştırılan komutlar

`docker compose --profile pano up -d --no-deps kibana`; `python analiz/adim11_kibana.py`; UTC ekseni ve açıklama için `python analiz/adim11_utc_duzelt.py`; `$env:MAKINE='Windows-Yerel'; python analiz/adim11_kibana_dogrula.py`. Başsız Edge ile `node analiz/adim11_ekran.js kanit/adim11-kibana-pano-teslim.png` ekranı alındı. Pano oluşturulmadan önce nesne kimliklerinin mevcut olmadığı kontrol edildi. Kibana kendi sistem indekslerine ve yeni saved object'lere yazdı; mevcut servis indekslerinin içerikleri değiştirilmedi. API kullanımı ve ES sorgulu Vega yaklaşımı [Elastic saved objects](https://www.elastic.co/docs/api/kibana/v8/group/endpoint-saved-objects) ve [Vega görselleştirme](https://www.elastic.co/docs/explore-analyze/visualize/custom-visualizations-with-vega) belgelerine dayanır.

## Ölçümler

Windows-Yerel canlı doğrulamada Kibana `available`, sürüm 8.15.3; mevcut ES indekslerinde 15 oran ve 155 yol belgesi okundu. Son pencere 2026-12-10 19:35–19:40 UTC: 949 durum kodu bilinen istek, 36 hata, oran yaklaşık **%3,793**, `%15` eşiği aşılmadı. Bu pencere için 13 yol; `/api/arama` ortalama **185,45 ms** ile en yavaş. Tek sorgu anında veri bayattı; kesinleşme bilinmiyor. Bunlar eski pencere özetleridir, gerçek zamanlı tepe yük veya yeni performans ölçümü değildir. `kanit/adim11-kibana-dogrulama.json`, `kanit/olcumler.csv` ve `kanit/adim11-kibana-pano-teslim.png`.

## Kararlar, gerekçeleri ve alternatifleri

Kibana kullanıcı tarafından tamamlayıcı olarak seçildi; uygulama ES sonuçlarını tekrar kullanır. Dört Vega görseli ES sorgusunu doğrudan yapar; Python grafikler ve ES arama seçenekleri hâlâ mevcuttur. Pencere bitişi/grafik zaman eksenleri UTC'dir. Pano `kanit/adim11-kibana-dashboard-teslim.ndjson` dosyasına saved object API ile referanslarıyla dışa aktarıldı; veri/indeks içermez. İçe aktarma başka temiz bir Kibana ortamında test edilmedi.

Trafik paneli yalnız durum kodu bilinen kayıtların beş dakikalık pencere sayısıdır. 1 dakika kayan pencereler örtüşür; sayılar toplanarak tekil istek sayısı elde edilmez. Yavaş yol paneli son pencereye ait ortalama süreye dayanır; p95 verisi ayrıca ES'de vardır. İlk iki grafik ve yol görseli sorgusu en çok 1.000 belge alır; daha büyük geçmiş veya çok yüksek yol sayısı için bütün veriyi göstermeyebilir. Üstteki Kibana zaman/KQL filtresi doğrudan sorgulara uygulanmaz; bu hem pano başlığında hem README'de belirtilir.

## Sorunlar

Pencere bitişi veya son yayın zamanı 600 saniyeyi aşarsa `BAYAT`, pencere başlangıcı veya yayın zamanı gelecekteyse `GELECEK ZAMAN`; aksi hâlde `GÜNCEL` gösterilir. Hesap sayfa/pano yenilendiğinde yapılır; otomatik yenileme yapılandırılmadı. ES çıktısında watermark'ın kesinleşme durumu bulunmadığından daima `GEÇİCİ: kesinleşme bilinmiyor` gösterilir. ES kesintisinde önbellekli sunum yoktur. Kibana yerel güvenlik uyarısı gösterir; üretim güvenlik kontrolleri uygulanmış sayılmaz.

## Eksik kalanlar

Bağımsız temiz Kibana'ya içe aktarma, yoğun yük ve uzun süreli otomatik yenileme denenmedi. Pano, sonuçların kesinleştiği veya 100.000 olay/s kapasitenin karşılandığı anlamına gelmez. Z0 üç üyenin onayı, nihai rapor, sunum ve teslim işlemleri bu çalışmanın dışındadır.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Neden pano eklendi? Şablon 1'in yönergede geçen pano ifadesini tamamlamak ve ES sonuçlarını görsel sunmak için.
2. Trafik çubukları neden toplanmaz? Beş dakikalık pencereler birer dakika kayar; aynı olay birden fazla pencerede bulunabilir.
3. Pano güncel sonucu mu gösteriyor? Son bilinen sonucu gösterir; 600 saniye sınırına göre bayatlığı işaretler, kesinleşme bilgisi yoktur.
