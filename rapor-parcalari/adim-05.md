# Adım 5 — Z6 servis deposu ve Z9 arama

> **Sonraki tamamlayıcı çalışma:** Yönergenin Şablon 1 için pano ifadesi nedeniyle mevcut arama/toplama sorgularına ek olarak Kibana panosu Adım 11'de oluşturuldu. Bu dosyanın aşağıdaki “pano kurulmadı” ifadesi Adım 5 tarihindeki durumu anlatır; güncel durum ve kanıt için `adim-11.md`.

## Yapılanlar

Z8'in `z8-es01-*` pencere sonuçları iki ayrı `z6z9-es01-*` Elasticsearch indeksine, mevcut belge kimlikleri korunarak kopyalandı. `dynamic: strict` eşlemeler kuruldu; ham IP alanı yer almaz. Spark akışı `--es-on-ek z6z9-es01` ile bu indekslere yazıldı ve eşlemenin beklenmeyen alanı HTTP 400 ile reddettiği doğrulandı. Pencere belgeleri değiştirilerek güncellenebilir; ölçülen örnekteki son pencere henüz kesinleşmemiş olabilir.

**Erişim deseni ve tasarım hedefi:**

| Sorgu | Kullanan | Tasarlanan sıklık | Hedef |
|---|---|---|---|
| Son pencerenin 5xx oranı | Pano/uyarı | 30 saniyede bir | p99 ≤ 50 ms |
| Seçilen yolun son pencere özeti | Operatör | İstek üzerine | p99 ≤ 50 ms |
| Son pencerede yavaş yolları sırala | Pano/operatör | 30 saniyede bir veya istek üzerine | p99 ≤ 50 ms |

Sıklıklar kullanım tasarımıdır, ölçülmüş kullanıcı trafiği değildir. Bu desenler az sayıda önceden hesaplanmış belge üzerinde filtre, sıralama ve toplama gerektirir. Onaylanan Elasticsearch seçimi mevcut Z8 yazımını ve Z9 aramasını aynı serviste karşılar. Ham olay depolamak yerine özet tutmak daha az veri açığa çıkarır; bunun karşılığı olay düzeyinde arama yapılamamasıdır. Pano uygulaması bu adımda kurulmadı.

## Sorumlu üye

Z6: Üye B; Z9: Üye C. OpenAI Codex kod ve ölçümlerde kullanıldı; servis modeli kullanıcı tarafından onaylandı.

## Çalıştırılan komutlar

`docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim05_servis.py`; akış yazımı `is/akis_hat.py --asama analiz --deney servis-canli --esik 0.15 --es-cikti --es-on-ek z6z9-es01 --available-now`; doğrulama `docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim05_dogrula.py`. Öncesinde aynı deney adına ait temizleme aşaması `--konu z8-uyari --available-now` ile çalıştırıldı. Kurulum betiği mevcut indeks varsa eski özetleri üzerine yazmadan durur; veri silmez. Kullanım ayrıntıları README'dedir.

## Ölçümler

Yerel servis: tek Elasticsearch düğümü, bir shard ve sıfır replika; 15 hata oranı ve 155 yol belgesi. Her sorgu için 20 ısınma, ardından 300 ardışık istek; kapsayıcı içindeki Python istemcisinden HTTP yanıtının tamamına kadar `perf_counter` ile ms, ayrıca Elasticsearch `took`. p50/p95/p99 nearest-rank. Ayrıntılı tüm tekrarlar `kanit/olcumler.csv`, sorgu ve sonuçlar `kanit/adim05-servis-arama.json` içindedir. Makine: Windows-Yerel.

| Sorgu | İstemci p50 | İstemci p95 | İstemci p99 | ES took p99 | 50 ms hedefi |
|---|---:|---:|---:|---:|---|
| Son hata oranı | 5,90 ms | 13,04 ms | 20,66 ms | 9 ms | Bu deneyde karşılandı |
| Yol arama | 4,37 ms | 6,63 ms | 8,88 ms | 4 ms | Bu deneyde karşılandı |
| Yol toplama | 4,23 ms | 9,14 ms | 15,33 ms | 6 ms | Bu deneyde karşılandı |

