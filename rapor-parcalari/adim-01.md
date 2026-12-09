# Adım 01 — Kurulum, senaryo kartı, veriyi tanıma, ölçek, KVKK taslağı (yönerge Adım 1–4)

Grup kodu: B231210372 · Şablon 1 (log) · Tarih: 2026-12-09

## Yapılanlar

1. **Ortam denetimi.** Docker Desktop 29.10.1 çalışıyor (Compose v5.8.1). Docker'a ayrılan bellek 8.319.705.088 bayt, yani 7,75 GiB; yönergenin Elasticsearch ile istediği 7 GB'ın üstünde. 8 CPU var. Ana makinede boş disk imajlar inmeden önce 49 GiB, indikten sonra 46.887.004 KiB (yaklaşık 44,7 GiB). Durduracak bir sorun yok.
2. **Yönerge.** `yonerge/` klasörü boştu. `~/Downloads/Proje-Odevi.pdf` dosyası yönergenin kendisi çıktı: başlığı "BSM 461 Büyük Veriye Giriş — Dönem Projesi · Ödev Yönergesi", yazarı Dr. Öğr. Üyesi Sümeyye Kaynak, 27 sayfa. Dosya `yonerge/Proje-Odevi.pdf` olarak kopyalandı ve 27 sayfanın tamamı okundu.
3. **Depo.** `git init` yapıldı. `.gitignore` dosyasının ilk satırı `yonerge/`. Kit geçici klasöre klonlandı (`main`, `bf6b716`) ve `.git` hariç içeriği köke kopyalandı. Kitin `.gitignore` satırları birleştirildi; büyük veri kalıpları (`veri/`, `*.jsonl`, `*.parquet`, `_delta_log/`, `checkpoint/` …) ve gizli anahtar kalıpları (`.env`, `*.key`, `gizli/`) eklendi. `kanit/**` açıkça depoya dahil edildi. Bölüm 7 düzeni kuruldu: `is/` (kitten), `analiz/`, `kanit/`, ayrıca `rapor-parcalari/`. Üreticiyi değiştirmediğimiz için `uretici/` açılmadı.
4. **Kurulum.** `docker compose up -d` ile çekirdek, ardından `docker compose --profile arama up -d` ile Elasticsearch başlatıldı. Önce S3'ün sağlık denetimi sorunu çözüldü (bkz. Sorunlar 4; `docker-compose.yml` değişikliği onay alınarak yapıldı). `./dogrula.sh --tam` hatasız geçti: hiç ❌ yok.
5. **Senaryo kartı** alındı ve `kanit/senaryo.txt` olarak kaydedildi.
6. **Veriyi tanıma.** Üretici `--hiz 50 --sure 60` ile çalıştırıldı. `web-loglari` konusunun tamamı baştan okundu (`analiz/adim01_veri_tanima.py`) ve veri sözlüğü, olay boyutu, dört kusur ve mesaj anahtarı veriden çıkarıldı.
7. **Ölçek hesabı (Z1)** `analiz/adim01_olcek.py` ile yapıldı. Betik sayıları `kanit/senaryo.txt` ve `kanit/adim01-veri-tanima.txt` dosyalarından okur.
8. **KVKK notu taslağı** yazıldı (aşağıda).
9. `CLAUDE.md` dosyası (kararlar, iş bölümü, kalıcı kurallar) ve `kanit/olcumler.csv` oluşturuldu. README'nin başına compose değişikliği notu eklendi.

### Senaryo kartı (`kanit/senaryo.txt`, aynen)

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

### `./dogrula.sh --tam` çıktısı (`kanit/dogrula-tam.txt`, aynen)

