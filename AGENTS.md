> Bu dosya CLAUDE.md ile aynıdır; başka yapay zekâ araçları için. Kurallar değişirse ikisini birlikte güncelle.

# BSM 461 Büyük Veriye Giriş — Dönem Projesi (Şablon 1: Web sunucu log analizi)

## Proje bilgileri
- GRUP_KODU: `B231210372` (dosyalarda ve üretici komutlarında kullanılabilir)
- Şube: **1-A** (yazımı kesinleşti). Depo: **`BSM461_Proje_1-A_B231210372`** (GitHub, açık). Teslim PDF'leri: `BSM461_Proje_1-A_B231210372.pdf` ve `BSM461_Proje_1-A_B231210372_sunum.pdf`. Depodaki öteki dosya adlarında şube kullanılmaz.
- Üyeler üç kişidir. Kullanıcının verdiği gerçek ad ve numaralar kapak ve katkı beyanında kullanılır; geçmiş kanıtların Üye A/B/C etiketleri değiştirilmez. Fiilî katkılar ve nihai rapor/YZ beyanı onayları bekler; mimari şema onayı kullanıcı tarafından doğrulanmıştır.
- Son teslim: **11 Aralık 2026 Cuma 23.59**. Rapor ve sunum PDF SABIS'e, kod ve kanıtlar açık GitHub deposuna, `teslim` etiketiyle.
- Yönerge: `yonerge/Proje-Odevi.pdf` (27 sayfa; depoya girmez, `.gitignore`'da).
- Kit: https://github.com/sumeyyekaynak/bsm461-proje-kit (içeriği depo kökünde).

## Kararlar
- Şablon 1 (log). Hocanın kiti kullanılacak.
- Elasticsearch hem servis deposu hem arama olacak. Z9 için tamamlayıcı Kibana panosu kullanıcı onayıyla eklendi; MongoDB yok. Toplu grafikler Python ile.
- Akış soruları: (1) Son 5 dakikada 5xx oranı eşiği aştı mı? (2) Hangi yol en yavaş?
- Toplu sorular: (1) Günün saatine göre trafik nasıl değişiyor? (2) En çok hata üreten yollar hangileri?
- İstekleri karşılayan en sade çözüm. Yönergede olmayan bileşen eklenmez.

### Üyelerin onayladığı kararlar (Adım 2 başında)
1. **Tekrar ayıklama tam kayıt üzerinden yapılır** (bütün alanlar). Gerekçe: olay kimliği yok; `(olay_zamani, ip, yol, yontem)` tekil değil (Adım 1'de 64 çift).
2. **Yol normalleştirme:** sayısal kimlik içeren yol parçaları `{id}` olur (`/urun/12` → `/urun/{id}`, `/api/stok/32` → `/api/stok/{id}`). Analizler `yol_norm` üzerinden yapılır; toplu hatta ham `yol` düzeyinde aykırı tek bir yol var mı diye ayrıca bakılır.
3. **Kapasite:** Kafka ve akış katmanı tepeye (100.000 olay/s), depolama ortalamaya göre planlanır. Gerekçe: 600 sn uyarı sınırı; ortalamaya göre planlanırsa tepe saatte gecikme birikir.

### Adım 2 kararları (ölçümler: `rapor-parcalari/adim-02.md`)
4. **Parquet kodeği: zstd** (Üye A). snappy'ye göre %16,7 küçük; okuma farkı ölçüm gürültüsünün içinde.
5. **Bölüm anahtarı: `ip+yol_norm`** (Üye A). 8 bölümde en dolu ÷ ortalama 1,460 (`ip`: 2,522). Kafka anahtarı kitin üreticisinde `ip`; değiştirmek için üretici değiştirilecek (`uretici/` açılır), uygulama Adım 11'de (Z8, Üye C ile).
6. **S3 düzeni: `tarih=YYYY-MM-DD/`, gün başına tek dosya** (Üye C). Yazmadan önce `repartition("tarih")`; iskeletin 112 küçük dosyası birleştirilir.
7. **Ağ bölünmesi: alım C, sunum A** (Üye A). Kafka ve S3 tutarlılığı seçer (üretimde RF=3, `min.insync.replicas=2`, `acks=all`); Elasticsearch ve grafikler son bilinen sonucu "bayat" işaretiyle göstermeye devam eder. PACELC: alım PC/EC, sunum PA/EL.

### Adım 3 başında onaylanan kararlar
8. **Kirli veri:** `olay_zamani`, `ip` ya da `yontem` eksik/null olan kayıtlar ana tabloya girmez, ayrı bir karantina Delta tablosuna yazılır (sayısıyla). `bayt` ya da `ajan` eksik olanlar ana tabloda null kalır; toplamlarda null'lar hesaba katılmaz. Gerekçe: ip olmadan join ve KVKK maskeleme yapılamaz; bayt/ajan iki toplu soruyu etkilemez.
9. **Temizleme sırası:** kirli ayırma → tam kayıt üzerinden tekrar ayıklama → `yol_norm` → `ip_bilgisi` ile join → ip'yi HMAC-SHA256 ile maskele (`ip_maskeli`) ve ham `ip` sütununu at → toplulaştırma.
10. **Performans kararı (Z5):** broadcast join açık ↔ kapalı (`spark.sql.autoBroadcastJoinThreshold=-1`). Tek karar bu.
11. **Gizli anahtar:** `.env` dosyasında `IP_MASKE_ANAHTARI` (`openssl rand -hex 32`). `.env` `.gitignore`'da. Anahtarın değeri hiçbir log, kanıt ya da rapor dosyasına yazılmaz. `docker-compose.yml` değişmez; iş anahtarı bağlı klasörden (`/kit/.env`) okur.
12. **`yol`, `durum`, `sure_ms` eksik/null** (Üye A): ana tabloda null kalır. T2'de `durum` null satırlar 5xx sayısına ve oran paydasına girmez; `yol` null satırlar "(bilinmiyor)" grubunda gösterilir, ilk 10'a alınmaz.
13. **Saat dilimi** (Üye B): T1'deki "günün saati" Europe/Istanbul (UTC+3) saatiyle sayılır; `tarih=` bölümü ham klasörler gibi UTC kalır.
14. **Z7 ikinci yazma** (Üye B): üretici `--toplu 214285 --gun 1 --ekle`. `--gun 1` yeni bir gün değil, `tarih=2026-12-08`'e ikinci bir dosya ekler ("geç gelen ek parti"). Yalnızca yeni dosya işlenip Delta'ya append edilir; T1/T2 sürüm 0 (14 gün, 3.000.000 satır) üzerindendir. Bundan sonra `s3://ham/log/` 3.214.285 satır içerir.
15. **Broadcast join açık, varsayılan eşik (10 MB)** (Üye B, Z5). T2 zinciri ortalama 4,271 s (açık) ↔ 4,694 s (kapalı); shuffle Exchange 3 ↔ 5; sonuç aynı. Ölçüm: `kanit/adim03-broadcast-olcum.txt`.
16. **Küçük dosya birleştirme: Delta OPTIMIZE** (Üye C). Z7 ek partisinin `tarih=2026-12-08`'e yazdığı 8 küçük dosya OPTIMIZE ile birleştirildi (9 → 1 dosya, `log_olay` v2). `VACUUM` çalıştırılmaz; eski sürümler okunabilir kalır.
17. **Z8 bölüm sayısı ve eşik** (2026-12-10, kullanıcı onayı): `web-loglari` 71 bölüm; 5xx uyarı eşiği %15. 71, tek bölümlü temizleme deneyinin üç tekrar ortalamasından yapılan doğrusal planlama tahminidir; tepe yükün karşılandığı gösterilmemiştir. Yerel Kafka tek broker ve RF=1 kullanır.
18. **Z8 pencere ve watermark** (2026-12-10, kullanıcı onayı): 5 dakika pencere, 1 dakika kayma, 10 dakika watermark; sonuçlar update ile geç veriye göre değişebilir. İki dakikalık watermark %5 geç veri deneyinde geçerli tekil kayıtların %2,38'ini kaçırdı; 10 dakikalık deneyde eksik görülmedi. Ayrıntı ve sınırlar `rapor-parcalari/adim-04.md` içindedir.
19. **Z8 bölüm anahtarı korunur** (2026-12-10, kullanıcı onayı): `ip+yol_norm` ve anahtar bazında bölüm içi sıralama korunur. 71 bölümde 20.038 mesajlık deneyde en dolu/ortalama 8,21 bulundu; sıcak bölüm riski ve tepe kapasitesinin doğrulanmadığı raporda belirtilir.
20. **Z6/Z9 servis modeli** (2026-12-10, kullanıcı onayı): Elasticsearch'te pencere bazlı hata oranı ve yol özetleri tutulur; olay düzeyinde arama bu kapsamda yoktur. Ham IP servis indeksine yazılmaz. Ayrıntı ve ölçümler `rapor-parcalari/adim-05.md` içindedir.

### Devir (Adım 3 sonu)
- Kalan adımlar (yönerge Adım 9, 11–18) başka bir üyenin bilgisayarında yapılacak. Devam raporu: `DEVAM.md`. Sıfırdan kurulum: `README.md` (kitin README'si `kit-README.md`).
- `AGENTS.md` bu dosyanın birebir kopyasıdır (başka yapay zekâ araçları için). Kurallar değişirse ikisi birlikte güncellenir.

## Teknik ve sunum sorumluluğu
- **Osman Oğuzhan Kırık:** Z1–Z5, Z7; toplu işleme, depolama ve atomiklik değerlendirmeleri.
- **Belkıs Nilay Yılmaz:** Z3, Z8; akış, Kafka, checkpoint, veri kaybı ve KVKK.
- **Zekiye Nur Kırat:** Z6, Z9; Elasticsearch, Kibana, dayanıklılık ve bağımsız temiz ortam testi.
- **Ortak:** Z0, Z10 bulguları, Z11 derlemesi, Z12, rapor ve sunum. Bu dağılım fiilî katkı kaydı veya nihai onay değildir.

## Kalıcı kurallar (her adımda uyulur)
1. Ölçülmeyen hiçbir sayı yazılmaz. Her ölçüm `kanit/olcumler.csv` dosyasına eklenir: tarih, adım, ne ölçüldü, koşul, tekrar no, değer, birim, makine. Bu bilgisayar için makine değeri `Mac-M2-16GB`; başka üyenin bilgisayarında alınan ölçümde o makinenin adı yazılır (kapsayıcıda `docker compose exec -e MAKINE=<ad> …`; `analiz/olcum.py` okur). Farklı makinelerin süreleri birbiriyle karşılaştırılmaz. Başarısız deney de olduğu gibi raporlanır.
2. Veri desenleri `uretici.py` kodundan çıkarılmaz, veriye sorgu atılarak bulunur. Koda yalnızca parametreleri anlamak için bakılabilir.
3. Her üretici komutunda `--grup B231210372` kullanılır.
4. `docker-compose.yml` içindeki JVM ayarları (`JAVA_TOOL_OPTIONS`, `ES_JAVA_OPTS`, `CLI_JAVA_OPTS`, `KAFKA_HEAP_OPTS`) silinmez. Bu dosyada değişiklik gerekirse önce sorulur.
5. `down -v`, veri ya da konu silme, GitHub'a gönderme gibi işlemlerden önce sorulur. Bu projeye ait olmayan konteynerlere dokunulmaz (yalnızca `bsm461-*`).
6. Ölçüm sırasında başka ağır iş çalıştırılmaz.
7. Önemli bir kararda (bölüm anahtarı, pencere, watermark gibi) seçenekler ve ölçümler kısaca gösterilir, karar o bileşenin sorumlusuna sorulur.
8. Gerçek üye adları ve numaraları kapak ve katkı beyanında kullanılabilir; geçmiş kanıt etiketleri korunur. Fiilî katkı ve nihai beyan onayları varsayılmaz.
9. Yalnızca istenen adım yapılır, sonra durulur. Adım sonunda yerel commit atılır.
10. Her adımın sonunda `rapor-parcalari/adim-NN.md` yazılır. Adım raporunun tamamı yalnızca bu dosyaya yazılır; terminale en fazla 8 satır özet verilir. Başlıklar: Yapılanlar / Sorumlu üye / Çalıştırılan komutlar / Ölçümler / Kararlar, gerekçeleri ve alternatifleri / Sorunlar / Eksik kalanlar / Hocanın sorabileceği 3 soru ve kısa cevapları.

## Klasör düzeni (yönerge Bölüm 7)
- `README.md`, `docker-compose.yml` (kitten; değişiklik README'de yazılır), `is/` Spark işleri, `analiz/` Python analiz betikleri, `kanit/` (ortam.png, senaryo.txt, spark-ui-*.png, explain-*.txt, olcumler.csv, kirilma-deneyi.*), `rapor-parcalari/` adım raporları.
- `uretici/` yalnızca kitin üreticisi değiştirilirse açılır.
- Büyük ham veri depoya konmaz; üretici komutu (`--grup B231210372`) yazılır.
