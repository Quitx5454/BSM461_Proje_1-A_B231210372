# İki dakikalık demo rehberi

Hazırlığı sunumdan önce yapın; projeye ait olmayan konteynerlere dokunmayın. Ekran kaydı henüz oluşturulmadı. Aşağıdaki kontroller salt okunurdur; mevcut topic, veri, checkpoint ve kanıtları değiştirmez.

## Ön hazırlık

1. Docker Desktop'ı açın; proje klasöründe `docker compose --profile pano ps --all` çalıştırın. Servisler duruyorsa mevcut proje için `docker compose --profile pano up -d` yalnız uygun çalışma ortamında kullanılabilir. `down -v` çalıştırmayın.
2. `http://localhost:5601/app/dashboards#/view/b231210372-pano-v1` sayfasını önceden açın. İndeksler boş veya Kibana hazır değilse eski kanıt görsellerini kullanın.
3. PowerShell'de `docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic web-loglari` ile 71 bölümü gösterin.
4. `docker compose exec -T araclar python analiz/servis_sorgu.py` ile Elasticsearch sonuçlarını ve veri zamanını gösterin; ES erişilebilir olmalıdır. Bu sorgu sonuçları okur.
5. `kanit/bagimsiz-test/03-akis-sonuclari.png` ve `kanit/adim11-kibana-pano-teslim.png` dosyalarını yedek olarak açık tutun. Bunlar ekran görüntüsüdür; canlı akış veya video kaydı değildir.

## Sunumda: 5–7. dakika

- 30 sn: Kafka bölüm bilgisi ve üstteki akış şemasını gösterin.
- 45 sn: `servis_sorgu.py` sonucu ve Kibana'da oran, eşik, trafik ve yolları gösterin.
- 45 sn: sonuçların geçici ve bayat olabileceğini; ES kapalıysa bu istemcide önbellek olmadığını açıklayın. Canlı sistem çalışmıyorsa önceden alınmış kanıt ekranına geçin.

## Ayrı test ortamında kontrollü akış hazırlığı

Bu bölüm yalnızca proje ana verilerinden tamamen ayrı ve boş bir Docker test ortamında, sunumdan önce denenmelidir. Komutlar yeni topic, S3 verisi, checkpoint, ES indeksleri ve yeni `kanit/adim04-demo01-*` dosyaları oluşturur. `demo01` veya `bsm461-demo01` daha önce kullanıldıysa aynı adla devam etmeyin; farklı, kullanılmamış ad seçin. Hiçbir topic, indeks veya dosyayı silmeyin. Ana ortamdaki `web-loglari` konusuna veri göndermeyin.

```powershell
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic bsm461-demo01 --partitions 1 --replication-factor 1
docker compose exec -T araclar python uretici/uretici.py --grup B231210372 --sablon log --konu bsm461-demo01 --hiz 20 --sure 20
docker compose exec -T -e MAKINE=Demo-Bagimsiz spark spark-submit is/akis_hat.py --asama temizle --deney demo01 --konu bsm461-demo01 --esik 0.15 --available-now
docker compose exec -T -e MAKINE=Demo-Bagimsiz spark spark-submit is/akis_hat.py --asama analiz --deney demo01 --esik 0.15 --es-cikti --available-now
docker compose exec -T araclar python analiz/servis_sorgu.py --indeks-oneki z8-demo01
```

Komutlar sıralı çalışır ve son ikisi yeni S3 verisini okuyup ayrı ES indeksleri oluşturur; işlem, Spark açılışı nedeniyle iki dakikayı aşabilir. Bu yüzden önceden prova edin. Hazır Kibana panosu `z6z9-es01-*` indekslerini kullanır; `z8-demo01-*` çıktısını kendiliğinden göstermez. Ayrı demo çıktısını terminalden, mevcut panoyu kendi veri zamanı ile gösterin. Bu komutlar bu hazırlık sırasında çalıştırılmadı.

Hazır değilse canlı üretim yapılmış gibi anlatmayın. Önceden kaydedilmiş video yoktur; ekip isterse sunum öncesinde ayrı ortamda gerçek kısa ekran kaydı hazırlamalıdır.