```
── Kapsayıcılar ─────────────────────────────────────────────
NAME             IMAGE                                                  COMMAND                  SERVICE         CREATED              STATUS                        PORTS
bsm461-araclar   bsm461-araclar:2                                       "sleep infinity"         araclar         5 minutes ago        Up About a minute             
bsm461-es        docker.elastic.co/elasticsearch/elasticsearch:8.15.3   "/bin/tini -- /usr/l…"   elasticsearch   15 seconds ago       Up 14 seconds (healthy)       0.0.0.0:9200->9200/tcp, [::]:9200->9200/tcp
bsm461-kafka     apache/kafka:4.0.0                                     "/__cacert_entrypoin…"   kafka           5 minutes ago        Up 5 minutes (healthy)        0.0.0.0:9092->9092/tcp, [::]:9092->9092/tcp
bsm461-s3        chrislusf/seaweedfs:4.48                               "/entrypoint.sh serv…"   s3              About a minute ago   Up About a minute (healthy)   0.0.0.0:8333->8333/tcp, [::]:8333->8333/tcp
bsm461-spark     apache/spark:3.5.3-scala2.12-java17-python3-ubuntu     "/opt/entrypoint.sh …"   spark           5 minutes ago        Up About a minute             0.0.0.0:4040->4040/tcp, [::]:4040->4040/tcp

── Servis denemeleri ────────────────────────────────────────

  ✅  Kafka  · yaz → oku                             yazılan mesaj geri okundu
  ✅  S3     · kovalar ve yaz → oku                  kovalar: ham, islenmis, tablolar · yaz/oku çalışıyor
  ✅  DuckDB · s3:// üzerinden Parquet               DuckDB s3:// üzerinden Parquet yazdı ve okudu (1 satır)
  ✅  Elasticsearch (yalnızca --profile arama ile)   küme durumu: green
  ➖  MongoDB (yalnızca --profile servis ile)        kapalı — açmak için: docker compose --profile servis up -d

  🎉 Çekirdek kit çalışıyor.

── Spark denemesi (ilk seferde kütüphaneler indirilir) ──────
✅ Spark → S3 Parquet yazdı ve okudu (1000 satır)
✅ Delta Lake: 2 sürüm · zaman yolculuğu (sürüm 0) 1000 satır
✅ Spark → Kafka okudu ('kit-dogrulama' konusunda 1 mesaj)
🎉 Spark tarafı çalışıyor.
```

Çıkış kodu 0. MongoDB'nin "➖" görünmesi beklenen bir durum (kararımız gereği kullanılmıyor). `kanit/dogrula-tam.txt` dosyasının son satırı dogrula.sh'ye değil, kabuğun `time` komutuna ait: 4 dk 47,88 sn. Bu ilk çalıştırmaydı ve Spark kütüphaneleri o sırada indirildi.

### Üretici çıktısı (`kanit/uretici-akis-hiz50-sure60.txt`)

```
%4|1796816483.044|GETPID|rdkafka#producer-1| [thrd:main]: Failed to acquire idempotence PID from broker kafka:29092/1: Broker: Coordinator load in progress: retrying
→ Kafka 'web-loglari' · acks=all · idempotent=açık
→ Kafka 'web-loglari' konusuna saniyede ~50 olay · geç oranı 0.05 (en fazla 10 dk) · Ctrl+C ile dur
  …
✓ toplam 3.000 olay
```

Konu: `web-loglari`, 3 bölüm, ReplicationFactor 1 (üretici konuyu kendisi açtı). İlk 20 mesaj anahtar, bölüm, ofset ve CreateTime ile birlikte `kanit/kafka-ilk20.txt` dosyasında.

### Veri sözlüğü (3.008 Kafka mesajından; "Anlamı" sütunu alan adından ve değerlerden çıkarımdır)

| Alan | Anlamı | JSON tipi | Örnek (veriden) | Gözlenen (n = 3.008) |
|---|---|---|---|---|
| `olay_zamani` | İsteğin olduğu an (olay zamanı), UTC, ISO-8601, milisaniyeli | string | `"2026-12-09T11:41:23.039Z"` | eksik 0, boş 0; 398 farklı değer (aynı milisaniyede birden çok istek var) |
| `ip` | İstemci IP adresi. Kafka mesaj anahtarı; `ip_bilgisi.csv` ile join anahtarı | string | `"10.101.135.139"` | eksik 2, `null` 1; 401 farklı geçerli IP; 3.005/3.005'i 10.0.0.0/8 özel aralığında |
| `yontem` | HTTP yöntemi | string | `"GET"` | GET 2.713, POST 294; eksik 1 |
| `yol` | İstenen URL yolu; ürün ve stok yolları kimlik içeriyor | string | `"/urun/12"`, `"/api/stok/32"` | 613 farklı; en sık `/api/arama` 172, `/hesabim` 165, `/giris` 164 |
| `durum` | HTTP durum kodu | integer | `200` | 200: 2.473 · 304: 190 · 404: 184 · 500: 88 · 301: 54 · 503: 19; eksik 0 |
| `bayt` | Yanıt boyutu (bayt) | integer | `6026` | en küçük 35, medyan 3.001, ortalama 6.135,95, en büyük 223.671; eksik 1 |
| `sure_ms` | İsteğin yanıt süresi (ms) | number (ondalık) | `31.0` | en küçük 1,5, medyan 37,5, ortalama 59,28, en büyük 837,6; eksik 0 |
| `ajan` | İstemcinin User-Agent bilgisi | string | `"curl/8.4"` | 6 farklı: Android 14 (557), iPhone (526), Macintosh (508), curl/8.4 (496), Googlebot/2.1 (472), Windows NT 10.0 (448); eksik 1 |

