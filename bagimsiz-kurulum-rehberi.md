# Bağımsız küçük veri kurulum ve doğrulama rehberi

**Uygulayacak kişi:** Zekiye Nur Kırat. **Durum:** Test planlandı; henüz çalıştırılmadı. Bu rehber başka bilgisayardaki, daha önce bu projeyi çalıştırmamış boş Docker ortamı içindir. Sonuçlar `kanit/bagimsiz-test-sablonu.md` dosyasına sonradan yazılır. Bu test geçmiş Mac veya Windows deneylerinin tekrarı ya da 100.000 olay/s kapasite testi değildir.

## 1. Ön koşullar ve güvenlik

- Windows'ta Docker Desktop + WSL 2, PowerShell ve Git; Mac'te Docker Desktop, Terminal ve Git gerekir. Docker'a Elasticsearch/Kibana ile en az 7 GB bellek ayırın; yeterli boş disk ve internet gerekir. İlk açılışta imajlar ve Spark paketleri indirilir.
- Terminalde `docker --version`, `docker compose version`, `git --version` çalıştırın. Docker Desktop tamamen açılmış olmalıdır.
- `docker ps -a --filter name=bsm461` ve `docker volume ls --filter name=bsm461` ile bu bilgisayarda önceki `bsm461` kapsayıcı/volume'u bulunmadığını kontrol edin. **Herhangi bir sonuç varsa veya 9092, 8333, 9200, 5601, 4040 portları kullanımda ise devam etmeyin; proje ekibine bildirin.** Compose dosyasındaki sabit `bsm461` adı, konteyner adları ve portlar nedeniyle başka klasör seçmek tek başına Docker verilerini ayırmaz. Mevcut sistemi durdurmayın, silmeyin, `down -v` veya `prune` çalıştırmayın.
- Aşağıdaki üretici ve batch komutları boş test ortamına veri yazar; batch bazı Delta tablolarını ve test kopyasındaki bazı `kanit/` dosyalarını yeniden yazar. **Ana proje klasöründe, mevcut proje volume'larında veya asıl kanıt kopyasında çalıştırmayın.**

## 2. Güncel kodu güvenli edinme

GitHub'daki branch, ekibin son yerel commit'lerini ancak kullanıcı onayıyla gönderim yapıldıysa içerir. Bu rehberi gönderen ekip üyesi **test edilecek commit kimliğini** ayrıca bildirmelidir. İki seçenek:

1. Güncel commit GitHub'a gönderilmişse yeni boş bir klasörde `git clone --branch streaming-development https://github.com/Quitx5454/BSM461_Proje_1-A_B231210372.git` çalıştırın.
2. Gönderilmemişse ekip üyesi proje klasöründe **mevcut olmayan** `bsm461-bagimsiz-test.bundle` adıyla `git bundle create bsm461-bagimsiz-test.bundle streaming-development` oluşturabilir; dosyayı güvenli kanaldan iletir. Alıcı yeni boş klasörde `git clone --branch streaming-development <bundle-dosyasi> bsm461-bagimsiz` çalıştırır. Bundle yalnız commit edilmiş dosyaları içerir; `.env`, Docker volume'ları ve commit edilmemiş dosyalar aktarılmaz. Bundle'ı depoya commit etmeyin.

Oluşan klasöre girin: GitHub seçeneğinde `cd BSM461_Proje_1-A_B231210372`, bundle seçeneğinde `cd bsm461-bagimsiz`. `git rev-parse HEAD` çıktısını ekipten gelen test commit'iyle karşılaştırın ve şablona kaydedin. Commit farklıysa devam etmeyin. Bu klasör test kopyasıdır; gerçek proje klasörünüz değildir.

## 3. Eski kanıtları koruyarak boş test kanıt alanı

Git klonunda arkadaşların `kanit/` dosyaları bulunur; batch işi bazılarını aynı adla yazar. Test kopyasında önce `kanit` klasörünü `kanit-korunan` olarak **yeniden adlandırın**, sonra boş `kanit` klasörü ve başlıklı `olcumler.csv` oluşturun. Hedef `kanit-korunan` zaten varsa durun, üzerine yazmayın. Bu işlem özgün kanıtları silmez; yalnız test kopyasında yollarını ayırır. Windows PowerShell:

