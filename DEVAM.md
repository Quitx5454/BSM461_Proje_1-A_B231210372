# DEVAM — devralan üye ve yapay zekâ aracı için devam raporu

> **Teslim öncesi Git kontrolü:** `origin/main` geliştirme geçmişinin atasıdır; 11 Aralık kontrolünde hızlı ileri alma mümkündü. Bağımsız testin 34 kanıt dosyası ve `3a706aa` düzeltmesi geçmişte mevcut. Rapor/PDF onay durumuna ilişkin en güncel bilgi üstteki onay düzeltmesidir; teslim commit kimliği ve etiket henüz yoktur. Birleştirme ve push kullanıcı onayını gerektirir.

> **Onay düzeltmesi:** Kullanıcı üç üyenin mimari, rapor, katkı ve YZ kullanım beyanlarını onayladığını açıkça bildirdi. Aşağıdaki YZ onayını bekliyor gösteren kayıtlar geçmiş durumdur; teslim commit kimliği ve etiket henüz oluşturulmadı.

> **Sonuç ve katkı beyanı:** Sonuç tablosu kullanıcının verdiği ifadelerle güncellendi. Kullanıcı üç üyenin katkı beyanını onayladığını da bildirdi. Güncel PDF `BSM461_Proje_1-A_B231210372_rapor_kapakli_son.pdf`; YZ beyanına özel onay ve teslim commit kimliği ayrıca bekliyor. Eski onay durumları tarihsel kayıttır.

> **Rapor onayı ve kapak:** Kullanıcı üç üyenin raporu onayladığını bildirdi. Sonuç ifadeleri mevcut ölçümlerin sınırları korunarak dengelendi; kullanıcı kapağıyla `BSM461_Proje_1-A_B231210372_rapor_kapakli_guncel.pdf` oluşturuldu. YZ beyanına özel onay ve fiilî katkı ayrıntıları ayrıca doğrulanmalıdır. Teslim commit kimliği henüz bekliyor; önceki onay durumları tarihsel kayıttır.

> **Sunum son düzenlemesi:** İlk slaytta checkpoint, karantina ve watermark belirginleştirildi; ES ve Kibana ayrıldı. Geç veri kanıt türleri ayrıldı, gerçek akış/pano görüntüleri büyütüldü ve ES toparlanma mekanizmaları eklendi. Sekiz slayt ve 10 dakikalık plan korundu. Demo provası / yedek video henüz yapılmadı. Ayrıntı `rapor-parcalari/adim-19.md`.

> **Sunum hazırlığı:** Sekiz slaytlık PDF/PPTX ve konuşma, demo, soru-cevap rehberleri hazırlandı; planlanan anlatım 10 dakikadır. Canlı demo provası ve yedek ekran kaydı henüz yapılmadı. Grup sunum provası, rapor/YZ/katkı onayları ve teslim işlemleri bekliyor; ayrıntı `rapor-parcalari/adim-18.md`.

> **Bağımsız test güncellemesi:** Zekiye Nur Kırat `8565e76` üzerinde küçük veriyle test yaptı. İlk batch denemesi tek günlük `std=NULL` nedeniyle başarısız oldu; `3a706aa` düzeltmesiyle yalnız batch tekrarlandı ve başarılı kaydedildi. Kafka, ES ve Kibana düzeltmeden önce denendi; Kibana içe aktarımı API ile yapıldı. Kanıtlar `kanit/bagimsiz-test/`; kapasite testi değildir. Aşağıdaki testin beklediğini belirten eski kayıtlar tarihsel durumu gösterir.

> **Güncel rapor düzenlemesi:** Kullanıcının daralttığı kapsam işlendi; `BSM461_Proje_1-A_B231210372.pdf` 20 sayfalık inceleme taslağıdır. Kaynak `rapor-taslak.md`, ayrıntı `rapor-parcalari/adim-15.md`. Bağımsız test, nihai rapor/YZ ve fiili katkı onayları ile teslim commit kimliği bekliyor. Bu çıktı mevcut üretici betiği değiştirilmeden geçici uyarlamayla üretildi; kalıcı eski betik aynı şema ve görüntü boyutunu üretmez.

> **Güncel grup bilgisi ve onay:** Mimari şema için üç üyenin onayı kullanıcı tarafından doğrulandı. Kapak ve katkı taslağı gerçek üye isimleriyle güncellendi; fiilî katkılar ile nihai rapor ve YZ beyanı onayları bekliyor. Bağımsız test Zekiye Nur Kırat tarafından yapılacak; [rehber](bagimsiz-kurulum-rehberi.md) ve [kanıt şablonu](kanit/bagimsiz-test-sablonu.md) hazır, test henüz yapılmadı. Aşağıdaki eski onay ifadeleri tarihsel durumdur.

> **Z12 rapor taslağı:** `rapor-taslak.md` yönergedeki bölümleri, YZ beyanı ve kaynakçayı birleştirir. `BSM461_Proje_1-A_B231210372.pdf` 17 sayfalık inceleme taslağıdır; gerçek katkılar, nihai rapor/YZ onayları, temiz kurulum ve teslim etiketinin commit kimliği bekler. Kaynak ve oluşturma betiği Git'te; PDF SABİS'e yönelik yerel çıktıdır. `kanit/adim13-rapor-dogrulama.json` önceki taslağa ait yapısal kontrollerdir. Son güncelleme ve kontrol `rapor-parcalari/adim-14.md` içindedir.

> **Kanıt kontrolü:** Windows explain planları teslim için ayrı adlarıyla seçildi; pano son ekran ve NDJSON dışa aktarımı önceki ara dosyalardan ayrıldı. Kritik sayılar ve kaynaklar karşılaştırıldı; ayrıntı `rapor-parcalari/adim-12.md` ve `teslim-oncesi-denetim.md`. Temiz ortam denemesi ve nihai rapor/YZ beyanı onayları hâlâ bekliyor.

> **Z9 tamamlayıcı pano:** Kullanıcı kararıyla Kibana 8.15.3 `pano` profili kullanıldı; ES pencere özetlerinden çalışan dört görselli pano, dışa aktarım ve ekran kanıtı `rapor-parcalari/adim-11.md` içinde. Zaman/KQL filtreleri Vega sorgularına uygulanmaz; güncellik 600 saniye sınırıyla işaretlenir, kesinleşme bilinmez.

> **Z8 ek doğrulaması:** `%30` geç veri deneyinin mevcut Kafka/S3 kayıtları içerik düzeyinde eşleşti (14.990 tekil, eksik/fazla 0); S3'ten yeni checkpoint ile okunan 16 oran ve 203 yol penceresi toplu referansla eşleşti. Bu, özgün geliş sırasının sürekli akışta yeniden oynatılması değildir. Ayrıntı `rapor-parcalari/adim-10.md` ve `kanit/adim10-*`.

> **Kurulum düzeltmesi:** README'de temiz ortam uyarıları ve `es01` kaynak indekslerini oluşturan sıralı akış eklendi; servis ön kontrolü iki kaynak ve iki hedefi yazma öncesi denetler. Docker'da beş ön kontrol testi geçti ve mevcut hedefte güvenli duruş gözlendi. Başka bir üye tarafından temiz ortamda uçtan uca kurulum henüz yapılmadı. Ayrıntı `rapor-parcalari/adim-09.md`.