Kafka düzeyinde: **anahtar** `ip` (string), **zaman damgası** CreateTime (3.008/3.008), değer UTF-8 JSON. Örnekte JSON olarak çözülemeyen mesaj, fazladan alan, tip hatası ya da aralık dışı değer yok.

**Olay başına JSON boyutu.** Ortalama **179,04 bayt** (medyan 180, en küçük 146, en büyük 199; n = 3.008 Kafka mesaj değeri). Anahtar ortalaması 12,68 bayt.

### Dört kusur — veriden gerçek örnekler

**1. Çarpık anahtar (IP).** 3.008 mesajda 401 farklı geçerli IP var. Yine de:

| IP | Mesaj | Pay |
|---|---|---|
| 10.100.56.112 | 850 | %28,26 |
| 10.155.203.14 | 344 | %11,44 |
| 10.59.12.90 | 192 | %6,38 |
| 10.151.253.54 | 148 | %4,92 |
| 10.68.83.247 | 125 | %4,16 |

En sık 5 IP toplamın %55,15'ini üretiyor. Anahtar `ip` olduğu için bu çarpıklık Kafka bölümlerine de yansıyor: bölüm 0'da 967, bölüm 1'de 1.318, bölüm 2'de 723 mesaj var; **en dolu / ortalama = 1,314**. En sık IP'nin bütün mesajları bölüm 1'de. Karşılaştırma için `yol` alanı daha dengeli: en sık yol %5,72. Toplu veride 8 bölümle ölçüm Adım 7'de yapılacak.

**2. Geç olay.** Gecikmeyi Kafka CreateTime − `olay_zamani` olarak tanımladık. 135 mesajın (%4,49) gecikmesi 1 sn'den büyük ve hepsi 0,54–9,99 dk aralığında; 600 sn'yi geçen yok. Kart "%5'i en fazla 10 dakika" diyor. Bölüm içinde `olay_zamani` sırası bozulan mesaj sayısı da 135. En geç örnek:

```
gecikme=599.4s (9.99 dk) bolum=1 ofset=35 CreateTime=2026-12-09T11:41:24.043+00:00
{"olay_zamani": "2026-12-09T11:31:24.679Z", "ip": "10.172.183.83", "yontem": "GET", "yol": "/sepet", "durum": 304, "bayt": 1320, "sure_ms": 17.1, "ajan": "Mozilla/5.0 (Android 14)"}
```

**3. Tekrar eden olay.** Kafka'da 3.008 mesaj var, üretici ise "3.000 olay" yazdı; aradaki fark tam olarak 8 tekrar. Değer baytları birebir aynı olan 8 çift bulundu ve benzersiz değer sayısı 3.000. **Tekrarların bütün alanları birebir aynı mı? Evet:** 8 çiftin hepsinde JSON değeri bayt bayt aynı. Kafka meta verisi de aynı: anahtar aynı, bölüm aynı (8/8), ofsetler ardışık (fark 1), CreateTime farkı 0 ms. Örnek:

```
{"olay_zamani": "2026-12-09T11:42:03.231Z", "ip": "10.32.102.90", "yontem": "GET", "yol": "/urun/267", "durum": 200, "bayt": 3921, "sure_ms": 40.2, "ajan": "curl/8.4"}
  bolum=2 ofset=484 CreateTime=1796816523231 anahtar=10.32.102.90
  bolum=2 ofset=485 CreateTime=1796816523231 anahtar=10.32.102.90
```