```powershell
if (Test-Path -LiteralPath 'kanit-korunan') { throw 'Korunan klasör zaten var; durun.' }
Move-Item -LiteralPath 'kanit' -Destination 'kanit-korunan'
New-Item -ItemType Directory -Path 'kanit' | Out-Null
[System.IO.File]::WriteAllText((Join-Path (Get-Location) 'kanit/olcumler.csv'), "tarih,adim,ne_olculdu,kosul,tekrar_no,deger,birim,makine`n", [System.Text.UTF8Encoding]::new($false))
```

macOS Terminal:

```bash
test ! -e kanit-korunan || { echo 'Korunan klasör zaten var; durun.'; exit 1; }
mv kanit kanit-korunan
mkdir kanit
printf 'tarih,adim,ne_olculdu,kosul,tekrar_no,deger,birim,makine\n' > kanit/olcumler.csv
```

Pano tanımı artık `kanit-korunan/adim11-kibana-dashboard-teslim.ndjson` konumundadır. Test sırasında oluşan `kanit/` yalnız test sonuçları içindir. Bu geçici kopyanın değişikliklerini GitHub'a göndermeyin. Test sonrası iki klasörü de koruyun ve ekipten yönlendirme alın.

## 4. Servisler ve gizli anahtar

Bu adımı yalnız 1. bölümde Docker ortamının boş olduğu doğrulandıktan sonra yürütün:

```text
docker compose --profile pano up -d
docker compose --profile pano ps --all
docker compose exec -T araclar python araclar/dogrula.py
docker compose exec -T spark spark-submit is/dogrula_spark.py
```

Kafka, S3 ve ES `healthy`, Spark/araçlar `Up` olmalı; `s3-kur` `Exited (0)` olması normaldir. Kibana'nın `http://localhost:5601/api/status` adresi açılana dek bekleyin. İlk Spark açılışında paketlerin indirilmesi zaman alabilir. Kaynak raporda bu testin başka bilgisayarda geçtiği henüz iddia edilmez.

Yeni test kopyasında `.env` **yoksa**, anahtarı bir kez aşağıdaki komutla oluşturun; `x` kipi var olan dosyayı ezmeyi reddeder. Anahtarı hiçbir yere kopyalamayın, göstermeyin veya Git'e eklemeyin:

```text
docker compose exec -T araclar python -c "import secrets; open('/kit/.env','x',encoding='utf-8').write('IP_MASKE_ANAHTARI=' + secrets.token_hex(32) + '\n')"
```

## 5. Küçük toplu veri ve Batch

Test ortamında yalnızca 10.000 olay ve bir gün üretin; üç milyon olay üretmeyin. Aşağıdaki iki komut yalnız ayrılmış, boş Docker verisinde çalıştırılmalıdır. Üretici `--ekle` olmadan aynı konumdaki ham logları silebilir; Spark işi test Delta tablolarını yeniden yazar.

```text
docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 10000 --gun 1
docker compose exec -T -e MAKINE=Zekiye-Bagimsiz spark spark-submit is/toplu_hat.py
```

Çıkış kodlarını ve ham/temiz/karantina sayısını şablona kaydedin; üretici ve temizleme kusurları nedeniyle temiz sayı 10.000 olmak zorunda değildir. Batch betiğinin bazı ölçüm koşulu açıklamaları tarihsel olarak `14 gun` der; bu test **1 gündür**, CSV'deki bu sabit açıklamayı deney koşulu kanıtı kabul etmeyin. Test verisinde nadir görülen bir hata olursa kaydedin; tamamlanmış gibi işaretlemeyin.

Delta'nın erişimini ve tarihçesini sorgulayın (PowerShell ve macOS Terminal'de tek tırnaklarla):

