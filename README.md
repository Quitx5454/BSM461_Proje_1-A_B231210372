# BSM461_Proje_1-A_B231210372 — Web sunucu log analizi (Şablon 1)

**Rapor ve sunum:** `rapor-taslak.md` düzenlenebilir kaynaktır. Kullanıcı üç üyenin mimariyi, raporu, katkı ve YZ kullanım beyanlarını onayladığını bildirdi; teslim commit kimliği ve etiketi bekliyor. `pip install -r rapor-gereksinimler.txt` sonrası `python analiz/rapor_pdf_olustur.py <yeni-dosya.pdf>` kullanılabilir; bu eski üretici kullanıcı kapağını eklemez ve son tasarım/sayfa numaraları ayrıca doğrulanmalıdır. Sunum notları, demo ve soru-cevap dosyaları depo kökündedir. Bağımsız küçük veri testi `kanit/bagimsiz-test/bagimsiz-test-sonucu.md` içindedir; ilk batch hatası düzeltildi, düzeltmeden sonra yalnız batch tekrarlandı.

BSM 461 Büyük Veriye Giriş dönem projesi · grup kodu **B231210372** · şube 1-A · şablon 1 (web sunucu logu).
Sistem: bir e-ticaret sitesinin istek logları → Kafka → Spark (toplu ve akış) → S3 + Delta Lake → Elasticsearch.

Güncel mimari ve gerçekleşen garanti sınırları [mimari.md](rapor-parcalari/mimari.md), KVKK değerlendirmesi ve Delta v2 grafikleri [adim-07.md](rapor-parcalari/adim-07.md) içindedir. Üç üyenin mimari onayı kullanıcı tarafından doğrulandı. Z10 grafikleri mevcut Windows Python ortamında üretildi; Spark veri özetini Docker içinde hesapladı. 365 gün saklama ve ham verinin şifrelenmesi/erişim kısıtı üretim hedefidir, yerel uygulama değildir.

Z10 özeti yeni ve kullanılmamış bir önekle `docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/adim07_guncel_ozet.py --onek <yeni-onek>` komutuyla tekrar üretilebilir; betik mevcut kanıtların üzerine yazmaz. Son 5xx tanımı 500–599'dur; önceki 600+ sayımı ve karşılaştırma `kanit/adim07-durum-kontrol.json` ve `kanit/adim07-dogrulama-karsilastirma.json` içindedir.

| Dosya | Ne |
|---|---|
| **README.md** (bu dosya) | Sıfırdan kurulum ve çalıştırma, kitten farklar |
| [DEVAM.md](DEVAM.md) | Projenin durumu, kararlar, kalan işler (devralan üye için) |
| [CLAUDE.md](CLAUDE.md) · [AGENTS.md](AGENTS.md) | Kalıcı kurallar ve onaylı kararlar (iki dosya aynıdır) |
| [rapor-parcalari/](rapor-parcalari/) | Adım adım rapor parçaları (`adim-01.md` …) ve mimari taslağı |
| [kit-README.md](kit-README.md) | Başlangıç kitinin kendi README'si (servisler, sık karşılaşılan sorunlar) |