Önemli bir yan bulgu: veride olay kimliği alanı yok. `(olay_zamani, ip, yol, yontem)` dörtlüsü de tekil değil. Bu dörtlüsü aynı olup başka alanları (`bayt`, `sure_ms`, kimi zaman `ajan` ya da `durum`) farklı olan 64 çift var; bunlar gerçekten ayrı olaylar. Tekrar ayıklama bu dört alana göre yapılırsa gerçek olaylar da silinir.

**4. Kirli kayıt.** 6 mesaj (%0,199):

| Bölüm/ofset | Kafka anahtarı | Kusur | Değer |
|---|---|---|---|
| 1/402 | `10.100.56.112` | `bayt` eksik | `{"olay_zamani": "2026-12-09T11:41:40.125Z", "ip": "10.100.56.112", "yontem": "GET", "yol": "/urun/295", "durum": 304, "sure_ms": 36.8, "ajan": "Googlebot/2.1"}` |
| 1/716 | `10.100.56.112` | `ajan` eksik | `{"olay_zamani": "2026-12-09T11:41:55.199Z", "ip": "10.100.56.112", "yontem": "GET", "yol": "/yardim", "durum": 200, "bayt": 7174, "sure_ms": 77.5}` |
| 1/1097 | `''` (boş) | `ip` eksik | `{"olay_zamani": "2026-12-09T11:42:12.293Z", "yontem": "POST", "yol": "/static/app.js", "durum": 200, "bayt": 223671, "sure_ms": 36.7, "ajan": "Mozilla/5.0 (Android 14)"}` |
| 0/289 | `10.155.203.14` | `yontem` eksik | `{"olay_zamani": "2026-12-09T11:41:41.131Z", "ip": "10.155.203.14", "yol": "/sepet", "durum": 200, "bayt": 6110, "sure_ms": 17.7, "ajan": "Mozilla/5.0 (Android 14)"}` |
| 0/371 | `'None'` (metin) | `ip` = `null` | `{"olay_zamani": "2026-12-09T11:41:46.153Z", "ip": null, "yontem": "GET", "yol": "/urun/76", "durum": 200, "bayt": 2782, "sure_ms": 106.2, "ajan": "Googlebot/2.1"}` |
| 0/839 | `''` (boş) | `ip` eksik | `{"olay_zamani": "2026-12-09T11:42:14.306Z", "yontem": "GET", "yol": "/static/logo.png", "durum": 200, "bayt": 15274, "sure_ms": 32.5, "ajan": "Mozilla/5.0 (Android 14)"}` |

Dört kusurun dördü de bu 60 sn'lik örnekte görüldü; "toplu veride bakılacak" diye bırakılan kusur yok. Toplu verideki sayımlar yine de Adım 6'da yapılacak.

### Üreticinin Kafka mesaj anahtarı

Anahtar **`ip`**. 3.008 mesajın 3.005'inde anahtar `olay.ip` ile aynı. Kalan 3 mesajın hepsi kirli kayıt: `ip` alanı eksik olan 2 mesajda anahtar boş metin (`''`), `ip: null` olan 1 mesajda anahtar `'None'` metni. Boş anahtarlı 2 mesaj farklı bölümlere (0 ve 1) düştü; öteki bütün anahtarlar tek bir bölümde kaldı. Yani aynı IP'nin olayları kendi içinde sıralı. Ancak boş anahtarlı ve `'None'` anahtarlı mesajlar bu sıranın dışında kalıyor; `'None'` anahtarı ayrıca bütün `null` IP'leri tek bir sahte anahtarda topluyor.

### Ölçek hesabı — Z1 (`kanit/olcek-hesabi.txt`)

Girdiler: ortalama 25.000 olay/s, tepe ×4, saklama 365 gün (senaryo kartı) ve 179,04 bayt/olay (ölçüm). Formül: olay/s × bayt × 86.400 × saklama günü. Birimler ondalık (1 GB = 10⁹ B, 1 TB = 10¹² B); son sütun TiB (2⁴⁰ B). Tepe yük yalnızca "en yoğun saat" için geçerli olduğundan günlük ve yıllık hacim ortalama hızla hesaplandı. Sıkıştırma yok; Parquet oranı Adım 6'da ölçülecek.