```text
docker compose exec -T spark spark-sql -e 'SELECT COUNT(*) AS temiz FROM delta.`s3a://tablolar/log_olay`'
docker compose exec -T spark spark-sql -e 'DESCRIBE HISTORY delta.`s3a://tablolar/log_olay`'
docker compose exec -T spark spark-sql -e 'SELECT * FROM delta.`s3a://tablolar/log_t1_saat` LIMIT 5'
docker compose exec -T spark spark-sql -e 'SELECT * FROM delta.`s3a://tablolar/log_t2_hata_yol` LIMIT 5'
```

## 6. Kafka ve Spark Structured Streaming

Boş test ortamında topic'i oluşturup doğrulayın; `--if-not-exists` mevcut topic'in bölüm sayısını değiştirmez. Sonuç 71 değilse durun ve ekibe bildirin; silmeyin.

```text
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic web-loglari --partitions 71 --replication-factor 1
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic web-loglari
docker compose exec -T araclar python uretici/uretici.py --grup B231210372 --sablon log --konu web-loglari --hiz 50 --sure 60
docker compose exec -T -e MAKINE=Zekiye-Bagimsiz spark spark-submit is/akis_hat.py --asama temizle --deney es01 --konu web-loglari --esik 0.15 --available-now
docker compose exec -T -e MAKINE=Zekiye-Bagimsiz spark spark-submit is/akis_hat.py --asama analiz --deney es01 --esik 0.15 --es-cikti --available-now
```

Komutlar sırasıyla veri üretir, temiz S3 çıktısını ve ardından `z8-es01-oran`/`z8-es01-yollar` indekslerini oluşturur. Bu bir kısa işlev denemesidir; 71 bölümün tepe kapasitesini veya gecikme hedefini doğrulamaz. `kanit/adim04-es01-*-sonuc.jsonl` dosyalarında pencere sonuçlarını, komutların çıkış kodlarını kaydedin. Hata olursa aynı deney adını rastgele yeniden kullanmayın; checkpoint/kanıtın durumunu ekiple değerlendirin.

## 7. Elasticsearch indeksleri, arama ve aggregation

`z8-es01-*` kaynak indeksleri dolu ve `z6z9-es01-*` hedefleri yoksa aşağıdaki betik hedef indeksleri kurar, kaynak özetlerini kopyalar ve her üç sorguyu 20 ısınma + 300 tekrarla ölçer (toplam 900 ölçümlü istek). Test kopyasındaki `kanit/olcumler.csv` ve `adim05-servis-arama.json` dosyasına yazar. Bu betiği mevcut ana proje indekslerinde çalıştırmayın.

```text
docker compose exec -T -e MAKINE=Zekiye-Bagimsiz araclar python analiz/adim05_servis.py
docker compose exec -T araclar python analiz/servis_sorgu.py
```

İlk komut hedef varsa ya da kaynak eksik/boşsa yazmadan durur; başladıktan sonraki ağ hatası kısmi hedef bırakabilir. Böyle bir durumda hiçbir şey silmeyin ve ekibe bildirin. Sonuç JSON'u arama ve `terms`/`avg` toplama sorgularını ve yanıtlarını içerir. Ayrıca iki salt okunur GET kontrolü Windows PowerShell'de `curl.exe`, Mac Terminal'de `curl` ile yapılabilir:

```text
curl -s "http://localhost:9200/z6z9-es01-oran/_count"
curl -s "http://localhost:9200/z6z9-es01-yollar/_search?size=1"
```

PowerShell'de `curl` yerine `curl.exe` yazın. Arama ve aggregation sorgularının detaylarını `kanit/adim05-servis-arama.json` içindeki `sorgular.yol_arama` ve `sorgular.yol_toplama` alanlarında kontrol edin; Kibana Dev Tools'a bu JSON'daki `sorgu` gövdeleriyle POST istekleri de gönderilebilir. Her iki sonucun hata vermediğini ve kaynaklarda belge olduğunu kaydedin.

Kibana açıldıktan sonra **Dev Tools** bölümünde aşağıdaki iki salt okunur sorguyu da ayrı ayrı çalıştırabilirsiniz. İlk sorguda kullanılan yol örnektir; veri setinde bulunmazsa sıfır sonuç dönebilir. İkinci sorgu yola göre pencere belgelerini sayar ve ortalama süreyi hesaplar; örtüşen pencerelerdeki belge sayısı tekil istek sayısı değildir.

```text
GET z6z9-es01-yollar/_search
{"size": 3, "query": {"term": {"yol_norm": "/api/arama"}}}

GET z6z9-es01-yollar/_search
{"size": 0, "aggs": {"yollar": {"terms": {"field": "yol_norm", "size": 5}, "aggs": {"ortalama_sure": {"avg": {"field": "ortalama_ms"}}}}}}
```

## 8. Kibana içe aktarma ve pano

1. `http://localhost:5601` → **Stack Management → Saved Objects → Import** açın.
2. Test kopyasındaki `kanit-korunan/adim11-kibana-dashboard-teslim.ndjson` dosyasını seçin. Aynı kimlikli nesne varsa **üzerine yazmayın**, durumu ekibe bildirin.
3. `http://localhost:5601/app/dashboards#/view/b231210372-pano-v1` adresinde oran/eşik, trafik, yavaş yol ve durum panellerini inceleyin.
4. Paneller son indeks verisini gösterir; üstteki zaman/KQL filtresi uygulanmaz. Pencereler örtüşür, trafik çubukları toplanmaz. Sonuçlar kesinleşme bilgisi içermediği için geçicidir; pencere veya yayın zamanı 600 saniyeden eskiyse bayat gösterilir. Yalnızca bu testte üretilen verinin görünmesi beklenir.

## 9. Sonuçların kaydı

`kanit-korunan/bagimsiz-test-sablonu.md` şablonunu okuyun ve sonucu yeni bir dosyaya kaydedin. Örneğin PowerShell'de `Copy-Item -LiteralPath kanit-korunan/bagimsiz-test-sablonu.md -Destination kanit/bagimsiz-test-sonucu.md`, macOS Terminal'de `cp -n kanit-korunan/bagimsiz-test-sablonu.md kanit/bagimsiz-test-sonucu.md` kullanın; PowerShell komutundan önce hedef dosyanın bulunmadığını kontrol edin. Üyeye, gerçek işletim sistemine, işlemci/RAM ve Docker sürümüne, teste alınan commit'e, komutların sonucuna, hata/çözüme ve kanıt dosyalarına göre doldurun. İşletim sistemi Windows veya Mac olarak açık yazılmalıdır; `Zekiye-Bagimsiz` etiketi test koşullarını şablonda tamamlayıcıdır.

Servis durumu, batch sonucu, iki akış sorusu, ES arama/toplama ve panonun ekran görüntülerini **kişisel kullanıcı adı, ham IP, anahtar veya token göstermeden** test kanıt klasörüne kaydedin. Sonuçları grup üyelerine iletin; henüz yapılmadığı için hiçbir aşama önceden başarılı işaretlenmez. Volume, topic, indeks veya kanıt temizliği için ayrıca proje onayı gerekir.