Ölçülen her sayı `kanit/olcumler.csv` dosyasındadır. Bu README'deki süreler o dosyadan ve `kanit/` günlüklerinden alındı;
hepsi **Mac-M2-16GB** (Apple M2, 16 GiB, Docker'a 7,75 GiB) üzerinde ölçüldü. Başka makinede farklı çıkar.

---

## 1. Gereksinimler

- **Docker Desktop** (macOS / Windows) ya da Docker Engine + Compose (Linux).
- **Docker'a en az 7 GB bellek** (Elasticsearch açık olduğu için; çekirdek kit tek başına 5 GB ister).
  - **macOS:** Docker Desktop → *Settings* → *Resources* → *Memory*.
  - **Windows:** Docker Desktop **WSL 2** arka ucuyla. WSL'de bu ayar yok; `%UserProfile%\.wslconfig` dosyasına aşağıdakini yazıp PowerShell'de `wsl --shutdown` çalıştırın, sonra Docker Desktop'ı yeniden açın:
    ```ini
    [wsl2]
    memory=7GB
    ```
- **Boş disk:** 10–20 GB (kit README'si). İlk kurulumda imajlar (~3 GB) ve Spark kütüphaneleri (~300 MB) indirilir.
- **Windows'ta komutlar:** PowerShell ya da WSL terminali. Bu README'deki komutların hepsi tek satırdır, iki kabukta da aynı çalışır. İstisnalar:
  - `./dogrula.sh` yalnızca WSL ya da Git Bash'te çalışır; PowerShell karşılığı aşağıda (§4, adım 3).
  - Ana makinede çalışan tek betik `analiz/adim03_atomik_kes.py`; Windows'ta `python3` yerine `python` yazın.
- Satır sonları `.gitattributes` ile LF'ye sabitlendi. Böylece Windows'ta `bad interpreter: /bin/bash^M` hatası oluşmaz (kit-README §7).

## 2. Kitten farklar

1. **`docker-compose.yml`: tek bir değişiklik vardır.** `s3` servisinin sağlık denetiminde `http://localhost:9333` yerine `http://127.0.0.1:9333` yazıldı.
   - Neden: kapsayıcının içinde `localhost` önce IPv6 `::1`'e çözülüyor; SeaweedFS 4.48 ise yalnızca `127.0.0.1`'de dinliyor.
   - Değişiklik yapılmadan önce denetim hep `Connection refused` alıyordu. `s3` "unhealthy" kalıyor, ona bağlı `spark`, `araclar` ve `s3-kur` hiç başlamıyordu (2026-12-09, Docker Desktop 29.10.1, macOS).
   - JVM ayarlarına (`JAVA_TOOL_OPTIONS`, `ES_JAVA_OPTS`, `CLI_JAVA_OPTS`, `KAFKA_HEAP_OPTS`) ve öteki satırlara dokunulmadı.
2. **Toplu hat ayrı dosyada.** Kitin `is/toplu_is.py` iskeleti **değiştirilmedi**. Proje hattı ondan türetilen `is/toplu_hat.py` dosyasıdır (ortak parçalar `is/hat_ortak.py`):
   - elle verilen şema,
   - karantina tablosu,
   - tam kayıt üzerinden tekrar ayıklama,
   - `yol_norm`,
   - `ip_bilgisi` ile join,
   - ip'nin HMAC-SHA256 ile maskelenmesi,
   - Delta tabloları.

   İskeletteki en sık IP payı hatası (pay son 3 günden, payda bütün tablodan) yeni dosyada düzeltildi.
3. **Ek paket:** grafikler için `araclar` kapsayıcısına `matplotlib==3.11.2` kurulur (§4, adım 8). Kapsayıcı yeniden oluşturulursa kurulum tekrarlanmalıdır.
4. **Akış üreticisi:** kitteki `araclar/uretici.py` korunur; `uretici/uretici.py` kopyası Kafka log anahtarını `ip+yol_norm` kullanacak şekilde değiştirir. Toplu üretim kitin özgün üreticisiyle yapılır.

## 3. Gizli anahtar (`.env`)

IP adresleri `IP_MASKE_ANAHTARI` ile HMAC-SHA256'dan geçirilir. Anahtar **depoda yoktur** (`.env` `.gitignore`'da) ve hiçbir log, kanıt ya da rapor dosyasına yazılmaz. İşler anahtarı bağlı klasörden (`/kit/.env`) okur; `docker-compose.yml` bunun için değiştirilmedi. Anahtarı depo kökünde **bir kez** oluşturun:

- macOS / Linux / WSL / Git Bash:
  ```bash
  python3 -c "import secrets; open('.env','x',encoding='utf-8').write('IP_MASKE_ANAHTARI=' + secrets.token_hex(32) + '\n')"
  ```
- Windows PowerShell (openssl yoksa), ya da her işletim sisteminde kapsayıcının içinden (çekirdek kit çalışırken; değer ekrana yazılmaz):
  ```
  docker compose exec -T araclar python -c "import secrets; open('/kit/.env','x',encoding='utf-8').write('IP_MASKE_ANAHTARI=' + secrets.token_hex(32) + '\n')"
  ```
  PowerShell'de `... > .env` ile yönlendirme yapmayın: Windows PowerShell 5.1 dosyayı UTF-16 yazar ve iş okuyamaz.

Anahtar 64 onaltılık karakter olmalıdır. Yoksa ya da kısaysa iş açıklayıcı bir hatayla durur.
`x` kipi mevcut `.env` dosyasının üzerine yazmayı reddeder; mevcut anahtarı silmeyin veya yeniden oluşturmayın.

> Yeni bir makinede yeni bir anahtar **farklı maskeler** üretir: `ip_maskeli` değerleri bizim kanıt dosyalarımızdakilerle tutmaz. Bu beklenen bir durumdur; sayılar (satır, oran, süre) değişmez. Toplu ve akış sonuçları aynı `ip_maskeli` üzerinden birleştirilecekse ikisi aynı anahtarla çalışmalıdır. Anahtar ekip içinde paylaşılacaksa depo dışından, güvenli bir kanaldan paylaşılır.

## 4. Sıfırdan çalıştırma — adım adım

Bütün komutlar depo kökünde çalıştırılır. Kapsayıcılar depo kökünü `/kit` olarak görür.

**Bu bölüm yalnızca boş veriye sahip, ayrı bir temiz kurulum içindir.** Mevcut başarılı deneylerin bulunduğu çalışma alanında, Docker volume'larında veya kanıt klasöründe aşağıdaki veri üretme, toplu yazma ve grafik oluşturma adımlarını tekrarlamayın. Özellikle 6. adım `s3://ham/log/` altındaki eski veriyi silebilir; 7. adım Delta tablolarını yeniden yazar; 8. adım eski grafik kanıtlarının üzerine yazabilir. 9–11. adımlar veri ekler veya tabloyu değiştirir. Bir başka bilgisayarda veya tamamen ayrı ve boş bir ortamda deneyin. İkinci Compose projesi aynı bilgisayarda varsayılan portlarla mevcut servislerle çakışır; izolasyon ve port ayarları ayrıca planlanmalıdır.

| # | Komut | Süre (bizde) | Beklenen |
|---|---|---|---|
| 1 | `docker compose up -d` | İlk sefer imaj indirme 5–15 dk (kit README'si) | `docker compose ps`: `bsm461-kafka` ve `bsm461-s3` **healthy**; `bsm461-spark`, `bsm461-araclar` **Up** |
| 2 | `docker compose --profile arama up -d` | İmaj indikten sonra ES 14 s'de healthy oldu (`kanit/dogrula-tam.txt`) | `bsm461-es` **healthy** |
| 3 | `./dogrula.sh --tam` (Windows PowerShell'de iki komut: `docker compose exec araclar python araclar/dogrula.py` ve `docker compose exec spark spark-submit is/dogrula_spark.py`) | İlk sefer 287,9 s (Spark kütüphaneleri iner) | Hiç ❌ yok; Elasticsearch ✅; MongoDB ➖ (kullanmıyoruz); "🎉 Spark tarafı çalışıyor." (`kanit/dogrula-tam.txt`) |
| 4 | `docker compose exec -T araclar python araclar/senaryo.py --grup B231210372 --sablon log` | ölçülmedi | `kanit/senaryo.txt` ile aynı kart (25.000 istek/s, tepe ×4, 600 s, %5 geç, %1 kayıp, 365 gün, p99 50 ms) |
| 5 | `.env` oluşturun (§3) | — | Depo kökünde `.env` (git'e girmez) |
| 6 | `docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 3000000 --gun 14` | 34,9 s | 14 dosya `s3://ham/log/tarih=…/parca-*.jsonl` (her biri 214.285 olay, sonuncusu 214.295) + `s3://ham/boyut/log/ip_bilgisi.csv` (2.000 satır); "✓ toplam 3.000.000 satır S3'e yazıldı (içinde 5.942 tekrar)" |
| 7 | `docker compose exec -T spark spark-submit is/toplu_hat.py` | Aşamaların toplamı 48,7 s (Spark açılışı hariç) | "ham satır: 3,000,000" · "karantina: 1,690" · "ayıklanan tekrar: 5,937 · temiz olay: 2,992,373" · "T2 satır: 223 … EVET" · dört Delta tablosu `v0 WRITE` (`kanit/adim03-toplu-hat.txt`) |
| 8 | `docker compose exec araclar pip install matplotlib==3.11.2` ve ardından `docker compose exec -T araclar python analiz/adim03_grafikler.py` | 0,9 s (kurulum hariç) | `kanit/g1-saatlik-trafik.png`, `kanit/g2-hata-yollari.png`, `kanit/adim03-grafik-bulgular.txt` |
| 9 | `docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 214285 --gun 1 --ekle` | 2,8 s | Son günün klasörüne ikinci bir dosya (214.285 olay, 407 tekrar); "--ekle" **şart**, yoksa üretici eski veriyi siler |
| 10 | `docker compose exec -T spark spark-submit is/adim03_z7_ekle.py` | ölçülmedi | 126 karantina · 213.752 eklendi · `log_olay` v1 Append · `versionAsOf 0: 2,992,373` / `versionAsOf 1: 3,206,125` (`kanit/adim03-z7-ekle.txt`) |
| 11 | `docker compose exec -T spark spark-submit is/adim03_optimize.py` | ölçülmedi | Ek partinin bölümü 2 dosyadan 1 dosyaya; `log_olay` v2 OPTIMIZE (bizde 9 → 1, çünkü ek parti 8 dosya yazmıştı; `kanit/adim03-optimize.txt`) |

**Sıra önemlidir.** T1/T2 ilk 14 gün (3.000.000 ham satır) üzerinden hesaplanır.
- 7. adım 9. adımdan **önce** çalışmalıdır. Ek partiden sonra `toplu_hat.py` yeniden çalıştırılırsa 15 dosyanın hepsini (3.214.285 satır) okur ve tabloları onunla yeniden yazar.
- 10. adım yalnızca 7. adımdaki sürüm 0'dan sonra gelen dosyayı işler. Aynı dosyayı ikinci kez eklemez; Delta `userMetadata` alanına bakar.

**Adım 3 deneyleri** (isteğe bağlı; kanıtları zaten `kanit/` altında):
- `docker compose exec -T spark spark-submit is/adim03_broadcast.py`
  - Z5: broadcast açık ↔ kapalı.
  - Sekiz çalıştırma, sorgu süreleri toplamı 40,5 s.
  - Veri 3.000.000 satırken, yani 9. adımdan önce çalıştırılmalı.
- `python3 analiz/adim03_atomik_kes.py erken|gorev|commit`
  - Z7 atomik yazma deneyi; ana makinede çalışır.
  - Her tetik 2 biçim × 2 sinyal; kanıt dosyalarındaki saatlere göre her biri 1–3 dk.
  - Deney klasörleri `s3://tablolar/deney/` ve `s3://islenmis/deney/` altına yazılır.
- `docker compose exec -T spark spark-submit is/toplu_hat.py --bekle`: iş bitince Spark UI (http://localhost:4040) açık kalır. Devam etmek için `docker compose exec spark touch /tmp/spark_ui_devam` çalıştırın.

**Ölçüm ve kanıt dosyaları üzerine yazılır.**
- Betikler `kanit/` altındaki çıktılarını yeniden yazar ve `kanit/olcumler.csv`'ye satır ekler. Farkı görmek için `git diff kanit/`.
- Başka bir makinede ölçüm alırken makine adını kapsayıcıya verin. Örnek: `docker compose exec -T -e MAKINE=Win-i5-16GB spark spark-submit is/toplu_hat.py`. Ayar verilmezse `makine` sütununa `Mac-M2-16GB` yazılır.
- Farklı makinelerin süreleri birbiriyle karşılaştırılmaz.

## 5. Docker'daki veri depoda yok

- S3 kovaları, Delta tabloları, Kafka konuları ve Elasticsearch indeksleri Docker birimlerinde (volume) durur, depoya girmez. Büyük ham veri de depoya konmaz (yönerge Bölüm 7).
- Hepsi yukarıdaki komutlarla yeniden üretilir: **aynı grup kodu aynı veriyi üretir**, toplu hat yeniden çalışınca tablolar yeniden oluşur.
- Bir uyarı: üreticinin `--gun N` seçeneği **üretim gününden geriye** N gün üretir (bizim verimiz 2026-12-09'da üretildi, günler 2026-11-25 … 2026-12-08). Başka bir gün üretilirse `tarih=` değerleri kayar. Bizim sayılarımızla birebir karşılaştırma ancak aynı tarihlerle yapılabilir; başka tarihlerde sayıların değişip değişmediği denenmedi.
- Bu yüzden dosya adları (`parca-<rastgele>.jsonl`) ve Delta sürüm zaman damgaları da her çalıştırmada farklıdır.
- `docker compose down -v` bütün proje volume verilerini siler; mevcut veriler üzerinde kullanmadan önce açık onay gerekir.

## 6. Klasör düzeni

```
README.md             bu dosya            DEVAM.md        devam raporu       kit-README.md   kitin README'si
CLAUDE.md, AGENTS.md  kurallar ve kararlar (aynı içerik)
docker-compose.yml    kitten; tek değişiklik §2.1      spark-defaults.conf, log4j2.properties, bin/   kitten
araclar/              kitin araçları (üretici, senaryo, doğrulama) — değiştirilmedi
uretici/              Kafka anahtarı uyarlanmış log üreticisi
is/                   Spark işleri: toplu_hat.py, hat_ortak.py, adim02_*.py, adim03_*.py; kitin toplu_is.py, akis_iskelet.py
analiz/               Python analiz betikleri: olcum.py (ölçüm yazıcı), adim0N_*.py
kanit/                ölçümler (olcumler.csv), günlükler, explain-*.txt, spark-ui-*.png, grafikler, senaryo.txt, ortam.png
rapor-parcalari/      adim-01.md … adim-08.md, mimari.md
```

## 7. Z8 akış denemesi (geliştirme aşaması)

`uretici/uretici.py`, kit üreticisinin kopyasıdır. Yalnızca log akışının Kafka anahtarı, IP ve normalleştirilmiş yolun JSON dizisi olacak şekilde değiştirilmiştir; kit dosyasına dokunulmamıştır. Tek brokerli yerel `web-loglari` konusu 71 bölüm ve RF=1 ile oluşturulmuştur. Bu bölüm sayısı kapasite garantisi değildir; bk. `rapor-parcalari/adim-04.md`.

**Yalnızca yeni ve boş ortamda**, `web-loglari` konusu ve `es01` deney çıktıları önceden yokken aşağıdaki komutları sırayla çalıştırın. Bu örnek Kafka'ya veri, S3'e deney çıktısı ve checkpoint, Elasticsearch'e indeks ve `kanit/` altına deney sonuçları yazar. Var olan ortamda aynı deney adı veya kanıt dosyaları varsa çalıştırmayın. Kafka konusu zaten varsa bölüm sayısını kontrol edin; konuyu silmeyin. `MAKINE` değerini çalıştığınız makineye göre değiştirin.

```powershell
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic web-loglari --partitions 71 --replication-factor 1
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic web-loglari
docker compose exec -T araclar python uretici/uretici.py --grup B231210372 --sablon log --konu web-loglari --hiz 50 --sure 60
docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/akis_hat.py --asama temizle --deney es01 --konu web-loglari --esik 0.15 --available-now
docker compose exec -T -e MAKINE=Windows-Yerel spark spark-submit is/akis_hat.py --asama analiz --deney es01 --esik 0.15 --es-cikti --available-now
```

İlk komuttan sonra bölüm sayısı gerçekten 71 olmalıdır; var olan farklı bölüm sayısı `--if-not-exists` ile değiştirilmez. Üretici bittikten sonra temizleme, ardından analiz işi çalışır; `--available-now` mevcut girdiyi işleyip çıkar. Analiz `z8-es01-oran` ve `z8-es01-yollar` indekslerini oluşturur; §8 bunları kullanır. Sürekli çalışma için `--available-now` kaldırılıp işler ayrı terminallerde yürütülebilir. Yeniden başlatmada aynı deney adı checkpoint'i korur; yeni deney bağımsız ad kullanmalıdır. 10 dakika watermark ve 1 dakika kayma seçilmiştir. 71 bölüm tepe kapasitesi veya uçtan uca garanti kanıtı değildir.

## 8. Z6/Z9 servis indeksleri ve sorgu ölçümü

Onaylanan model olayları değil, beş dakikalık pencere özetlerini sunar. `z6z9-es01-oran` ve `z6z9-es01-yollar` açık eşlemeli indekslerdir; tam yol filtresi `yol_norm` keyword alanından, kelime araması isteğe bağlı `yol_norm.metin` alanından yapılır. Deneylerde kullanılan 170 belge `z8-es01-*` özetlerinden kopyalandı. **Yalnız ayrı temiz ortamda**, §7'deki iki kaynak indeks dolu ve iki hedef indeks yokken kurulum ve p99 ölçümü:

```powershell
docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim05_servis.py
docker compose exec -T -e MAKINE=Windows-Yerel araclar python analiz/adim05_dogrula.py
```

İlk komut iki hedefin yokluğunu ve iki kaynağın dolu olduğunu herhangi bir indeks oluşturmadan kontrol eder. Yine de ağ veya işlem hatası ön kontrolden sonra oluşursa kısmi hedef kalabilir; elle silmeyin, önce durumu inceleyin ve onay alın. Her iki komut da `kanit/olcumler.csv` dosyasına ekleme ve sabit kanıt dosyalarına yazma yapar; mevcut kanıtların bulunduğu projede tekrarlamayın. Sonraki akış güncellemeleri için §7'deki analiz komutuna `--es-on-ek z6z9-es01` eklenir. `adim05_servis.py` sorgu başına 20 ısınma ve 300 ölçüm yapar; küçük veri ve tek istemcili p99 gerçek tepe yük garantisi değildir. Model ve sınırlar [adim-05.md](rapor-parcalari/adim-05.md) içinde.

Servis sonucunu pencere başlangıcı/bitişi ve sorgu anındaki zaman durumuyla almak için:

```powershell
docker compose exec -T araclar python analiz/servis_sorgu.py
```

Yanıt `sorgu_zamani_utc`, pencere `start/end`, `yayin_zamani_utc` ve her belge için `zaman_durumu` içerir. Pencere sonu **veya** son yayın 600 saniyeden daha eskiyse `bayat=true`; yayın ya da pencere başlangıcı gelecekteyse `bayat=null` ve `gelecek_zaman` döner. Sonuçlar watermark kesinleşme bilgisi sunmadığı için her zaman `gecici=true` ve `kesinlesme=bilinmiyor` olarak gösterilir. Elasticsearch kapalıysa sorgu hata verir; bu istemci önbellekli son sonucu sunmaz. Parametre `--bayat-siniri` ile değiştirilebilir. Bu istemci için p99 tekrar ölçülmemiştir; Adım 5'teki p99 ham ES sorgularına aittir.

## 9. Z11 kırılma değerlendirmesi

`rapor-parcalari/adim-06.md` en az üç kırılma noktasını ve gerçek ES kesinti deneyini açıklar. Önceki Mac kanıtları korunmuştur. Deneyin ilk çalışması ve tekrar günlüğü, kayıt karşılaştırması ve sınırları `kanit/kirilma-deneyi-elasticsearch.txt` içinde özetlenir. Deney, servis kesintisi içerdiğinden yalnızca kullanıcı onayıyla yapılır; mevcut deney adı ve kanıtı varken betik bunları ezmemek için durur. Gerçek tepe yük kapasitesi ve uçtan uca tam bir kez garantisi doğrulanmamıştır.

## 10. Z9 tamamlayıcı Kibana panosu

Şablon 1 için yönergede arama/pano ifadeleri farklı yerlerde geçtiğinden, mevcut ES arama ve toplama sorgularına ek olarak Kibana 8.15.3 panosu eklendi. Compose dosyasındaki mevcut `pano` profili kullanılır:

```powershell
docker compose --profile pano up -d
```

Kibana açıldıktan sonra <http://localhost:5601/app/dashboards#/view/b231210372-pano-v1> adresine gidin. İlk açılış birkaç dakika sürebilir. Pano `z6z9-es01-oran` ve `z6z9-es01-yollar` indekslerinin **mevcut son özetlerini** okur; bu indeksler ve belgeler §7–8 ile oluşturulmuş olmalıdır. Pano tanımı taşınabilir olarak `kanit/adim11-kibana-dashboard-teslim.ndjson` dosyasındadır. Yeni Kibana ortamında **Stack Management → Saved Objects → Import** ile içe aktarın; aynı kimlikler varsa üzerine yazma seçeneğini kullanmayın. Veri ve ES indeksleri dışa aktarımın içinde değildir.

Panelde 5xx oranı ve %15 eşik, durum kodu bilinen pencere istek sayısı, son pencerenin ortalama süreye göre yavaş yolları ve veri zamanı gösterilir. Trafik grafiği tüm istekler değil `durum` değeri bulunan isteklerdir; pencereler örtüşür ve sayıları toplanarak tekil trafik gibi yorumlanmaz. İlk iki grafik ve yol grafiği en fazla son 1.000 belgeyi kullanır. Üstteki Kibana zaman/KQL filtresi bu Vega sorgularına **uygulanmaz**; pano başlığı da bunu belirtir. Zamanlar grafikte UTC'dir. Yenileme için Kibana **Refresh** kullanın; otomatik yenileme ayarlanmadı.

Son pencere bitişi veya yayın zamanı 600 saniyeden eskiyse durum `BAYAT`; pencere başlangıcı veya yayın zamanı gelecekteyse `GELECEK ZAMAN` gösterir. Bu değerlendirme pano yenilendiğinde yapılır. Watermark kesinleşmesi indekslerde bulunmadığından sonuçlar `GEÇİCİ: kesinleşme bilinmiyor` olarak sunulur. Elasticsearch kapalıyken son sonuç için önbellek yoktur. Ekran kanıtı `kanit/adim11-kibana-pano-teslim.png`, deney koşulları [adim-11.md](rapor-parcalari/adim-11.md) içindedir.