| Ölçek | Ort. olay/s | Tepe olay/s | Ort. MB/s | Tepe MB/s | Tepe Mbit/s | Günlük olay | Günlük ham GB | 365 gün ham TB | 365 gün ham TiB |
|---|---|---|---|---|---|---|---|---|---|
| 1× (kart) | 25.000 | 100.000 | 4,48 | 17,90 | 143,2 | 2.160.000.000 | 386,73 | 141,16 | 128,38 |
| 10× | 250.000 | 1.000.000 | 44,76 | 179,04 | 1.432,3 | 21.600.000.000 | 3.867,26 | 1.411,55 | 1.283,80 |
| 100× | 2.500.000 | 10.000.000 | 447,60 | 1.790,40 | 14.323,2 | 216.000.000.000 | 38.672,64 | 14.115,51 | 12.837,98 |

### KVKK notu — taslak (Z10, Adım 13'te gerçekten yapılanlarla tamamlanacak)

- **Kişiyi tanımlayabilecek alan:** `ip`. IP adresi, başka bilgilerle (zaman, ziyaret edilen yollar, ISS kayıtları) birleştirildiğinde kişiyi belirlenebilir kılabilen bir çevrimiçi tanımlayıcı olduğu için 6698 sayılı KVKK kapsamında kişisel veri gibi ele alınır. Kitin ürettiği IP'lerin hepsi 10.0.0.0/8 özel aralığında (ölçüm: 3.005/3.005), yani sentetik. Gerçek sistemde genel IP olacağı için yine de kişisel veri gibi işlenir. `ajan` örnekte yalnızca 6 farklı değer aldığı için tek başına tanımlayıcı değil, ama IP ile birlikte profillemeye katkı verir.
- **Ne yapacağız:** IP, `ip_bilgisi.csv` boyut tablosuyla `ip` üzerinden join yapılıp `ulke` ve `kurum_turu` eklendikten **sonra** anahtarlı hash ile maskelenecek: `ip_maskeli = HMAC-SHA256(gizli_anahtar, ip)`. Ham `ip` sütunu sonraki katmanlara taşınmayacak. `islenmis` ve `tablolar` kovalarına ve Elasticsearch indeksine yalnızca maskeli IP yazılacak. Akış işi de Elasticsearch'e yazmadan önce aynı fonksiyonu uygulayacak.
- **Neden anahtarlı hash:** IPv4 uzayı yalnızca 2³² ≈ 4,3 milyar değer içeriyor. Anahtarsız bir hash (düz SHA-256), bütün uzay denenerek geri çevrilebilir. Anahtar bilinmeden bu yapılamaz. Hash deterministik olduğu için aynı IP hep aynı maskeye gider; böylece "IP başına istek", bot tespiti ve çarpıklık ölçümleri bozulmaz.
- **Gizli anahtar:** depoya konmaz. Ortam değişkeninden (ör. `IP_MASKE_ANAHTARI`) ya da `.gitignore`'daki `.env` dosyasından okunur. README'de yalnızca anahtarın nasıl oluşturulacağı yazılır (ör. `openssl rand -hex 32`), değeri yazılmaz.
- **Sınırlar ve açık noktalar:**
  - Bu bir takma adlandırmadır, anonimleştirme değildir. Anahtarı bilen kişi IP'leri yeniden bağlayabilir, bu yüzden veri kişisel veri sayılmaya devam eder.
  - Ham katmanda (Kafka `web-loglari`, `s3://ham/log/`) IP açık hâliyle duruyor. Kart "ham veri 365 gün saklanır" dediği için ham IP de 365 gün durmuş olur. Ham katmana erişim kısıtı, kısaltma ya da ham katmanda da maskeleme Adım 13'te kararlaştırılacak.
  - Anahtar değişirse eski ve yeni maskeler eşleşmez; anahtar döndürme politikası da yazılacak.

## Sorumlu üye