> **Güncelleme 2026-12-11, Windows-Yerel:** Z11 bağımsız `_refresh` ve karşılaştırma kontrolü tamamlandı, yerel commit `b060586`; düzeltilmiş kesinti otomasyonu uçtan uca tekrar çalıştırılmadı ve toplam toparlanma süresi bilinmiyor. Z10 raporu/güncel v2 grafikleri `rapor-parcalari/adim-07.md`; Z0 şeması ve garanti tablosu `rapor-parcalari/mimari.md`, çalışma raporu `adim-08.md`. Z0 için üç üyenin onayı **bekliyor**. Ham verinin 365 gün saklanması, erişim kısıtı ve şifreleme üretim hedefidir; yerelde uygulanmış sayılmaz. Kalanlar: Z0 üye onayları, Z12, rapor, sunum ve teslim. Bu aşamalarda OpenAI Codex kullanımı YZ beyanına eklenmeli. GitHub'a gönderim için ayrıca onay gerekir.

> **Güncelleme 2026-12-10, Windows-Yerel:** Aşağıdaki 9 Aralık devir metni tarihsel bağlamdır; çelişkide `adim-04.md`–`adim-06.md` geçerlidir. Z8 yerel commit `9cf0f10`, Z6/Z9 `3de3986` ile kaydedildi. Z11'de beş kırılma noktası değerlendirildi ve kullanıcının onayıyla ES yazım aşamasında gerçek kesinti/aynı checkpoint ile tekrar denendi: 15 oran ve 155 yol belgesi referansla eşleşti. Deneyin zaman ölçümünde kontrol betiği hatası oluştuğu için toplam toparlanma süresi bilinmiyor. Ayrıntı ve kanıt `rapor-parcalari/adim-06.md`, `kanit/kirilma-deneyi-elasticsearch.txt`. Gerçek 100.000 olay/s kapasite ve uçtan uca tam bir kez garanti doğrulanmadı. Zaman durumu sorgusu `analiz/servis_sorgu.py` ile sunulur. Devam: Z10 KVKK, Z0, Z12 ve sunum/teslim; hiçbir şeyi silmeden veya GitHub'a göndermeden önce proje onay kuralına uyun. Bu aşamalarda OpenAI Codex kullanımı YZ beyanına eklenmeli.