Bu küçük veri ve tek istemci deneyi yoğun eşzamanlı yük, büyük indeks, ağdaki gerçek kullanıcılar veya başka makineler için performans garantisi değildir. ES `took` istemci/ağ süresini içermez; hedefle karşılaştırmada istemci süresi kullanılır.

Z9 aramasında `term yol_norm=/api/arama` ve son pencere bitişi filtresi bir belge döndürdü. Aynı pencereyle sınırlandırılmış `terms yol_norm` + `avg ortalama_ms` toplaması `/api/arama` için 185,45 ms, `/hesabim` için 117,12 ms verdi. Bunlar **pencere özeti** değerleridir; kayan pencerelerin sayıları toplanıp tekil olay sayısı gibi kullanılmaz. Tam istek ve yanıtlar kanıtta yer alır.

## Kararlar, gerekçeleri ve alternatifleri

İki belge türü: pencere başına `durumlu`, `hata`, `oran`, `esik_asildi`; pencere ve yol başına `yol_norm`, `istek`, `ortalama_ms`, `p95_ms`. Pencere başlangıcı/bitişi ve yol, Z8'de deterministik belge kimliğini oluşturur; tekrar yazım aynı belgeyi günceller. Boyutlar belgeye gömülüdür, ES join gerekmez. `window.start/end` ve yayın zamanı `date`, yol `keyword`, sayımlar `long`, oran ve süreler `double`, eşik `boolean`; beklenmeyen alanlar reddedilir. `yol_norm` üzerinde tam eşleşme ve toplama için `keyword`, isteğe bağlı kelime araması için `metin` alt alanında yerleşik `standard` analizör kullanılır. Yol kimlikleri tam eşleşme gerektirdiği için ana alan analiz edilmez; dil odaklı Türkçe analizör bu yol alanı için gerekli görülmedi. `_analyze` yanıtı kanıtta. Olay bazlı `ajan` metin araması bu seçimin kapsamı dışındadır.

Yerelde tek shard ve replika 0, tek düğümün sınırlamasıdır. Varsayılan yönlendirme `_id` hash'iyle yapılır; yalnızca artan zaman anahtarına dayalı özel yönlendirme veya bütün sıcak yazmayı tek günlük indekse yığmak sıcak nokta oluşturabilir. Üretimde çoğaltma, shard sayısı ve gerçek sorgu/yazma yükü ayrıca sınanmalıdır; burada sıfır replika dayanıklılık sağlamaz.

## Sorunlar

İlk p99 ölçümü Spark'ın aynı veriyle daha sonra yeniden yazmasından önce yapıldı; her iki durumda belge sayıları aynıydı. Ölçümde 170 özet belge vardı ve aktif ağır iş yürütülmedi. Strict test beklenmeyen alanı reddetti; yanlış alan veya bağlantı hatası akış işini başarısız kılar. Spark `foreachBatch` sonuçları sürücüye toplar; büyük pencere/kardinalite altında bellek ve performans ayrıca sınanmalıdır.

## Eksik kalanlar

Z6/Z9'un istenen temel model, arama, toplama ve p99 kanıtları tamamlandı. Olay düzeyinde arama onaylanan modelin dışındadır. Çok kullanıcılı ve tepe yükte p99, yüksek erişilebilirlik, servis indekslerinin başka makinede sıfırdan kurulumu ve Z8'in Elasticsearch'ü içeren çökme deneyi ayrıca doğrulanmadı. Z11 sıcak bölüm notu `rapor-parcalari/z11-on-notlar.md` içindedir; gerçek arıza deneyi henüz yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. Neden Elasticsearch? Özetleri ve istenen filtre/toplama sorgularını aynı serviste sunuyor; küçük yerel deneyde üç sorgunun istemci p99'u 50 ms altındaydı.
2. Neden yol `keyword`? Tam yol filtresi ve toplama için tek bir değişmez değer gerekir; metin alt alanı yalnızca isteğe bağlı sözcük aramasıdır.
3. Tekrarlı yazma neden yeni belge üretmiyor? Pencere ve yol değerlerinden belirlenen belge kimliği aynı olduğunda `index` mevcut belgeyi günceller; tüm çökme anları ayrıca doğrulanmamıştır.