- **Ortak:** kurulum ve `dogrula.sh`, senaryo kartı, depo düzeni, `CLAUDE.md`.
- **Üye C:** Z1 ölçek hesabı; Kafka mesaj anahtarı ve bölüm dağılımı bulgusu (Z8'e girdi).
- **Üye A:** veri sözlüğü ve dört kusur (Z10 kirli veri; Z3 çarpıklık ve tekrar), KVKK notu taslağı (Z10).

## Çalıştırılan komutlar

```bash
docker version; docker info; docker compose version; df -h ~; docker system df; sysctl -n hw.memsize hw.ncpu
cp ~/Downloads/Proje-Odevi.pdf yonerge/Proje-Odevi.pdf          # yönerge metni pypdf ile geçici klasörde çıkarıldı
git init; printf 'yonerge/\n' > .gitignore
git clone https://github.com/sumeyyekaynak/bsm461-proje-kit.git <geçici>/kit
rsync -a --exclude '.git/' --exclude '.gitignore' <geçici>/kit/ ./
docker compose up -d                       # 1. deneme: Docker Hub zaman aşımı; 2. deneme: DuckDB httpfs indirme hatası; 3. deneme: s3 unhealthy
docker inspect bsm461-s3; docker logs bsm461-s3; docker exec bsm461-s3 netstat -tln / wget …   # teşhis
# docker-compose.yml: s3 healthcheck localhost → 127.0.0.1 (onaylı)
docker compose up -d
docker compose --profile arama up -d
./dogrula.sh --tam > kanit/dogrula-tam.txt
docker compose exec -T araclar python araclar/senaryo.py --grup B231210372 --sablon log > kanit/senaryo.txt
docker compose exec -T araclar python araclar/uretici.py --help
docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --hiz 50 --sure 60
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic web-loglari
docker compose exec -T kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 \
    --topic web-loglari --from-beginning --max-messages 20 --property print.key=true --property print.partition=true \
    --property print.offset=true --property print.timestamp=true
docker compose exec -T araclar python analiz/adim01_veri_tanima.py > kanit/adim01-veri-tanima.txt
python3 analiz/adim01_olcek.py > kanit/olcek-hesabi.txt
```

## Ölçümler

Hepsi `kanit/olcumler.csv` dosyasında; her biri tek tekrar.

| Ne | Koşul | Değer |
|---|---|---|
| Docker'a ayrılan bellek | Docker Desktop 29.10.1, macOS, 8 CPU, ana makine 16 GiB | 8.319.705.088 bayt (7,75 GiB) |
| Boş disk (ana makine) | imajlardan önce / sonra | 49 GiB / 46.887.004 KiB |
| `dogrula.sh --tam` süresi | ilk çalıştırma, kütüphaneler indirildi | 287,88 s |
| Üretici "gönderilen" | `--hiz 50 --sure 60` | 3.000 olay |
| Kafka'daki mesaj | aynı çalıştırma | 3.008 |
| Bölüm 0 / 1 / 2 | anahtar = ip, 3 bölüm | 967 / 1.318 / 723 (en dolu/ort. 1,314) |
| Olay başına JSON | n = 3.008 | ort. 179,04 B; medyan 180; min 146; max 199 |
| En sık IP payı / ilk 5 IP payı | 401 farklı IP | %28,26 / %55,15 |
| Geç olay (> 1 s) | CreateTime − olay_zamani | 135 (%4,49); 0,54–9,99 dk; > 600 s: 0 |
| Birebir aynı tekrar | bayt bayt | 8 çift (8 fazla mesaj) |
| Dörtlüsü aynı, başka alanı farklı | (olay_zamani, ip, yol, yontem) | 64 çift |
| Kirli kayıt | eksik ya da null alan | 6 (%0,199): ip eksik 2, ip null 1, bayt eksik 1, ajan eksik 1, yontem eksik 1 |
| 5xx mesaj (yalnızca bilgi) | 60 sn örnek | 107 |
| Özel aralıktaki IP | 10.0.0.0/8 | 3.005/3.005 |

## Kararlar, gerekçeleri ve alternatifleri

1. **`docker-compose.yml`: S3 sağlık denetimi `localhost` → `127.0.0.1`** (kural 4 gereği soruldu ve onaylandı). Gerekçe: denetim IPv6 `::1`'e gidiyor, SeaweedFS ise orada dinlemiyor; README ve kit deposunda bir çözüm yok. Alternatifler: (a) `docker-compose.override.yml` — kit dosyası kitteki hâliyle kalır ama değişiklik daha az görünür; (b) `up -d --no-deps` — dosya değişmez ama README'yi izleyen kişi sistemi açamaz (Adım 17 sıfırdan kurulum testi başarısız olur). JVM ayarları değişmedi (diff ile denetlendi). Değişiklik README'de yazılı.
2. **Yönerge PDF'i Downloads'tan kopyalandı.** Gerekçe: yönerge klasörü boştu ve PDF'in meta verisi (başlık, yazar, 27 sayfa) yönergeyle birebir tutuyor. Aynı klasördeki `BSM461_Log_Analizi_Proje_Plani (1).pdf` yönerge değil; iki kişilik bir ekip planı (8 sayfa). Kaynak olarak yalnızca yönerge kullanıldı.
3. **Olay boyutu, Kafka mesaj değerinin UTF-8 bayt sayısı olarak tanımlandı** (anahtar ve Kafka kayıt başlığı hariç). Yönerge "üreticinin bir olayının JSON boyutu" diyor. Alternatifler: JSONL satırı (+1 bayt satır sonu) ya da Kafka kayıt boyutu (anahtar + başlık). Toplu verideki S3 boyutu ÷ olay sayısı ile Adım 6'da karşılaştırılacak.
4. **Ölçek tablosunda günlük ve yıllık hacim ortalama hızla hesaplandı; tepe yalnızca anlık bant genişliği olarak gösterildi.** Kapasitenin ortalamaya mı tepeye mi göre planlanacağı kararı **Üye C'ye** (Z1) bırakıldı. Seçenekler: tepeye göre planlamak (100.000 olay/s, 17,90 MB/s; uyarı süresi tutulur, kaynaklar çoğu saat boşta kalır) ya da ortalamaya göre planlayıp Kafka'yı tampon olarak kullanmak (en yoğun saatte gecikme birikir; 600 sn uyarı sınırıyla çatışabilir).
5. **Ham döküm `veri/` altında, depo dışında tutuldu** (`veri/adim01_web-loglari.jsonl`, 1.015.812 bayt). Depoya yalnızca özet çıktılar (`kanit/*.txt`) ve onları üreten betikler girdi.
6. **KVKK:** join sonrasında HMAC-SHA256 (kararlarınız). Değerlendirilen alternatifler: (a) kısaltma (ör. son okteti sıfırlamak) — IP başına analiz ve join bozulur; (b) hiç saklamamak — bot ve çarpıklık analizi kaybolur; (c) ham katmanda maskelemek ve `ip_bilgisi.csv`'yi de aynı anahtarla maskelemek — ham IP hiç saklanmaz, ama üreticiye ya da ilk alım aşamasına müdahale gerekir. (c), 365 günlük ham saklama sorunu için Adım 13'te yeniden değerlendirilecek.
7. **Bu adımda karar verilmeyip ilgili sorumluya sorulacaklar** (kural 7):
   - Tekrar ayıklama anahtarı — Üye A (Z3) ve Üye B (Z5). Bulgu: olay kimliği yok ve 4 alanlı doğal anahtar tekil değil (64 çift); tam kayıt üzerinden ayıklama gerekiyor.
   - "Hangi yol en yavaş?" için yol normalleştirme (`/urun/12` → `/urun/{id}`) — Üye C (Z8). Bulgu: 60 sn'de 613 farklı yol.

## Sorunlar

1. `yonerge/` boştu → Downloads'taki yönerge kopyalandı (Karar 2). Makinede `pdftotext`/`pdftoppm` olmadığı için metin, geçici klasörde kurulan `pypdf` ile çıkarıldı.
2. İlk `docker compose up -d`: Docker Hub'dan Kafka imajı inerken `context deadline exceeded` (ağ zaman aşımı). Yeniden denenince indi.
3. İkinci deneme: `bsm461-araclar` imajı derlenirken DuckDB `httpfs` eklentisi indirilemedi (`Failed to read connection`). `curl` ile adres denendi (HTTP 200, 0,81 sn); yeniden derlenince geçti. Kitin Dockerfile yorumu bu hatanın ara sıra olduğunu söylüyor.
4. **S3 "unhealthy"**. Sağlık denetimi `wget http://localhost:9333` kullanıyordu. Kapsayıcıda `localhost` → `::1` çözülüyor ve SeaweedFS 4.48 `::1`'de dinlemiyor (`netstat`: yalnızca `127.0.0.1` ve `172.18.0.3`). `127.0.0.1` ile istek başarılı, `[::1]` ile `Connection refused`. Bu yüzden `spark`, `araclar` ve `s3-kur` başlamadı → Karar 1 ile çözüldü.
5. Üretici başlarken bir kez `Failed to acquire idempotence PID from broker … Coordinator load in progress: retrying` uyarısı verdi; ardından sorunsuz sürdü ve 3.000 olay gönderdi. Konu o anda ilk kez açılıyordu. Z8/Z11 için not edildi.
6. Makinede önceden kalan, bu projeye ait olmayan `romantic_moore` (hello-world) kapsayıcısına dokunulmadı.

## Eksik kalanlar

- **`kanit/ortam.png`**: `dogrula.sh --tam` çıktısının ekran görüntüsü. Metin hâli `kanit/dogrula-tam.txt` dosyasında; ekran görüntüsünü bir üyenin alması gerekiyor.
- **Üç üyenin bilgisayarında ayrı ayrı deneme** (yönerge Adım 2.4): yalnızca bu makinede denendi. Öteki makinelerde de `docker-compose.yml` değişikliği gerekli mi, gözlenmeli.
- **Açık (public) GitHub deposu** (Adım 1.3): açılmadı. Ad şubeye bağlı (`BSM461_Proje_<şube>_B231210372`) ve şubenin yazımı henüz kesin değil; gönderme ayrıca onay gerektiriyor.
- **Z1'in kalanı:** Parquet oranı (Adım 6); H1 eşik tablosuyla tek makine kararı; ilk tıkanan bileşen; 10× ve 100× için mimari değişiklik yorumu; ortalama mı tepe mi kararı (Üye C).
- Olay boyutu tek bir 60 sn örneğinden ölçüldü. Toplu veride (`--toplu 3000000 --gun 14`) S3 boyutu ÷ olay sayısı ile doğrulanacak.
- Kusur oranlarının toplu veride sayılması (Adım 6) ve çarpıklığın 8 bölümle ölçülmesi (Adım 7).
- KVKK notunun gerçekten uygulanan işlemlerle tamamlanması ve ham katmanda 365 gün duran IP sorunu (Adım 13, Üye A).
- Projeye özgü README (şimdilik kitin README'si ve başında proje notu var).
- Z0 mimari taslağı (yönerge Adım 5) bu adımın kapsamında değildi.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **"Üretici 3.000 olay gönderdi diyor, siz Kafka'da 3.008 mesaj saydınız. Fark nereden geliyor?"**
   8 olay iki kez gönderilmiş. Bu 8 çiftin JSON değerleri bayt bayt aynı; anahtarları ve bölümleri aynı, ofsetleri ardışık, CreateTime farkı 0 ms. Üretici tekrarları "gönderilen" sayısına katmıyor. Olay kimliği olmadığı için tekrar ancak tam kayıt karşılaştırmasıyla ayıklanabilir; `(olay_zamani, ip, yol, yontem)` dörtlüsü tekil değil (aynı dörtlüye sahip 64 farklı olay çifti var).
2. **"Mesaj anahtarı `ip`. Bunun sıralamaya ve bölüm dengesine etkisi ne?"**
   Aynı IP hep aynı bölüme gidiyor; bu yüzden IP başına sıra korunuyor (boş anahtarlı 2 kirli mesaj hariç, onlar iki ayrı bölüme düştü). Ama en sık IP mesajların %28,26'sını üretiyor ve bütünü bölüm 1'de: bölümler 967 / 1.318 / 723, en dolu/ortalama 1,314. Bölüm sayısı arttıkça bu tek IP'nin bölümü daha da baskın olur. Çözüm adayları (tuzlama, bileşik anahtar ya da anahtarsız gönderim) Adım 7'de ölçülerek seçilecek.
3. **"IP'yi neden düz SHA-256 ile değil de anahtarlı hash ile maskeliyorsunuz?"**
   IPv4'te yalnızca 2³² ≈ 4,3 milyar olası değer var; düz hash bütün uzay denenerek geri çevrilebilir. HMAC'te gizli anahtar olmadan bu yapılamaz. Deterministik olduğu için IP başına sayımlar bozulmaz. Join'i maskelemeden önce yapıyoruz çünkü `ip_bilgisi.csv` açık IP ile anahtarlı. Bu bir takma adlandırma, anonimleştirme değil; anahtar depoya konmuyor.