Yazıldığı an: **2026-12-09, Adım 3 sonu** (yönerge Adım 1–8 ve 10 bitti). Bu dosya tek başına yeterli olacak biçimde yazıldı: bu depoyu ilk kez açan biri önceki sohbetleri görmeden devam edebilmeli.
Önceki işlerin hepsi tek bir makinede yapıldı: **Mac-M2-16GB** (macOS, 8 CPU, ana makine 16 GiB, Docker'a 7,75 GiB; adim-01). Kullanılan yapay zekâ aracı Claude Code'du (§a.6).

**Okuma sırası:**
1. bu dosya,
2. [AGENTS.md](AGENTS.md) (= [CLAUDE.md](CLAUDE.md); kurallar ve kararlar),
3. [README.md](README.md) (kurulum),
4. [rapor-parcalari/](rapor-parcalari/) altında `adim-01.md`, `adim-02.md`, `adim-03.md` ve `mimari.md`.

---

## a. Proje özeti

1. **Ders:** BSM 461 Büyük Veriye Giriş — Dönem Projesi.
   - Yönerge: "Proje-Odevi.pdf", 27 sayfa. Depoda **yok**: `yonerge/` `.gitignore`'da. Dersin sayfasından alıp depo kökünde `yonerge/Proje-Odevi.pdf` olarak koyun.
   - Kit: https://github.com/sumeyyekaynak/bsm461-proje-kit (`bf6b716`). İçeriği depo kökünde; kendi README'si [kit-README.md](kit-README.md).
2. **Şablon 1:** web sunucu log analizi. **Grup kodu: B231210372** (üyelerin en küçük öğrenci numarası; dosyalarda ve her üretici komutunda kullanılır). **Şube: 1-A.**
   - Depo: `BSM461_Proje_1-A_B231210372`, GitHub'da açık: https://github.com/Quitx5454/BSM461_Proje_1-A_B231210372
   - Üye adları ve numaraları teslime kadar hiçbir dosyaya yazılmaz; her yerde **Üye A, Üye B, Üye C** kullanılır. Adlar en sonda kapak ve katkı beyanına eklenir.
3. **Son teslim: 11 Aralık 2026 Cuma 23.59. Hedef: 18.00'e kadar teslim.** Bu saatten sonra teslim kabul edilmez.
   - **SABIS:** rapor PDF (`BSM461_Proje_1-A_B231210372.pdf`, en fazla 25 sayfa, ekler hariç) ve sunum PDF (`BSM461_Proje_1-A_B231210372_sunum.pdf`). Grubun yalnızca bir üyesi yükler.
   - **GitHub:** kod ve `kanit/`. Teslimden önce `teslim` etiketi oluşturulur ve gönderilir; etiketin commit kimliği rapor kapağına yazılır.
   - Teslim saatinden sonra oluşturulan ya da taşınan etiket kabul edilmez.
4. **Senaryo kartı** (`kanit/senaryo.txt`, aynen):

   ```
   SENARYO KARTI · grup B231210372 · şablon log
   ────────────────────────────────────────────────────────────────
   Sistem             bir e-ticaret sitesi
   Ortalama hız       saniyede 25.000 istek
   Tepe yük           en yoğun saatte ortalamanın 4 katı
   Uyarı süresi       akış sorusunun cevabı en geç 600 saniyede çıkmalı
   Geç veri           olayların %5'i en fazla 10 dakika geç gelir
   Kayıp sınırı       sayıma girmeyen (geç kalıp atılan): olayların en fazla %1'i
   Saklama            ham veri 365 gün saklanır
   Servis sorgusu     p99 en fazla 50 ms
   ────────────────────────────────────────────────────────────────
   Bu kart sizin sisteminizin GERÇEK koşullarıdır. Ölçek (Z1), Kafka bölüm sayısı ve watermark (Z8),
   servis deposu (Z6) kararlarınızı bu sayılara dayandırın. Kitteki veri bu sistemin bilgisayarınıza
   sığacak kadar küçültülmüş bir örneğidir: hızı --hiz ile siz seçersiniz; geç veri oranı ve gecikmesi
   bu karttaki gibidir. Koşullar birbiriyle çelişebilir — hangisinden ödün verdiğinizi gerekçelendirin.
   ```
5. **Sorular.**
   - Akış: (1) Son 5 dakikada 5xx oranı eşiği aştı mı? (2) Hangi yol en yavaş?
   - Toplu: (1) Günün saatine göre trafik nasıl değişiyor? (2) En çok hata üreten yollar hangileri? (Toplu sorular cevaplandı: G1, G2.)
6. **Hat:** web sunucuları (kitte `araclar/uretici.py`) → Kafka 4.0.0 (`web-loglari`) → Spark 3.5.3 Structured Streaming → Elasticsearch 8.15.3. Ayrıca S3 (SeaweedFS 4.48) `s3://ham/log/` → Spark + Delta 3.2.1 toplu hat → `s3://tablolar/log_*` → (Elasticsearch) → Python grafikleri. Kibana ve MongoDB **kullanılmıyor**.
7. **Yapay zekâ kullanımı** (Z12 beyanına girecek; şimdiye kadarki kayıt):
   - Adım 1–3'te **Claude Code** (Anthropic; model Claude Opus 5.5) kullanıldı: komutlar, ölçüm betikleri (`is/`, `analiz/`), rapor parçaları (`rapor-parcalari/`), bu dosya.
   - Kararlar her seferinde ilgili üyeye seçenekler ve ölçümlerle soruldu; yanıtlar adım raporlarındaki "Kararlar" başlığında.
   - Yeni makinede kullanılan araç ve adımlar beyana eklenmeli.

## b. Kararlar ve gerekçeleri

Hepsi onaylandı. Kaynak: CLAUDE.md'deki numaralı kararlar ve adım raporları.

| # | Karar | Gerekçe (ölçüm) | Sorumlu | Kaynak |
|---|---|---|---|---|
| — | Şablon 1, kitin kendisi; Elasticsearch hem **servis deposu** hem **arama**; Kibana ve MongoDB yok; grafikler Python (matplotlib) ile; yönergede olmayan bileşen eklenmez | En sade çözüm | Ortak | CLAUDE.md |
| — | `docker-compose.yml`: S3 sağlık denetimi `localhost` → `127.0.0.1` | Kapsayıcıda `localhost` → `::1`; SeaweedFS orada dinlemiyor; `s3` unhealthy kalıyor, bağımlı servisler başlamıyordu | Ortak (onaylı) | adim-01 Sorun 4 |
| 1 | **Tekrar ayıklama tam kayıt üzerinden** (8 alanın hepsi) | Olay kimliği yok; `(olay_zamani, ip, yol, yontem)` tekil değil (Adım 1: 64 çift; toplu: 12 satır) | Üyeler | CLAUDE.md |
| 2 | **`yol_norm`:** sayısal kimlikli yol parçası `{id}` olur (`/urun/12` → `/urun/{id}`); regex `/[0-9]+(?=/|$)` | 1.011 farklı ham yol → 13 `yol_norm`; ham yol düzeyinde aykırı yol yok (en büyük z +3,67 < Bonferroni 4,06) | Üyeler | adim-03 §6 |
| 3 | **Kapasite:** Kafka ve akış tepeye (100.000 olay/s), depolama ortalamaya göre planlanır | 600 s uyarı sınırı; ortalamaya göre planlanırsa tepe saatte gecikme birikir | Üyeler | CLAUDE.md |
| 4 | **Parquet kodeği zstd** | JSON'un %7,53'ü; snappy'den %16,7 küçük; okuma farkı gürültüde | Üye A | adim-02 Z2 |
| 5 | **Bölüm anahtarı `ip+yol_norm`** | 8 bölümde en dolu ÷ ortalama 1,460 (`ip`: 2,522; en sık IP %27,8). Kafka anahtarı hâlâ `ip`: **üretici Adım 11'de değiştirilecek** (`uretici/` açılır) | Üye A (uygulama Üye C) | adim-02 Z3 |
| 6 | **S3 düzeni `tarih=YYYY-MM-DD/`, gün başına tek dosya** | İskeletin 112 küçük dosyası → 14; sorgu 0,409 → 0,221 s | Üye C | adim-02 Z4 |
| 7 | **Ağ bölünmesi: alım C, sunum A** | Kafka ve S3 tutarlılık (üretimde RF=3, `min.insync.replicas=2`, `acks=all`); ES ve grafikler son sonucu "bayat" işaretiyle gösterir. PACELC: alım PC/EC, sunum PA/EL | Üye A | adim-02 Z3 |
| 8 | **Karantina:** `olay_zamani`/`ip`/`yontem` eksik ya da null → ayrı Delta tablosu (`log_karantina`); `bayt`/`ajan` null ana tabloda kalır | ip olmadan join ve maskeleme yapılamaz | Üyeler | adim-03 §5 |
| 9 | **Temizleme sırası:** kirli ayırma → tam kayıt ayıklama → `yol_norm` → `ip_bilgisi` join → HMAC-SHA256 maskeleme (`ip_maskeli`, ham `ip` atılır) → toplulaştırma | Join açık IP ister; maskeleme join'den hemen sonra | Üyeler | adim-03 |
| 10 | Z5 performans kararı yalnızca broadcast join açık ↔ kapalı | "Tek karar" | Üyeler | CLAUDE.md |
| 11 | **Gizli anahtar** `.env` içinde `IP_MASKE_ANAHTARI` (64 hex); değer hiçbir dosyaya yazılmaz; iş `/kit/.env`'den okur | KVKK; düz SHA-256 IPv4 uzayında geri çevrilebilir | Üyeler | README §3 |
| 12 | `yol`/`durum`/`sure_ms` null ana tabloda kalır; T2'de `durum` null 5xx paydasına girmez, `yol` null "(bilinmiyor)" | T1'den satır düşmesin | Üye A | adim-03 §5 |
| 13 | **Saat dilimi:** "günün saati" Europe/Istanbul; `tarih=` bölümü UTC | IP'lerin 1.841/2.000'i TR | Üye B | adim-03 |
| 14 | **Z7 ikinci yazma:** üretici `--toplu 214285 --gun 1 --ekle` (geç gelen ek parti); T1/T2 sürüm 0 üzerinden | Karantina kayıtları doğrulanabilir biçimde düzeltilemez | Üye B | adim-03 §8b |
| 15 | **Broadcast join açık, varsayılan 10 MB eşik** | T2 zinciri 4,271 s ↔ 4,694 s (kapalı); shuffle Exchange 3 ↔ 5; sonuç aynı | Üye B | adim-03 §4 |
| 16 | **Küçük dosyalar Delta OPTIMIZE ile birleştirilir;** `VACUUM` yok | Ek parti 8 küçük dosya yazmıştı; 9 → 1, `log_olay` v2 | Üye C | adim-03 §8c |
| — | KVKK: IP **join'den sonra** HMAC-SHA256 ile maskelenir (takma adlandırma, anonimleştirme değil). Ham katmanda (Kafka, `s3://ham`) IP açık: **Adım 13'te karara bağlanacak** | Kişisel veri; anahtarsız hash geri çevrilebilir | Üye A | adim-01 KVKK |
| — | Z1: **dağıtık** (365 gün Parquet zstd 10,63 TB; 3 kopya 31,90 TB); ilk tıkanan depolama, hız açısından ES (hipotez) | H1 eşikleri ders slaytıyla **karşılaştırılmadı** | Üye C | `kanit/olcek-hesabi-v2.txt` |

## c. Durum tablosu (puanlar yönerge 9.1)

| Bileşen | Puan | Durum | Sorumlu | Önemli sayılar | Kanıt |
|---|---|---|---|---|---|
| **Z0** Mimari şema + garanti tablosu | 8 | **mimari onayı doğrulandı** | Ortak | Sürümler, veri akışları ve garantiler belgeli; üç üyenin mimari onayı kullanıcı tarafından doğrulandı | `rapor-parcalari/mimari.md`, `adim-08.md` |
| **Z1** Ölçek ve eşik | 3 | **bitti** | Üye C | Tepe 100.000 olay/s = 17,91 MB/s; 179,05 B/olay; 365 gün JSON 141,16 TB, Parquet zstd 10,63 TB; karar dağıtık. H1 eşikleri genel kabulle, "ders slaytıyla karşılaştırılacak" | `kanit/olcek-hesabi-v2.txt`, adim-02 §8 |
| **Z2** Dosya biçimi | 5 | **bitti** | Üye A | 540,16 MB JSON → 40,68 MB Parquet zstd (0,0753); sorgu JSON 1,010 s, şema çıkarımlı 2,131 s, Parquet zstd 0,269 s; PushedFilters ve ReadSchema explain'de | `kanit/adim02-z2-*.txt`, `adim02-explain-z2.txt` |
| **Z3** Bölümleme, çoğaltma, tutarlılık | 7 | **bitti** (Kafka anahtarının uygulanması Adım 11'de) | Üye A | En dolu ÷ ortalama: ip 2,522 → `ip+yol_norm` 1,460 (tuzlama c 1,231); 5.942 tekrar; alım C / sunum A; PACELC | `kanit/adim02-z3-*.txt`, `adim02-cogaltma-kit.txt` |
| **Z4** Nesne deposu ve dosya düzeni | 3 | **bitti** | Üye C | 112 → 14 dosya, sorgu 0,409 → 0,221 s; OPTIMIZE 9 → 1; atomik rename yok (Z7 deneyi) | `kanit/adim02-z4-dosya.txt`, `adim03-optimize.txt` |
| **Z5** Toplu işleme | 10 | **bitti** | Üye B | explain-1/2 yorumu; Spark UI (stage 38: 6,8 s, en çok ÷ medyan 1,014); broadcast 4,271 ↔ 4,694 s; map/shuffle/reduce yazısı | `kanit/explain-1.txt`, `explain-2.txt`, `spark-ui-1.png`, `spark-ui-2.png`, `adim03-broadcast-olcum.txt` |
| **Z6** Servis deposu | 4 | **temel gereksinimler tamamlandı** | Üye B | Pencere özeti; 3 sorgu p99 20,66 / 8,88 / 15,33 ms; küçük veri ve tek istemci | `adim-05.md`, `kanit/adim05-servis-arama.json` |
| **Z7** Tablo biçimi | 5 | **bitti** | Üye B | 10 kesme deneyi: Delta hep 3.000.000 satır `surum=0`; çıplak Parquet ya veri kaybı ya hatasız %21,4 yarım okuma; `versionAsOf` 0/1/2 = 2.992.373 / 3.206.125 / 3.206.125 | `kanit/delta-atomik-*.txt`, `adim03-z7-ekle.txt`, `adim03-optimize.txt` |
| **Z8** Akış hattı | 10 | **deneyler yapıldı; tepe kapasite doğrulanmadı** | Üye C | 71 bölümde sıcak nokta; watermark ve S3 yeniden başlatma deneyleri | `adim-04.md`, `z11-on-notlar.md` |
| **Z9** Arama | 3 | **temel gereksinimler tamamlandı** | Üye C | Strict mapping, standard alt alan, yol araması ve toplama | `adim-05.md`, `kanit/adim05-servis-arama.json` |
| **Z10** Veri kalitesi ve bulgular | 7 | **rapor parçası ve güncel kanıt hazır** | Üye A | KVKK, tek kirli veri tablosu ve v2 grafikleri; 600+ durum 0; üretim gizlilik kontrolleri öneri | `adim-07.md`, `kanit/adim07-*` |
| **Z11** Nerede kırılır? | **20** | **temel gereksinimler tamamlandı; sınırlar raporda** | Deneyler A/B/C, derleme ortak | Beş kırılma noktası; gerçek ES kesintisi ve tekrar; toparlanma süresi kaydedilemedi | `rapor-parcalari/adim-06.md`, `kanit/kirilma-deneyi-elasticsearch.txt` |
| **Z12** YZ beyanı + rapor düzeni + çalıştırılabilirlik | 5 | **yapılmadı** | Ortak | README sıfırdan rehber olarak yazıldı; başka makinede **denenmedi** | `README.md` |
| **Sunum** ve sorulara cevap | 10 | **yapılmadı** | Ortak | — | — |

Toplam 100 puan. Z10 rapor parçası ve Z0 teknik içeriği hazır; mimari onayı kullanıcı tarafından doğrulandı. Nihai rapor/YZ ve katkı onayları, bağımsız test, sunum ve teslim sürüyor; Z8 tepe yük kapasitesi doğrulanmadı.

## d. Yeni makinede kurulum ve mevcut duruma gelme

Kurulum [README.md](README.md) §1–§4'te. Kontrol listesi:

1. [ ] Docker Desktop kurulu; **Docker'a en az 7 GB bellek** (Windows: `.wslconfig`, README §1).
2. [ ] Depoyu klonlayın; `yonerge/Proje-Odevi.pdf` dosyasını elle koyun.
3. [ ] README §4 adım 1–3: `docker compose up -d`, `docker compose --profile arama up -d`, doğrulama. Hiç ❌ olmamalı.
   - Windows'ta S3 "unhealthy" kalırsa: denetimin `127.0.0.1` ile yazıldığından emin olun (README §2.1).
4. [ ] `.env` oluşturun (README §3).
   - Yeni anahtar yeni maskeler üretir; bu beklenen bir durum.
   - Akış hattı ile ES'e yazılan toplu sonuçlar aynı `ip_maskeli`'yi kullanacaksa ikisi de **bu makinedeki** anahtarla üretilmeli: toplu hattı burada yeniden çalıştırın.
5. [ ] README §4 adım 6–11: toplu veri, `toplu_hat.py`, grafikler, ek parti, Z7 eki, OPTIMIZE. **Sıra önemli:** `toplu_hat.py` ek partiden önce çalışmalı.
   - Bu tabloları Z6/Z9 (ES'e toplu sonuç yazmak) için kuruyorsunuz. Adım 3 deneylerini (broadcast, atomik) yeniden yapmak **gerekmez**; kanıtları depoda.
6. [ ] **Adım 3 kanıtlarını koruyun.** `toplu_hat.py` ve öteki betikler `kanit/` altındaki çıktılarının üzerine yazar.
   - Tabloları kurmak için çalıştırdıktan sonra raporun dayandığı Mac kanıtlarını geri alın: `git restore kanit/adim03-*.txt kanit/adim03-*.csv kanit/explain-*.txt kanit/g1-*.png kanit/g2-*.png`.
   - `kanit/olcumler.csv`'ye eklenen yeni satırlar yeni makinenin adıyla kalabilir.
7. [ ] **Ölçüm kuralı.** Her ölçüm `kanit/olcumler.csv`'ye eklenir. Sütunlar: `tarih, adim, ne_olculdu, kosul, tekrar_no, deger, birim, makine`.
   - `makine` sütununa **yeni makinenin adı** yazılır (ör. `Win-i7-16GB`): `docker compose exec -e MAKINE=<ad> …` (`analiz/olcum.py` okur). Ana makinede çalışan Python'da `MAKINE=<ad> python3 …`.
   - Süre ölçümünde 1 ısınma + 3 tekrar alınır (`olcum.sure_olc`, `olcum.sure_yaz`); ölçüm sırasında başka ağır iş çalışmaz.
   - **Farklı makinelerin süreleri birbiriyle karşılaştırılmaz.**
   - Raporda olup `olcumler.csv`'de olmayan sayı kalmamalı.
8. [ ] Docker'daki veri (S3, Delta, Kafka, ES) depoda yok. Bizim tarihlerimiz (2026-11-25 … 2026-12-08) veri 2026-12-09'da üretildiği için öyle; başka gün üretilirse `tarih=` değerleri kayar (README §5).

## e. Kalan işler — sırayla

Rapor bölüm numaraları yönerge Bölüm 6'ya göredir. Her adım bitince `rapor-parcalari/adim-NN.md` yazılır (sıradaki `adim-04.md`), yerel commit atılır, terminale en fazla 8 satır özet verilir.

### 1) Yönerge Adım 11 — Akış hattı · Z8 (tarihsel plan; sonuçlar adim-04.md)

**Ne yapılacak:**

- **Konu tasarımı.**
  - Bölüm sayısını kartın tepe yüküne göre **hesaplayın**: tepe 100.000 olay/s = 17,91 MB/s (Z1; olay başına 179,05 B).
  - Formül: bölüm sayısı ≥ tepe olay/s ÷ **ölçülen** bölüm başına tüketim hızı. Tüketim hızını kitte ölçün: üreticiyi yüksek `--hiz` ile çalıştırın; Spark UI'nin "Structured Streaming" sekmesindeki *Input Rate / Process Rate* değerlerine bakın.
  - Bulunan sayı, tüketici paralelliğine (çekirdek sayısına) göre yuvarlanır ve gerekçelendirilir.
  - Konuyu silip yeniden açmak yönergede var (Adım 11.1). **Konu silmeden önce sorun** (kural 5).
- **Anahtar.**
  - Adım 1 bulgusu: anahtar `ip`, en sık IP mesajların %28,26'sı ve hepsi tek bölümde (3 bölümde en dolu ÷ ortalama 1,314).
  - Adım 2 bulgusu: 8 bölümde `ip` 2,522, `ip+yol_norm` 1,460.
  - Karar 5 gereği anahtar `ip+yol_norm`. Bunun için **kitin üreticisi değiştirilmeli**: `araclar/uretici.py` → `uretici/uretici.py` kopyası. Yalnızca Kafka anahtarı değişir, değişiklik README'de yazılır.
  - `ip` null olan kirli mesajlarda anahtar `''` ya da `'None'` metni (Adım 1). Bunları hesaba katın.
  - Sıralama garantisi yalnızca bölüm içinde ve aynı anahtar için geçerlidir; bunu yazın.
- **İki akış sorusu** (`is/akis_iskelet.py` iskeletinden türetin; kitin dosyasına dokunmadan `is/akis_hat.py` gibi yeni bir dosya; `is/hat_ortak.py`'deki şema, `yol_norm`, `maske_udf`, `anahtar_oku` yeniden kullanılabilir):
  1. "Son 5 dakikada 5xx oranı eşiği aştı mı?" Pencere 5 dk (kayan pencere öneri; kayma ve gerekçe sizin).
     - Eşik veriye dayanmalı. Toplu veride genel 5xx oranı %6,69; bazı saat kovaları %24,5–24,9'a çıkıyor (adim-03 §6, `kanit/adim03-toplu-hat.txt`).
  2. "Hangi yol en yavaş?" `yol_norm` başına ortalama ve p95 `sure_ms`.
     - Toplu taban: `/api/arama` ortalama 185,1 ms, p95 515,7 ms; `/hesabim` 131,1 ms; ötekiler ~49 ms.
- **Akışta temizlik ve KVKK.**
  - Tam kayıt tekrar ayıklama: `dropDuplicatesWithinWatermark` (Spark 3.5) bütün alanlarla (karar 1).
  - `yol_norm` aynı regex ile.
  - ES'e yazmadan önce ip HMAC ile maskelenir; ham ip ES'e **yazılmaz**.
- **ÖNEMLİ ÇELİŞKİ — watermark ↔ uyarı süresi.**
  - Olayların %5'i en fazla 10 dk geç geliyor; kayıp sınırı %1. Yani geç olayların en fazla %20'si atılabilir. Watermark, geç gecikme dağılımının **en az 80. yüzdeliği** kadar olmalı.
  - Adım 1'de geç gecikmeler 0,54–9,99 dk arasındaydı (n = 135). 80. yüzdelik **ölçülmedi**; Kafka `CreateTime − olay_zamani` ile ölçün. Düzgün dağılım varsayılırsa ~8 dk eder (varsayım). Watermark bu yüzden yaklaşık 8–10 dk olmalı.
  - **append** modunda bir pencerenin sonucu ancak "pencere sonu + watermark" geçince yazılır. 5 dk pencere + 8–10 dk watermark, pencere sonundan itibaren bile **600 s uyarı sınırını aşar**.
  - Seçenekleri **ölçerek** karşılaştırın; her birinde iki şeyi ölçün: pencere sonundan çıktıya geçen süre ve sayılmayan olay sayısı.
    - (A) **update modu + uzun watermark:** ilk cevap 600 s içinde gelir, geç olaylar sonucu sonradan düzeltir. ES'e idempotent upsert gerekir (belge kimliği = pencere başlangıcı + `yol_norm`). Ödün: sonuç kesinleşene kadar değişebilir.
    - (B) **append + kısa watermark:** sonuç tek ve kesin, ama kayıp artar. %1'i aşabilir; ölçün.
    - (C) İkisi birlikte (hızlı uyarı + kesin sayım): daha karmaşık.
  - Hangi koşuldan ödün verildiğini yazın; karar Üye C'ye sorulur (kural 7).
- **Watermark deneyi** (🔴 zorunlu).
  - Aynı süre boyunca iki çalıştırma: kartın oranıyla (`--gec-orani` vermeden, %5) ve `--gec-orani 0.3`.
  - Sayılmayan olay = üreticinin "gönderilen" sayısı − çıktınızdaki toplam. `StreamingQueryProgress` içindeki `stateOperators[].numRowsDroppedByWatermark` de kullanılabilir.
  - **Dikkat:** üretici bazı olayları iki kez gönderir ve bunları "gönderilen"e katmaz. Bu yüzden çıktı gönderilenden fazla da çıkabilir; farkı açıklayın. Tekrarı akışta ayıklıyorsanız fark küçülür.
- **Yeniden başlatma deneyi ve teslim garantisi.**
  - İş `--cikti s3` ile çalıştırılır. Kitte bu kip append + Parquet + checkpoint `s3a://islenmis/_checkpoint/<şablon>/`.
  - Yarıda durdurun, yeniden başlatın. Olay kayboldu mu, iki kez sayıldı mı? Sayın.
  - Garantiyi bu deneyle kanıtlayın: checkpoint (offset) tek başına en az bir kez sağlar; dosya sink'inin `_spark_metadata` günlüğü ya da Delta commit'i ile birlikte tam bir kez olur, üreticinin tekrarları da ayıklanırsa.
  - Not: `docker exec` sinyali iletmez; dışarıdan durdurmak için sinyali kapsayıcının içinde gönderin (§f.10).
- **Üretici ayarları:** kitte `acks=all` ve idempotent. Ne sağladığını ve bedelini yazın; isteğe bağlı olarak `--acks 1` ya da `--idempotent-kapali` ile farkı ölçün.

**Rapora girer:** bölüm 8 (Akış hattı): konu tasarımı, anahtar, pencere, watermark ve çelişkinin çözümü, iki deney, teslim garantisi.
**Bitti sayılır:** iki geç veri oranının ölçümü ve yeniden başlatma deneyinin sonucu raporda.
**Bu adımda yapılabilir:** Z11 Kafka durdurma deneyi (Üye C, §4).

### 2) Yönerge Adım 9 + 12 — Z6/Z9 (tarihsel plan; sonuçlar adim-05.md)

- `docker compose --profile arama up -d`; örnek: `docker compose exec araclar python araclar/arama_ornek.py`.
  - `araclar` kapsayıcısında `elasticsearch` Python istemcisi var.
  - `spark` kapsayıcısında **yok**; `requests` de yok. Spark'tan yazacaksanız `foreachBatch` içinde standart kitaplık `urllib` ile `_bulk` kullanın, ya da sonucu S3/Delta'ya yazıp `araclar`'dan yükleyin.
- **Erişim deseni tablosu** (Z6, 🔴): her sorgu için ne, kim, ne sıklıkla, en fazla kaç ms. Kart sınırı **p99 ≤ 50 ms**. Adaylar:
  - son 5 dk 5xx oranı (akış, panoda sık yenilenir),
  - en yavaş yollar (akış),
  - T1 saatlik trafik ve T2 hata yolları ile ülke/kurum kırılımı (toplu, günde bir),
  - olay düzeyinde log araması (yol, durum, ajan).

  Seçimin gerekçesi bu tabloya dayanmalı.
- **p99'u gerçekten ölçün.** Aynı sorguyu ısınmadan sonra yüzlerce kez çalıştırın (ör. 1.000). İstemci tarafı gecikmeyi (`time.perf_counter`) ve ES'in `took` değerini kaydedin; p50/p95/p99'u hesaplayıp `olcumler.csv`'ye yazın. Sınırla karşılaştırın.
- **Veri modeli ve eşleme.**
  - ES belge deposu: `ulke` ve `kurum_turu` gibi boyut alanları belgeye gömülür (join yok).
  - Eşleme önerisi: `yol_norm`, `yol`, `yontem`, `ulke`, `kurum_turu`, `ip_maskeli` → `keyword`; `durum` → `short`; `bayt` → `long`; `sure_ms` → `float`; `olay_zamani` → `date`; `ajan` → `text` + `keyword`.
  - **Ham `ip` alanı olmaz**, yalnızca `ip_maskeli`. `dynamic: strict` ile beklenmeyen alan reddedilir.
  - Z1 notu: ham olayların tepe yükte (100.000/s) tek ES düğümüne indekslenmesi ilk darboğaz adayı. Olay düzeyinde mi, yoksa yalnızca pencere sonuçları ve toplu özetler mi yazılacağına karar verin.
- **Shard / bölüm anahtarı ve monoton anahtar riski.**
  - ES varsayılan olarak `_id`'nin hash'iyle yönlendirir.
  - Zaman tabanlı indekslerde (`log-YYYY.MM.DD`) bütün yazmalar bugünün indeksine gider. Zamanla artan bir yönlendirme anahtarı da tek bir shard'ı sıcak yapar.
  - Kitte tek düğüm ve replika 0; üretimde ne olmalı?
- **Z9:** en az bir **arama** ve bir **toplama** sorgusu; rapora sorgu ve sonucu girer.

**Rapora girer:** bölüm 9 (Servis deposu ve arama).
**Bitti sayılır:** erişim deseni tablosu ve buna dayanan seçim gerekçesi; en az bir arama ve bir toplama sorgusu raporda.

### 3) Yönerge Adım 13 — Veri kalitesi · Z10 (7) · Üye A

- **KVKK notunun son hâli.** Taslak `adim-01.md` dosyasında. Gerçekten yapılanlar şunlar:
  - join'den sonra HMAC-SHA256,
  - ham `ip` sütunu temiz tabloda ve karantinada yok,
  - anahtar `.env`'de,
  - güvenlik denetimi (adim-03).

  **Açık sorun:** ham katmanda (Kafka `web-loglari`, `s3://ham/log/`) IP açık duruyor ve kart "ham veri 365 gün saklanır" diyor. Seçenekler:
  - erişim kısıtı ve şifreleme,
  - ham IP için daha kısa saklama,
  - alımda maskeleme (bu durumda `ip_bilgisi.csv` de aynı anahtarla maskelenir).

  Ayrıca anahtar döndürme politikası yazılmalı. Bu bir takma adlandırmadır, anonimleştirme değil.
- **Kirli veri tablosu:** adim-03 §5'te hazır. Akış tarafında ne yapıldığı eklenir.
- **İki grafik:** `kanit/g1-*.png`, `g2-*.png` ve bulgu cümleleri (`kanit/adim03-grafik-bulgular.txt`) hazır. Son veriyle yeniden çizilecekse `analiz/adim03_grafikler.py`. İsteğe bağlı olarak akış çıktısından bir grafik.

**Rapora girer:** bölüm 10. **Bitti sayılır:** KVKK notu, kirli veri tablosu ve iki grafik bulgularıyla raporda.

### 4) Yönerge Adım 14 — Z11 (tarihsel plan; sonuçlar adim-06.md)

- **Tablo:** en az 3 kırılma noktası. Sütunlar: kırılma noktası / tetikleyen ne / belirtisi, neye bakınca görülür / ne yaparsınız. "Hiçbir yerde kırılmaz" sıfır puan alır.
- **Denenecekler.** Her biri için kanıt `kanit/kirilma-deneyi-<ad>.txt` (ve ekran görüntüsü). Her deneyde üç şey yazılır: ne görüldü (hata iletisi, gecikme, eksik sonuç), neye bakınca görüldü, gerçek sistemde ne yapılırdı.
  - **Üye A — tepe yük:**
    - `docker compose exec araclar python araclar/uretici.py --grup B231210372 --sablon log --hiz <tepe>` (tepe hızı kartın ×4 çarpanına göre seçin).
    - Akış işinin gecikmesine bakın: Spark UI Process Rate < Input Rate, tüketici gecikmesi.
    - Not: toplu üretici 3.000.000 olayı 34,85 s'de yazmıştı (~86.000 olay/s). Üreticinin kendisi sınır olabilir.
  - **Üye B — toplu iş yazarken S3'ü durdurma:** `docker compose stop s3` (sonra `docker compose start s3`), `toplu_hat.py` çalışırken. Delta tablosu son sürümde mi kaldı, iş ne hata verdi?
  - **Üye C — Kafka'yı durdurma:** `docker compose stop kafka`, üretici ve akış işi çalışırken. Üretici ne yapıyor (tampon, zaman aşımı, kayıp)? Akış işi yeniden başlayınca ne oluyor?
  - **Gerçekten yaşanmış bir kırılma** (Adım 1): S3 sağlık denetimi IPv6 `::1`'e gidiyordu. `s3` unhealthy kaldı, `spark`/`araclar`/`s3-kur` hiç başlamadı. Belirti `docker compose ps` ve `docker inspect` çıktısındaydı; çözüm `127.0.0.1` oldu (adim-01 Sorun 4).
  - **Kanıtı hazır bir kırılma:** S3'te atomik rename yok. Çıplak Parquet yazımı commit sırasında kesilince okuyucu hatasız biçimde verinin yalnızca %21,4'ünü (642.855 satır) görüyor; Delta'da önceki sürüm bütün kalıyor (`kanit/delta-atomik-*.txt`, adim-03 §8a).
  - Ek adaylar (ölçümlü): sıcak IP %27,8 → tek bölüm; 1 GiB sürücüde spill (stage 38: 588,7 MiB); tek Kafka düğümü ve RF=1; tek ES düğümü, replika 0; geç veri patlaması (`--gec-orani 0.5`).

**Rapora girer:** bölüm 11, en az 2 sayfa. **Bitti sayılır:** üç kırılma noktası tabloda, en az biri denenmiş ve kanıtı `kanit/kirilma-deneyi.*` içinde.

### 5) Yönerge Adım 15 — Mimari son hâli · Z0 (8) · Ortak

- `rapor-parcalari/mimari.md` güncellenir:
  - bütün "?" doldurulur (bölüm sayısı, pencere ve watermark, ES eşlemesi, akış çıktısı),
  - Adım 3 eklenir: Delta tabloları `s3://tablolar/log_olay`, `log_karantina`, `log_t1_saat`, `log_t2_hata_yol`; `matplotlib 3.11.2`; toplu → Delta satırına atomik deney sonucu.
- Garanti tablosunun her hücresi dolu olmalı: kaç kopya, sıra garantisi, bölünmede ne olur.
- Kit sadeleştirmeleri (tek Kafka düğümü, RF=1, tek S3 düğümü `replication=000`, ES tek düğüm, güvenlik kapalı, Spark `local[*]` 1 GiB sürücü) ve üretimde ne olması gerektiği tabloda yazılır.
- Üç üye onaylar. 🔴 Sunum bu şemayla başlar.
- **Bitti sayılır:** şemada "?" yok ve tablonun her hücresi dolu.

### 6) Yönerge Adım 16 — Rapor · Z12 · Ortak

- **Başlıklar bu sırayla** (yönerge Bölüm 6):
  1. Kapak: grup kodu, şube, üyeler, şablon, senaryo kartı, depo bağlantısı, teslim commit kimliği.
  2. Özet (½ s.): sorular, ne kurduk, en önemli üç bulgu.
  3. Mimari (Z0, 2 s.).
  4. Ölçek ve eşik (Z1, 1 s.).
  5. Depolama (Z2, Z4, Z7; 3 s.).
  6. Bölümleme, çoğaltma, tutarlılık (Z3, 2 s.).
  7. Toplu hat (Z5, 3 s.).
  8. Akış hattı (Z8, 3 s.).
  9. Servis deposu ve arama (Z6, Z9; 2 s.).
  10. Veri kalitesi ve bulgular (Z10, 2 s.).
  11. Bu sistem nerede kırılır? (Z11, en az 2 s.).
  12. YZ kullanım beyanı (Z12, ½ s.).
  13. Katkı beyanı (½ s.).
  - Ekler: `dogrula.sh --tam` çıktısı (`kanit/ortam.png`), ek ölçümler.
- **Biçim:**
  - en fazla 25 sayfa (ekler hariç), en az 11 punto,
  - her şekil ve tablo numaralı ve başlıklı, her sayının birimi var,
  - her kaynak kaynakçada; uydurma kaynak −10.
- **YZ kullanım beyanı:** hangi araç, hangi adımda, ne kadarı (§a.7'deki kayıt + yeni makinedeki araç). Beyan etmemek kullanmaktan daha ağır bir sorundur.
- **Katkı beyanı:**
  - Katkı üç üyeye **eşit**.
  - İş bölümü: Üye A Z2, Z3, Z10 ve tepe yük deneyi; Üye B Z5, Z6, Z7 ve S3 durdurma deneyi; Üye C Z1, Z4, Z8, Z9 ve Kafka durdurma deneyi; ortak Z0, Z11 derlemesi, Z12, rapor, sunum.
  - Adlar en sonda yazılır, üçü de onaylar.
- **Sayı denetimi:** bütün sayılar `kanit/olcumler.csv` ile karşılaştırılır. Ölçülmemiş sayıyı ölçülmüş gibi yazmak o bileşeni sıfırlar.
- **Bitti sayılır:** rapor 25 sayfayı aşmıyor ve her zorunlu bileşenin bir başlığı var.

### 7) Yönerge Adım 17 — Son kontrol · Ortak

- **Sıfırdan çalıştırma:** depoyu boş bir klasöre klonlayıp **yalnızca README'deki adımlarla** sistemi ayağa kaldırın. Bunu kodu en az yazan üye yapar. README adımlarıyla sistem kalkmazsa Z5 ve Z8 puanlarının yarısı gider.
- `docker compose --profile arama --profile pano --profile servis down -v` bütün veriyi siler; **önce sorun**.
- Teslim listesi: rapor PDF, sunum PDF, katkı beyanı (raporun son sayfası), kod ve `kanit/` (açık depo). Dosya adlarını denetleyin.
- **Teslim etiketi:**

  ```
  git tag teslim
  git push origin teslim
  git rev-parse teslim      # kapağa yazılacak commit kimliği
  ```

  Etiket teslim saatinden önce oluşturulmalı; sonra taşınamaz. Hedef: Cuma 18.00.
- **Bitti sayılır:** bir üye README ile sıfırdan çalıştırdı, `teslim` etiketi GitHub'da görünüyor, belgeler SABIS'te.

### 8) Yönerge Adım 18 — Sunum · Ortak

- **10 dakika sunum + 2 dakika soru.** 10. dakikada kesilir. **İlk slayt: doldurulmuş omurga şeması.**
- Akış (yönerge 8.2):
  - 0–2 dk: şema,
  - 2–5 dk: en önemli iki karar ve ölçümleri (öneri: broadcast join 4,271 ↔ 4,694 s ve Delta ↔ çıplak Parquet atomik deneyi; ya da watermark kararı),
  - 5–7 dk: sistem çalışırken (canlı ya da yedek ekran kaydı),
  - 7–9 dk: kırılma deneyi,
  - 9–10 dk: bir bulgu (ör. G2: `/urun/{id}` hatanın çoğunu üretiyor ama oranı aynı; sıralamayı trafik belirliyor).
- Her üye kendi kısmını anlatır. Sorular kişiye yöneltilebilir; her üye her kararı savunabilmeli.
- Sunum PDF'i teslimle SABIS'e yüklenir.

## f. Bilinen sorunlar ve tuzaklar (Adım 1–3'te yaşananlar)

1. **Docker Hub zaman aşımı:** ilk `docker compose up -d`'de Kafka imajı inerken `context deadline exceeded`. Komutu yeniden çalıştırmak yetti.
2. **DuckDB `httpfs` indirme hatası:** `araclar` imajı derlenirken `Failed to read connection`. Yeniden derlemek (`docker compose up -d --build araclar` ya da yeniden `up -d`) geçti; kitin Dockerfile yorumu bunun ara sıra olduğunu söylüyor.
3. **S3 unhealthy:** IPv6 `::1` sorunu, `docker-compose.yml`'de düzeltildi (README §2.1). Başka makinede de görülürse bu düzeltme zaten depoda.
4. **Kit iskeletindeki IP payı hatası:** `is/toplu_is.py` 6. bölümde pay son 3 günden, payda bütün tablodan geliyor; %6,0 yazdı. Doğrusu %27,82. `toplu_hat.py`'de düzeltildi; kitin dosyası değiştirilmedi.
5. **Spark UI ekran görüntüsü:** UI iş bitince kapanır. Yöntem:
   1. `toplu_hat.py --bekle` ile çalıştırın; iş bitince bekler.
   2. En uzun aşamayı REST API'den bulun: `http://localhost:4040/api/v1/applications/<app-id>/stages?status=complete`.
   3. Tarayıcıda iki görüntü alın: *Stages* sayfasında *Duration* başlığıyla sıralanmış liste ve `stages/stage/?id=<id>&attempt=0` sayfasının *Summary Metrics* tablosu.
   4. Görüntüleri `kanit/spark-ui-1.png` ve `spark-ui-2.png` olarak kaydedin.
   5. `docker compose exec spark touch /tmp/spark_ui_devam` ile işi bitirin.
   6. Aynı veri metin olarak da alındı: `kanit/adim03-spark-ui-asamalar.txt`.
6. **Üretici `--ekle` olmadan eski veriyi siler** (`s3://ham/log/` altındaki her şey). Kural 5: veri silmeden önce sorulur.
7. **`--gun N` üretim gününe göredir:** `--gun 1 --ekle` yeni bir gün değil, dünü yeniden üretip o güne ikinci dosya ekler.
8. **`toplu_hat.py` ek partiden sonra çalıştırılırsa** 15 dosyayı (3.214.285 satır) okur ve tabloları onunla yeniden yazar. Raporun T1/T2'si 14 gün (3.000.000) üzerinden.
9. **Üretici `ip_bilgisi.csv`'yi her çalıştırmada yeniden yazar.** İçerik aynı (ETag değişmedi); dosya zamanına güvenmeyin.
10. **Sinyal iletimi:** `docker exec` / `docker compose exec` sinyali içerideki sürece iletmez. Bir Spark işini dışarıdan kesmek için sinyal kapsayıcının içinde gönderilir; örnek `analiz/adim03_atomik_kes.py` (BEKCI). SIGINT'te py4j hata izleri (`reentrant call`) görünür; zararsız, çıkış kodu 130.
11. **Bellek:** Spark `local[*]`, sürücü 1 GiB. Spill (stage 38: 588,7 MiB bellek, 131,5 MiB disk) ve `MemoryManager: Total allocation exceeds 95%` uyarıları görülür. Aynı anda tek Spark işi çalıştırın.
12. **Paketler:** `spark` kapsayıcısında pandas, pyarrow, requests ve elasticsearch **yok**. `araclar`'da elasticsearch, duckdb, pandas ve confluent_kafka var. matplotlib kitte yok; README §4 adım 8'deki gibi kurulur.
13. **Saat dilimi:** Spark oturumu UTC (`hat_ortak.oturum_ayarla`). TR saati `F.from_utc_timestamp(..., "Europe/Istanbul")` ile alınır.
14. **JSON şema çıkarımı** bütün veriyi bir kez fazladan okur (2,131 s ↔ elle şema 1,010 s). Şemayı `hat_ortak.SEMA` ile verin.
15. **Windows PowerShell:** `... > .env` dosyayı UTF-16 yazar; README §3'teki kapsayıcı yöntemini kullanın. Satır sonları `.gitattributes` ile LF.
16. **Gizli anahtar:** asla yazdırmayın. Adım 3'te depodaki ve geçici klasördeki 180 dosya, anahtarın kendisi ve 16 karakterlik parçaları için tarandı; sızıntı yoktu. Push'tan önce aynı denetimi tekrarlayın.
17. **Kayan nokta toplamı:** aynı veride `sum(sure_ms)` biçimden biçime son basamakta farklı çıkabilir (adim-02 Sorun 3). Ondalık toplamla doğrulandı.
18. **Ders slaytları depoda ve `yonerge/`'de yok.** H1 eşik tablosu, PACELC ve "Tuzak Köşesi" genel bilgiyle yazıldı ve "ders slaytıyla karşılaştırılacak" diye işaretli. Slayt varsa karşılaştırın, kaynak uydurmayın.
19. **Deney klasörleri** (`s3://tablolar/deney/`, `s3://islenmis/deney/`) yalnızca eski makinenin Docker biriminde vardı. Yeni makinede yoklar; kanıtları `kanit/`'te.
20. **Kişisel bilgi (kural 8):**
    - `kanit/ortam.png` terminal isteminde bir üyenin kullanıcı adı ve makine adı görünüyordu. O kısım gri kutuyla kapatıldı; `dogrula.sh --tam` çıktısının geri kalanı değişmedi, metni `kanit/dogrula-tam.txt` dosyasında. Yeni ekran görüntülerinde istem, kullanıcı adı ve tarayıcı profili görünmemeli.
    - Commit'ler GitHub noreply adresiyle atıldı; eski commit'ler de push'tan önce bu adrese çevrildi. Yeni makinede bu depo için `git config user.email <id>+<kullanıcı>@users.noreply.github.com` ayarlayın (GitHub → Settings → Emails).

## g. Yapay zekâya ilk mesaj önerisi

Devralan üye kendi aracına (Claude Code, Cursor, Copilot, ChatGPT…) şunu yapıştırabilir; `<...>` yerlerini doldurun:

```
Bu depo BSM 461 Büyük Veriye Giriş dönem projesidir (grup B231210372, şube 1-A, şablon 1: web sunucu log analizi).
Önce DEVAM.md'yi baştan sona, sonra AGENTS.md'yi (CLAUDE.md ile aynı) ve rapor-parcalari/ altındaki adim-01.md,
adim-02.md, adim-03.md ve mimari.md dosyalarını oku. AGENTS.md'deki kalıcı kurallara her adımda uy: ölçülmeyen
hiçbir sayıyı yazma; her ölçümü kanit/olcumler.csv'ye makine sütunu "<MAKINE-ADI>" ile ekle (docker compose exec
-e MAKINE=<MAKINE-ADI> ...); farklı makinelerin sürelerini karşılaştırma; veri desenlerini üretici kodundan değil
veriye sorgu atarak bul; önemli kararlarda seçenekleri ölçümleriyle göster ve kararı o bileşenin sorumlusuna sor;
down -v, veri ya da konu silme ve GitHub'a göndermeden önce sor; üye adı ya da numarası yazma (Üye A/B/C);
IP_MASKE_ANAHTARI'nın değerini asla yazdırma. Ortamı README.md §4'teki adımlarla kur ve doğrula (.env'yi README §3
ile oluştur), sonra DEVAM.md §e'deki sırayla yönerge Adım 11'den (akış hattı, Z8) başla. Yalnızca istenen adımı yap;
her adımın sonunda rapor-parcalari/adim-NN.md yaz (sıradaki adim-04.md; başlıklar AGENTS.md kural 10'da), yerel
commit at, terminale en fazla 8 satır özet ver ve dur. Ben "<makine adı>" bilgisayarındayım ve <Üye A|B|C>'yim.
```
