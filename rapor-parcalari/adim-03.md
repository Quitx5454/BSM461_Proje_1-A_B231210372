# Adım 03 — Toplu hat, performans kararı, tablo biçimi, kirli veri ve grafikler (yönerge Adım 8 ve 10; Z5, Z7, Z10)

Grup kodu B231210372 · Şablon 1 (log) · Tarih: 2026-12-09 · Makine: Mac-M2-16GB (Apple M2, 16 GiB, 8 çekirdek; Docker'a 7,75 GiB)
Kapsam: toplu hattın kararlara göre yazılması (temiz olay, karantina, T1, T2 Delta tabloları), explain yorumu, Spark UI, Z5 performans kararı (broadcast ↔ sort-merge), Z7 (ikinci yazma, geçmiş, zaman yolculuğu, atomik yazma deneyi), Z10 kirli veri tablosu, iki grafik, Z5 yazılı kısım.

Ölçüm düzeni Adım 2'deki gibi:
- Her süre ölçümünde önce 1 ısınma yapıldı (sayılmadı), ardından 3 tekrar alındı.
- Broadcast ölçümünde kiplerin sırası turdan tura döndürüldü (açık-kapalı, kapalı-açık, açık-kapalı).
- Ölçüm sırasında başka iş çalışmadı. Kapsayıcıların durumu ölçüm öncesinde kontrol edildi: Spark boştaydı, ES %0,84 CPU, Kafka %2,16 CPU.
- Spark: yerel kip, 8 çekirdek, `spark.driver.memory 1g`, `spark.sql.shuffle.partitions 8`, AQE açık.
- Bütün değerler `kanit/olcumler.csv` dosyasında, `adim-03` ile işaretli 130 satır.

## Yapılanlar

0. **Hazırlık.**
   - CLAUDE.md'ye kararlar 8–11 eklendi (Adım 3 başında onaylananlar).
   - Onaylı kararlarda üç boşluk vardı; sorumlulara soruldu ve kararlar 12–14 olarak CLAUDE.md'ye eklendi:
     - `yol`/`durum`/`sure_ms` null'ları (Üye A),
     - saat dilimi (Üye B),
     - Z7 ikinci yazma (Üye B).
   - Depo kökünde `.env` oluşturuldu: `openssl rand -hex 32`, izin 600, git'e girmez. Değer hiçbir yerde gösterilmedi.
1. **Toplu hat yazıldı.**
   - Kitin `is/toplu_is.py` dosyası **değiştirilmedi**. Proje hattı ondan türetilen `is/toplu_hat.py` dosyasıdır; ortak parçalar `is/hat_ortak.py` içinde, README'de belirtildi.
   - Zincir karar 9'daki sırayla kuruldu: kirli ayırma → tam kayıt tekrar ayıklama → `yol_norm` → `ip_bilgisi` ile LEFT JOIN → HMAC-SHA256 maskeleme (`ip_maskeli`, ham `ip` atılır) → toplulaştırma.
   - Dört Delta tablosu yazıldı, hepsi zstd:
     - `s3://tablolar/log_olay` (temiz olay, `tarih=` bölümlü, gün başına 1 dosya),
     - `log_karantina`,
     - `log_t1_saat`,
     - `log_t2_hata_yol`.
   - İskeletin en sık IP payı hatası düzeltildi (bkz. §1).
2. **Explain.**
   - T2 sorgusunun planı iki kipte kaydedildi: `kanit/explain-1.txt` (broadcast açık) ve `kanit/explain-2.txt` (kapalı).
   - Çalıştıktan sonraki AQE son planları `kanit/adim03-broadcast-son-planlar.txt` dosyasında. Yorum §2'de.
3. **Spark UI.**
   - Ana iş `--bekle` ile çalıştırıldı; arayüz açıkken kullanıcı iki görüntü aldı:
     - `kanit/spark-ui-1.png`: aşama listesi, süreye göre sıralı,
     - `kanit/spark-ui-2.png`: en uzun aşama olan stage 38'in "Summary Metrics" tablosu.
   - Görüntülerin içeriği kontrol edildi. Arayüz kapanmadan önce aynı veri REST API'den `kanit/adim03-spark-ui-asamalar.txt` dosyasına alındı.
4. **Z5 performans kararı.**
   - Broadcast join açık ↔ kapalı ölçüldü: her kipte 1 ısınma + 3 tur.
   - Karar Üye B'ye soruldu: **açık, varsayılan eşik**.
5. **Z7.**
   - Atomik yazma deneyi Delta ve çıplak Parquet ile 10 kez yapıldı: 2 biçim × 2 sinyal × 3 kesme anı (Parquet için 3, Delta için 2).
   - Ek parti üretildi ve temiz tabloya append edildi (v1).
   - `DESCRIBE HISTORY` ve `versionAsOf` sayımları kaydedildi.
6. **Z10.** Kirli veri tablosu çıkarıldı ve Adım 2 sayımlarıyla satır satır karşılaştırıldı; hepsi tutuyor (§5).
7. **Grafikler.**
   - G1 ve G2 `analiz/adim03_grafikler.py` ile çizildi: `kanit/g1-saatlik-trafik.png`, `kanit/g2-hata-yollari.png`.
   - Bulgu cümleleri CSV'den hesaplandı ve `kanit/adim03-grafik-bulgular.txt` dosyasına yazıldı.
8. **Güvenlik denetimi.**
   - Depodaki ve geçici klasördeki 180 dosyada anahtarın ne kendisi ne de 16 karakterlik herhangi bir parçası bulundu.
   - Anahtar spark kapsayıcısının ortam değişkenlerinde de yok; iş onu bağlı klasörden (`/kit/.env`) okuyor.

### 1. Toplu hat — `is/toplu_hat.py` (çıktı: `kanit/adim03-toplu-hat.txt`)

| Aşama | Satır | Not |
|---|---|---|
| Ham (`s3://ham/log/`, 14 dosya) | 3.000.000 | Şema elle verildi (Adım 2: çıkarım 2,131 s ↔ elle 1,010 s) |
| → karantina (`log_karantina` v0) | 1.690 (%0,0563) | `kusur=ip` 872, `kusur=yontem` 818; `olay_zamani` eksik ya da çevrilemeyen 0 |
| → temiz, ayıklamadan önce | 2.998.310 | |
| → tam kayıt tekrarı ayıklandı | −5.937 | |
| **Temiz olay (`log_olay` v0)** | **2.992.373** | 14 dosya, 14 `tarih=` bölümü, hepsi `.zstd.parquet`; 42.724.656 B |
| T2 (`log_t2_hata_yol`) | 223 satır | Toplam istek 2.992.373 = temiz olay (EVET) |
| T1 (`log_t1_saat`) | 24 satır | Toplam 2.992.373; her saatte 14 gün |

- **Temiz tablonun sütunları:** `olay_zamani` (timestamp), `yontem`, `yol`, `durum`, `bayt`, `sure_ms`, `ajan`, `yol_norm`, `ulke`, `kurum_turu`, `ip_maskeli`, `tarih` (UTC gün, bölüm), `gun_tr`, `saat_tr`.
  - Ham `ip` sütunu tabloda yok.
  - `ulke` ve `kurum_turu` hiç null değil: 2.000 IP'nin hepsi boyut tablosunda bulundu.
- **Karantina tablosu:** ham alanlar, `kusur` (hangi zorunlu alan yok), `kaynak_dosya` ve `ip_maskeli`. Karantinada da ham ip tutulmuyor; ip'si olan satırlar (`yontem` eksik olanlar) maskeli.
- **Maskeleme:**
  - Python UDF'i, anahtar kapanışta tutuluyor; planda ve Spark UI'da yalnızca UDF adı görünür.
  - HMAC belirlenimci olduğu için aynı ip her çalıştırmada aynı `ip_maskeli`'ye dönüşür. Z7 ek partisinin mevcut tabloyla birleşebilmesi bu sayede.
- **İskeletin pay hatası.** `toplu_is.py` dosyasının 6. bölümünde pay ile payda farklı kümelerden geliyordu:
  - `en_buyuk = sorgu.first()["count"]` son 3 günün en sık IP'sinin sayısı,
  - `toplam = tablo.count()` bütün tablonun satır sayısı.

  Adım 2'de bu yüzden **%6,0** yazdı (`kanit/adim02-toplu-is-iskelet.txt`, 81. satır). `toplu_hat.py` dosyasında pay ve payda aynı filtreden geliyor:

  | Küme | En sık `ip_maskeli` | Satır | Pay |
  |---|---|---|---|
  | Bütün tablo | 832.542 | 2.992.373 | **%27,82** |
  | Son 3 gün (`tarih >= 2026-12-06`) | 178.801 | 641.244 | **%27,88** |

  İskeletin %6,0'ı, son 3 günün sayısının iskelet tablosunun tamamına bölünmesine karşılık geliyor: yaklaşık 178.801 / 2.994.058 = %5,97. İskeletin kendi pay sayısı karantinaya giden satırları da içerdiği için biraz farklı olabilir. Bu oran gerçek payın yaklaşık 4,6'da biri. Tek bir IP trafiğin %28'ini üretiyor. Bu, Adım 2'de `ip` anahtarında ölçülen en dolu ÷ ortalama = 2,522 sonucuyla tutarlı.

### 2. Explain yorumu (Z5) — `kanit/explain-1.txt` ve `kanit/explain-2.txt`

Sorgu T2'nin bütün zinciridir: ham JSON → kirli ayırma → `dropDuplicates` (8 alan) → `yol_norm` → LEFT JOIN `ip_bilgisi` → `groupBy(yol_norm, ulke, kurum_turu)` → `orderBy`. Planlar iş çalışmadan önce alındı (AQE başlangıç planı). AQE'nin son planında Exchange sayıları aynı çıktı (`kanit/adim03-broadcast-son-planlar.txt`). Plan aşağıdan yukarı okunur (explain-1, broadcast açık):

```
Sort (17)                               ← sonucu sırala (hata_5xx azalan, sonra yol_norm, ulke, kurum_turu)
+- Exchange (16)                        ← shuffle: rangepartitioning(hata_5xx DESC, yol_norm, ulke, kurum_turu, 8)
   +- Project (15)
      +- HashAggregate (14)             ← her (yol_norm, ulke, kurum_turu) grubunun son sayıları
         +- Exchange (13)               ← shuffle: hashpartitioning(yol_norm, ulke, kurum_turu, 8)
            +- HashAggregate (12)       ← ön-sayım: partial_count(1), partial_count(durum), partial_sum(durum>=500)
               +- Project (11)
                  +- BroadcastHashJoin LeftOuter BuildRight (10)   ← join: ip_bilgisi her göreve kopyalanır
                     :- HashAggregate (6)        ← tekrar ayıklamanın son adımı; burada yol_norm hesaplanır
                     :  +- Exchange (5)          ← shuffle: hashpartitioning(8 alanın hepsi, 8)
                     :     +- HashAggregate (4)  ← ön-ayıklama: her görev kendi içindeki kopyaları atar
                     :        +- Project (3)     ← klasör adından gelen tarih sütunu atılır
                     :           +- Filter (2)   ← olay_zamani, ip, yontem null değil ve olay_zamani timestamp'e çevrilebiliyor
                     :              +- Scan json (1)
                     :                   PushedFilters: [IsNotNull(olay_zamani), IsNotNull(ip), IsNotNull(yontem)]
                     :                   ReadSchema: struct<olay_zamani:string,ip:string,yontem:string,yol:string,
                     :                               durum:bigint,bayt:bigint,sure_ms:double,ajan:string>
                     +- BroadcastExchange (9)    ← shuffle değil: küçük tablo sürücüde toplanıp her yürütücüye yayınlanır
                        +- Filter (8)            ← isnotnull(ip)
                           +- Scan csv (7)
                                PushedFilters: [IsNotNull(ip)]
                                ReadSchema: struct<ip:string,ulke:string,kurum_turu:string>
```

- **Exchange (5)** `dropDuplicates` yüzünden var. Karar 1 gereği bir kaydın kopyaları sekiz alanın hepsinde aynıdır. Kopyalar farklı dosyalarda (farklı görevlerde) olabilir; doğru ayıklama için aynı kaydın bütün kopyaları aynı göreve gelmelidir. Bu yüzden 8 alanın birlikte hash'ine göre dağıtılır.
  - Öncesindeki ön-ayıklama (4), MapReduce'taki combiner gibi her görevin kendi içindeki kopyaları ağa göndermeden atar.
  - Planın en pahalı shuffle'ı budur. Ana işte bu sınırda 161,2 MiB yazıldı (stage 35 → 38).
- **BroadcastExchange (9)** bir shuffle değil. 2.000 satırlık `ip_bilgisi` (S3'te 43.223 B, bellekte hash tablosu olarak 2,1 MiB) sürücüde toplanır ve her göreve bir kez gönderilir. Büyük taraf hiç taşınmaz.
- **Exchange (13)** `groupBy(yol_norm, ulke, kurum_turu)` yüzünden var. Aynı grubun satırları 8 görevin hepsine dağılmış durumda; son sayım için grubun hash'ine göre bir araya gelmeleri gerekir.
  - Ön-sayım (12) sayesinde ağdan ~3 milyon satır değil, yalnızca ara sayılar geçer. AQE istatistiği: 1,74 bin satır, 145,9 KiB.
- **Exchange (16)** `orderBy` yüzünden var. Küresel sıralama için anahtar aralıkları örneklenip her görev bir aralık alır (rangepartitioning). Burada yalnızca 223 satır taşıyor (20,5 KiB).
- **Aşağı itilen filtreler.**
  - JSON okuyucuya kirli ayırmanın null denetimleri itildi: `IsNotNull(olay_zamani)`, `IsNotNull(ip)` ve `IsNotNull(yontem)`.
  - `olay_zamani`'nın timestamp'e çevrilebilirlik denetimi bir `cast` içerdiği için itilemedi; Filter (2) bunu okumadan sonra uygular.
  - CSV tarafındaki `IsNotNull(ip)` filtresini biz yazmadık. Optimizer onu join koşulundan çıkardı: null ip hiçbir satırla eşleşemez.
  - JSON satır biçimi olduğu için aşağı itme okunan baytı azaltmaz (dosyanın tamamı okunur). Yalnızca satır nesnesine dönüştürülen satır sayısını azaltır. Parquet'te bu fark bayt düzeyinde olurdu (Adım 2, Z2).
- **ReadSchema.** Sekiz alanın hepsi okunuyor, oysa T2 yalnızca `ip`, `yol` ve `durum` kullanıyor. Neden, tam kayıt üzerinden tekrar ayıklamanın her alana ihtiyaç duyması.
  - Bu yüzden projection pushdown bu sorguda bir şey kazandırmıyor; karar 1'in bir bedeli.
  - Klasör adından gelen `tarih` taranıyor ama Project (3) onu atıyor; `tarih`, olay zamanından yeniden hesaplanıyor.
- **Join stratejisi.**
  - `BroadcastHashJoin LeftOuter BuildRight`: küçük taraf (`ip_bilgisi`) karma tabloya çevrilip yayınlanıyor.
  - Sol dış join'de yalnızca sağ taraf yayınlanabilir; sol taraftaki her olay korunmalıdır.
  - Spark bu stratejiyi kendisi seçti: tablonun tahmini boyutu varsayılan 10 MB eşiğinin altında.
- **Maskeleme planda yok.** T2 `ip_maskeli`'yi kullanmadığı için optimizer UDF'i plandan attı (sütun budama). Z5 ölçümündeki sürelere HMAC maliyeti dahil değil; o maliyet ana işin stage 38'inde (§3).

**explain-2 (broadcast kapalı, `spark.sql.autoBroadcastJoinThreshold=-1`) farkı:**
- Join `SortMergeJoin LeftOuter (13)` oluyor.
- Join için iki yeni shuffle geliyor:
  - **Exchange (7)** `hashpartitioning(ip, 8)`, büyük tarafta, tekrar ayıklamadan sonraki ~3 milyon satır (AQE istatistiği 174,4 MiB),
  - **Exchange (11)** `hashpartitioning(ip, 8)`, küçük tarafta.
- Her iki tarafa birer **Sort** (8, 12) ekleniyor.
- Shuffle Exchange sayısı **3 → 5** oluyor, BroadcastExchange 1 → 0.
- AQE çalışırken de broadcast'e dönmedi; son planda yine SortMergeJoin var. `spark.sql.adaptive.autoBroadcastJoinThreshold` aynı değeri (-1) devralıyor.

### 3. Spark UI (`kanit/spark-ui-1.png`, `kanit/spark-ui-2.png`, `kanit/adim03-spark-ui-asamalar.txt`)

Ana iş 147 iş ve 143 aşama çalıştırdı. Çoğu sayım ve kanıt sorgusu; hattın kendisi birkaç aşamadır. En uzun dört aşama:

| Aşama | Süre | Görev | Ne yapıyor | Görev süresi en az / medyan / en çok | En çok ÷ medyan |
|---|---|---|---|---|---|
| 38 | 6,8 s | 8 | Tekrar ayıklamanın son adımı + `yol_norm` + broadcast join + HMAC maskeleme + `repartition(tarih)` için shuffle yazımı (161,2 MiB oku, 188,5 MiB yaz) | 6,36 / 6,69 / 6,79 s | 1,014 |
| 3 | 5,8 s | 14 | Karantina yazımı (515 MiB JSON oku, 94 KiB yaz) | 0,51 / 1,70 / 5,71 s | 3,355 |
| 41 | 3,5 s | 6 | Delta yazımı, `tarih` başına 1 dosya (188,5 MiB oku, 40,7 MiB yaz) | 1,81 / 2,91 / 3,44 s | 1,182 |
| 35 | 3,4 s | 14 | Tarama + kirli ayırma + ön-ayıklama (515 MiB oku, 161,2 MiB shuffle yaz) | — | — |

- **Stage 38 dengeli.** Görev başına okunan kayıt 373.002–374.628; en uzun görev medyandan yalnızca %1,4 uzun. Sekiz alanın hash'i iyi dağılıyor.
  - Yine de aşama boyunca 588,7 MiB bellekte, 131,5 MiB diskte **spill** var. Neden `local[*]` kipinde 8 görevin tek 1 GiB'lık sürücü yığınını paylaşması.
  - Bu, kitin bilinçli sadeleştirmesinin bir sonucu (README §8); ölçümlerde sabit kaldı.
- **Stage 41.** AQE 14 `tarih` hash bölümünü 6 göreve birleştirdi; görev başına 1 ila 4 gün (213.739–854.994 kayıt). Her gün yine tek bir görevde, bu yüzden dosya sayısı 14'te kaldı.
- **Stage 3'teki yayılma.** Her görev aynı sayıda satır okudu (214.285), ama süreler 0,51 ile 5,71 s arasında değişti. Olası neden, karantina yolunda maskeleme UDF'i için ilk görev dalgasının Python işçisi başlatması. Bu **ölçülerek ayrıştırılmadı**.

### 4. Z5 performans kararı — broadcast ↔ sort-merge (`is/adim03_broadcast.py`, `kanit/adim03-broadcast-olcum.txt`)

Ölçülen, T2'nin bütün zinciridir (`collect()` ile uçtan uca, ham JSON'dan başlayarak). Veri iki kipte aynı: 3.000.000 ham satır.

| | Isınma | Tur 1 | Tur 2 | Tur 3 | **Ortalama** | En az | En çok | Shuffle Exchange | Shuffle yazılan | Aşama / görev |
|---|---|---|---|---|---|---|---|---|---|---|
| Açık (eşik 10 MB) | 7,364 | 4,223 | 4,411 | 4,179 | **4,271 s** | 4,179 | 4,411 | 3 (+1 Broadcast) | 169.088.428 B | 6 / 26 |
| Kapalı (eşik -1) | 6,250 | 4,890 | 4,681 | 4,511 | **4,694 s** | 4,511 | 4,890 | 5 | 191.667.701 B | 7 / 34 |

- **Fark.** Kapalı kip ortalama 0,423 s yavaş: açık kip %9,0 daha hızlı, kapalı/açık = 1,099. Aralıklar örtüşmüyor; açık kipin en yavaşı (4,411) kapalı kipin en hızlısından (4,511) hızlı.
- **Neden.** Kapalı kipte büyük taraf join için bir kez daha karıştırılıyor (22,6 MB, +%13,4 shuffle) ve iki taraf da sıralanıyor. Açık kipte bunların ikisi de yok.
- **Sonuç.** İki kipte sonuç birebir aynı (223 satır).
- **Sınırlılık.** En uzun görev iki kipte benzer (açık 1.524–1.731 ms, kapalı 1.635–1.720 ms). Kazanç görev başına değil, bir aşamanın ve 8 görevin ortadan kalkmasından geliyor.
- **Karar (Üye B): broadcast açık, varsayılan eşik** (karar 15). `ip_bilgisi` 10 MB'ı geçecek kadar büyürse Spark kendiliğinden sort-merge'e döner; açık `broadcast()` ipucu bu güvenliği kaldırırdı.

### 5. Z10 — kirli veri tablosu (Üye A)

| Kusur türü | Ham sayı | Oran (3.000.000'a) | Yapılan işlem | Ana tabloda kalan |
|---|---|---|---|---|
| `olay_zamani` eksik ya da null | 0 | %0 | karantina (kural; bu veride yok) | — |
| `olay_zamani` timestamp'e çevrilemiyor | 0 | %0 | karantina | — |
| `ip` eksik ya da null (430 eksik + 442 null) | 872 | %0,0291 | **karantina** | 0 |
| `yontem` eksik ya da null (444 + 374) | 818 | %0,0273 | **karantina** | 0 |
| `yol` eksik ya da null | 889 | %0,0296 | **null bırakıldı**; T2'de "(bilinmiyor)" grubu, ilk 10'a alınmaz | 885 |
| `durum` eksik ya da null | 928 | %0,0309 | **null bırakıldı**; 5xx sayısına ve oran paydasına girmez | 927 |
| `sure_ms` eksik ya da null | 876 | %0,0292 | **null bırakıldı** | 876 |
| `bayt` eksik ya da null | 875 | %0,0292 | **null bırakıldı**; toplamlarda sayılmaz | 871 |
| `ajan` eksik ya da null | 891 | %0,0297 | **null bırakıldı** | 890 |
| Boş metin ya da tip hatası | 0 | %0 | — | — |
| Tam kayıt tekrarı (fazladan kopya) | 5.942 | %0,1981 | **ayıklandı** (temiz tarafta 5.937); karantinadaki 5 kopya ayıklanmadı, karantina olduğu gibi saklanır | 0 |
| `(olay_zamani, ip, yol, yontem)` aynı, başka alanı farklı | 12 | — | dokunulmadı: ayrı olaylar (karar 1) | 12 |

**Adım 2 ile tutarlılık** (`kanit/adim02-kirli-veri.txt` ↔ `kanit/adim03-toplu-hat.txt`): bütün sayılar tutuyor.
- **Ham sayılar.** Alan alan ham sayılar iki adımda aynı. Adım 2 DuckDB ile, Adım 3 Spark ile elle verilen şemayla saydı; Spark'ta "eksik" ve "null" ikisi de null olarak okunur.
- **Karantina.** 1.690 = 872 + 818; her kirli satırda tek bir alan bozuk.
- **Tekrarlar.** Temizde ayıklanan 5.937 + karantinadaki 5 kopya = 5.942, Adım 2'deki tam kayıt tekrarıyla aynı.
- **Kirli ve tekrar eden 15 satır** (Adım 2):
  - 5'i karantinada (ip ya da yontem bozuk),
  - 10'u ana tabloda tekrar olarak ayıklandı. Ham → ana tablo null sayısındaki düşüşler tam bunu veriyor: yol 4 + bayt 4 + durum 1 + ajan 1 + sure_ms 0 = 10.
- **Benzersiz olay.** 2.992.373 (temiz) + 1.685 (karantinada benzersiz) = 2.994.058, Adım 2'deki "benzersiz olay (tam kayıt)" ile aynı.
- **5xx oranı.** T2'nin genel oranı 200.150 / 2.991.446 = %6,691 (`durum` bilinen istekler). Adım 2'deki %6,69 ile aynı.

### 6. T2 ayrıntısı ve ham yol düzeyinde aykırılık

- **`yol_norm` düzeyinde 5xx oranları dar bir bantta.** 13 yolun hepsi %6,585 ile %6,772 arasında. `/urun/{id}` 77.141 hata ile birinci, ama bunun nedeni trafiğin %38,5'ini taşıması.
- **Kırılımlarda da fark yok.**
  - Ülkeler: TR %6,692, DE %6,703, US %6,690, NL %6,623.
  - Kurum türleri: veri-merkezi %6,696, ev %6,698, mobil %6,617, kurumsal %6,702.
  - Bu kırılımlarda hataya özgü bir kaynak görünmüyor.
- **Ham yol düzeyinde aykırı tek yol yok** (karar 2'nin istediği denetim).
  - Ham yolu birden çok olan iki gruptaki (`/urun/{id}`, `/api/stok/{id}`) 1.000 ham yolun her biri, grubunun 5xx oranına göre beklenenle karşılaştırıldı: z = (gözlenen − beklenen) / √(beklenen·(1−p)).
  - En büyük z +3,67 (`/api/stok/375`: 322 istekte 38 hata, beklenen 21,6), en küçük −2,77.
  - Ortalama `sure_ms`'te en büyük z +3,89 (`/api/stok/280`: 60,3 ms, grup 48,8 ms).
  - 1.000 karşılaştırmada %5 düzeyinde Bonferroni sınırı |z| > 4,06; hiçbir ham yol bu sınırı geçmiyor. Yani `{id}` normalleştirmesi aykırı bir ürün ya da stok yolunu gizlemiyor.
- **Akış adımı için not: hata patlamaları.** Saat kovası düzeyinde 5xx oranı bazı saatlerde %24,5–24,9'a çıkıyor, genel oran %6,7. En yüksek beş kova:
  - 2026-12-02 05:00 (%24,88),
  - 2026-12-03 11:00 (%24,76),
  - 2026-11-26 03:00 (%24,76),
  - 2026-12-05 21:00 (%24,75),
  - 2026-12-04 11:00 (%24,48).

  Bu desen veriye atılan sorguyla bulundu ve akış sorusu 1'in (5xx eşiği) eşik seçiminde kullanılacak.
- **En yavaş yol** (akış sorusu 2 için toplu taban): `/api/arama` ortalama 185,1 ms, p95 515,7 ms. İkinci sırada `/hesabim` (131,1 ms; p95 362,9 ms). Öteki yolların ortalaması ~49 ms.

### 7. Grafikler (Z10, Üye A) — `analiz/adim03_grafikler.py`

Grafikler Delta T1/T2'den dışa aktarılan `kanit/adim03-t1.csv` ve `adim03-t2.csv` dosyalarıyla `araclar` kapsayıcısında matplotlib ile çizildi. Tek seri, tek eksen; seri rengi renk doğrulayıcısından geçti. Tablo görünümü yerine aynı verinin CSV'si kanıtta duruyor.

**G1 · Günün saatine göre trafik** (`kanit/g1-saatlik-trafik.png`; çubuk 14 günün ortalaması, çizgi en az ile en çok gün)
> Trafik TR saatiyle 19:00'da en yüksek (saatte ortalama 17.043 istek), 03:00'te en düşük (1.311); tepe/dip oranı 13,0 kat. 17:00–21:59 arasındaki beş saatin günlük trafikteki payı %35,6. Desen günden güne neredeyse aynı: her saatte en az ve en çok gün arasındaki farkın o saatin ortalamasına oranı en fazla %9,3.

**G2 · En çok 5xx hatası üreten 10 yol** (`kanit/g2-hata-yollari.png`; etiket: 5xx sayısı · 5xx oranı)
> `/urun/{id}` yolu 77.141 5xx ile ikinci sıradaki `/hesabim` yolunun 7,4 katı hata üretiyor. Ama 5xx oranı (%6,70) ilk 10'un oran bandının (%6,66–%6,77) içinde: sıralamayı hata eğilimi değil trafik payı belirliyor (`/urun/{id}` yolunun istek payı %38,5). 2.–10. sıradakilerin 5xx sayıları arasındaki en büyük fark 185 (2. sıranın sayısına oranı %1,8); bu sıra küçük değişikliklerle yer değiştirebilir.

G2'nin bu son cümlesi Adım 2'deki gözlemle uyumlu: orada tekrar ayıklaması 5.–7. sıraların yerini değiştirmişti. "(bilinmiyor)" grubu (885 istek, 58 5xx) sıralamaya alınmadı.

### 8. Z7 — tablo biçimi

#### 8a. Atomik yazma deneyi (`is/adim03_atomik.py`, `analiz/adim03_atomik_kes.py`, `kanit/delta-atomik-*.txt`)

**Düzen:**
- Önce 3.000.000 satırlık sağlam bir sürüm (`surum=0`) yazıldı.
- Ardından aynı veri `surum=1` olarak `mode("overwrite")` ile yazılmaya başlandı: `partitionBy("tarih")`, zstd.
- Yazma şu üç anda kesildi:
  - **erken:** yazma başladıktan 2,7 s sonra,
  - **görev ortası:** S3'te ilk yeni veri dosyası, yani bitmiş bir görev çıktısı görününce,
  - **commit ortası:** yalnız Parquet için; `_temporary` dışında, son yerinde ilk yeni dosya görününce.
- Her anda iki sinyal denendi:
  - **SIGINT:** Ctrl+C'ye eşdeğer,
  - **SIGKILL:** çökme ya da güç kesilmesi.
- Sinyal spark kapsayıcısındaki JVM'e ve Python sürücüsüne gitti.
- Dosya tetikleri gözcü ve bekçi ile yapıldı:
  - gözcü: `araclar` kapsayıcısında S3'ü ~50 ms arayla listeler,
  - bekçi: `spark` kapsayıcısında, bağlı klasöre bırakılan tetik dosyasını 10 ms arayla bekler.
- Her deney ayrı klasöre yazdı; hiçbir şey silinmedi.
- Committer `S3ACommitterFactory` ile FileOutputCommitter, `algorithm.version=1`.

| Biçim | Sinyal | Kesme anı | Kesmeden sonra okuyucu ne görüyor | Klasörde ne kaldı |
|---|---|---|---|---|
| Delta | INT | erken | **3.000.000 satır, hepsi `surum=0`; hata yok** | 14 dosya, hepsi v0'ın |
| Delta | KILL | erken | **3.000.000, `surum=0`** | 14 dosya |
| Delta | INT | görev ortası (+8 s) | **3.000.000, `surum=0`** | 22 dosya: tablo 14'üne başvuruyor, **8 yetim** |
| Delta | KILL | görev ortası (+8 s) | **3.000.000, `surum=0`** | 22 dosya: 14 başvurulan, **8 yetim** |
| Parquet | INT | erken | **Hata:** `UNABLE_TO_INFER_SCHEMA`; şema elle verilince **0 satır** | 0 dosya: eski 14 dosya silinmiş |
| Parquet | KILL | erken | Aynı: hata ya da 0 satır | 0 |
| Parquet | INT | görev ortası (+4 s) | Hata ya da 0 satır | 0: Spark iptalde `_temporary`'yi temizledi |
| Parquet | KILL | görev ortası (+5 s) | Hata ya da 0 satır | `_temporary` altında **12 yarım iş dosyası** |
| Parquet | INT | commit ortası (+7 s) | **642.855 satır, hepsi `surum=1`, hata YOK** | 3 son dosya + `_temporary` altında 11; `_SUCCESS` yok |
| Parquet | KILL | commit ortası (+8 s) | **642.855 satır, hepsi `surum=1`, hata YOK** | 3 + 11; `_SUCCESS` yok |

- **Delta.** Hiçbir kesmede son sağlam sürüm bozulmadı; `DESCRIBE HISTORY` yalnızca v0'ı gösteriyor.
  - Neden: Delta görevleri dosyalarını doğrudan tablo klasörüne yazar, ama okuyucu klasörü listelemez; `_delta_log`'daki son JSON'un saydığı dosyaları okur.
  - Yeni sürüm yalnızca `00000000000000000001.json` tek bir PUT ile yazılırsa var olur. Bu PUT olmadan kesilen yazmanın dosyaları (8 yetim, okuyucuya görünmez) yalnızca depolama maliyetidir; `VACUUM` ile silinir.
- **Çıplak Parquet.** Overwrite eski veriyi işin **başında** siler. Yazma yarıda kalırsa, kesildiği ana göre üç sonuçtan biri olur:
  - **erken:** veri kaybı; okuyucu hata ya da 0 satır görür,
  - **görev ortası:** yine veri kaybı, üstüne çökmede `_temporary` çöpü kalır,
  - **commit ortası:** en kötü sonuç. S3'te atomik yeniden adlandırma olmadığı için iş commit'i dosyaları **tek tek** kopyalar. Okuyucu hiçbir hata almadan yeni sürümün 14 gününden yalnızca 3'ünü (642.855 satır, %21,4) görür.
  - Kesme sinyali bunu değiştirmiyor: SIGINT'te de commit ortasındaki kopyalama yarım kaldı.
- **Tablo biçimi olmasaydı yaşayacağımız hata.** Gece çalışan toplu iş commit sırasında düşerse T1 ve T2 sessizce 3 günlük veriyle hesaplanır:
  - G1'deki saatlik ortalamalar 14 güne değil 3 güne dayanır,
  - G2'nin 5xx sayıları beşte bire iner,
  - hiçbir okuyucu hata almaz; `_SUCCESS` işaretine Spark okuyucusu bakmıyor.

  Görev ortasında düşerse tablo boş görünür ve önceki gün de kaybolmuş olur. Delta'da her iki durumda da okuyucu önceki sürümü bütün olarak görür.

#### 8b. İkinci yazma — ek parti (karar 14; `kanit/adim03-uretici-ekle.txt`, `kanit/adim03-z7-ekle.txt`)

- **Üretici komutu:** `--toplu 214285 --gun 1 --ekle`, 2,82 s sürdü.
  - `tarih=2026-12-08/` altına ikinci bir dosya yazdı: `parca-543f4584.jsonl`, 214.285 olay, üreticinin bildirimine göre içinde 407 tekrar.
  - `--ekle` olmadan üretici eski veriyi siler; bu yüzden bayrak şart.
  - Üretici `ip_bilgisi.csv` dosyasını da yeniden yazdı, ama ETag önce ve sonra aynı (`99dd0f4d…`, 43.223 B): içerik değişmedi.
- **`is/adim03_z7_ekle.py`:**
  - Yalnızca sürüm 0'ın commit zamanından sonra değişen ham dosyayı (tek dosya) işledi.
  - Aynı zinciri uyguladı ve iki tabloya `append` etti; `userMetadata` alanına dosya adını yazdı.
  - İkinci kez çalıştırılırsa bu alana bakıp hiçbir şey yazmıyor.
- **Sayılar:** 214.285 ham → 126 karantina → 214.159 → parti içinde 407 tekrar ayıklandı → 213.752.
  - 407, üreticinin bildirdiği tekrar sayısıyla aynı.
  - Bu 213.752 satırdan tabloda tam kayıt olarak zaten bulunan (null-güvenli anti join): **0**. Aynı tohumla üretilen ek parti mevcut kayıtları tekrarlamıyor.

```
DESCRIBE HISTORY delta.`s3a://tablolar/log_olay`
  v0 2026-12-09 12:56:14 WRITE  mode=Overwrite numFiles=14 numOutputRows=2992373 numOutputBytes=42724656
  v1 2026-12-09 13:04:10 WRITE  mode=Append    numFiles=8  numOutputRows=213752  numOutputBytes=4010067  userMetadata=Z7 ek parti …/parca-543f4584.jsonl
DESCRIBE HISTORY delta.`s3a://tablolar/log_karantina`
  v0 2026-12-09 12:55:53 WRITE  mode=Overwrite numFiles=14 numOutputRows=1690
  v1 2026-12-09 13:04:02 WRITE  mode=Append    numFiles=8  numOutputRows=126

versionAsOf 0: 2.992.373 satır · tarih=2026-12-08: 213.788 · veri dosyası 14
versionAsOf 1: 3.206.125 satır · tarih=2026-12-08: 427.540 · veri dosyası 22
güncel (sürüm belirtmeden): 3.206.125
```

`versionAsOf 0` ile T1 ve T2'nin üzerinde hesaplandığı tablo, ek parti geldikten sonra da birebir okunabiliyor. Raporun sayıları bu yüzden yeniden üretilebilir.

#### 8c. Küçük dosyaların birleştirilmesi — OPTIMIZE (Üye C onayı, karar 16; `is/adim03_optimize.py`, `kanit/adim03-optimize.txt`)

Ek parti `tarih=2026-12-08` bölümüne 8 küçük dosya yazmıştı (Sorunlar 2). Bölüm Delta `OPTIMIZE ... WHERE tarih = '2026-12-08'` ile birleştirildi:

| | `tarih=2026-12-08` dosya | Bölüm satırı | Bütün tablo dosya | Bütün tablo satırı |
|---|---|---|---|---|
| Önce (v1) | 9 (7.066.158 B) | 427.540 | 22 | 3.206.125 |
| Sonra (**v2**, `OPTIMIZE`) | **1** (6.083.418 B) | 427.540 | 14 | 3.206.125 |

- `numFilesRemoved=9`, `numFilesAdded=1`; satır sayısı değişmedi, boyut %13,9 küçüldü.
- OPTIMIZE yeni bir sürüm yazar ve eski dosyaları silmez (`VACUUM` çalıştırılmadı). `versionAsOf 0` (2.992.373 satır), `1` (9 dosya) ve `2` (1 dosya) üçü de okunabiliyor.
- Karar 6'daki "gün başına tek dosya" düzeni yeniden sağlandı.

### 9. Z5 yazılı kısım — işin map / shuffle / reduce yapısı

Ana işin (`toplu_hat.py`, temiz tablo yazımı) Spark UI'daki aşamalarla eşlemesi:

| Evre | Aşama | Ne olur | Shuffle |
|---|---|---|---|
| **map** | stage 35 (14 görev, dosya başına 1) | JSON tarama (515 MiB), kirli ayırma, her görevde ön-ayıklama | → **shuffle 1:** 8 alanın hash'i, 161,2 MiB |
| **reduce 1 + map 2** | stage 38 (8 görev) | Son ayıklama, `yol_norm`, broadcast join (yayın, shuffle değil), HMAC maskeleme | → **shuffle 2:** `repartition(tarih)`, 188,5 MiB |
| **reduce 2** | stage 41 (6 görev) | `tarih` başına bir Delta dosyası yazımı (40,7 MiB) | — |
| T1/T2 map | Delta'dan ya da ham zincirden tarama | `groupBy` ön-sayımı | → **shuffle 3:** grup anahtarı, ~146 KiB |
| T1/T2 reduce | | Son sayım, `orderBy` (223 satır için aralık shuffle'ı) | |

**Shuffle'lar ve hangisinin kaçınılmaz olduğu:**
- **Shuffle 1, tekrar ayıklama: doğruluk için kaçınılmaz.**
  - Bu veride kopyaların hepsi aynı dosyada, hemen bir önceki satırda (Adım 2: 5.942'nin 5.942'si). Bu yüzden ön-ayıklama (combiner) aslında hepsini shuffle'dan önce atıyor.
  - Ama Spark bunu bilemez, biz de varsayamayız. Kafka'dan yeniden gönderilen bir olay ya da Z7'deki gibi geç gelen bir parti, kopyayı başka bir dosyaya ve göreve düşürür.
  - Aynı kaydın bütün kopyaları ancak hash'e göre aynı göreve toplanırsa doğru ayıklanır. En pahalı shuffle budur (161,2 MiB).
- **Shuffle 3, groupBy: kaçınılmaz ama ucuz.** Bir grup anahtarının satırları bütün dosyalara dağılmış durumda; son sayım için bir araya gelmeleri gerekir. Combiner sayesinde ağdan ~3 milyon satır yerine ~1,7 bin ara sonuç geçiyor (145,9 KiB).
- **Join shuffle'ı: kaçınılabilir ve kaçınıldı.** Küçük boyut tablosu yayınlanınca büyük tarafın `ip`'ye göre karıştırılması gerekmiyor (§4: −22,6 MB shuffle, −1 aşama, −%9 süre).
- **Shuffle 2, `repartition(tarih)`: doğruluk için değil, dosya düzeni için.** Adım 2'nin kararı 6 gereği gün başına tek dosya yazılıyor. Bunun bedeli 188,5 MiB shuffle; vazgeçilirse bedeli 112 küçük dosya olur (Adım 2, Z4: sorgu 0,221 ↔ 0,409 s).
- **`orderBy` shuffle'ı ihmal edilebilir** (223 satır, 20,5 KiB). Sürücüde sıralamak da mümkündü.

## Sorumlu üye

- **Üye B:**
  - Z5: toplu hat, explain yorumu, Spark UI, broadcast ölçümü ve kararı (karar 15),
  - Z7: atomik yazma deneyi, ek parti, geçmiş ve zaman yolculuğu,
  - saat dilimi kararı (karar 13) ve Z7 ikinci yazma kararı (karar 14).
- **Üye A:** Z10 (kirli veri tablosu, `yol`/`durum`/`sure_ms` kararı (karar 12), G1 ve G2).
- **Ortak:** hattın zinciri ve maskeleme. Kararlar 8–11, adımın başında üç üyenin onayıyla alındı.

## Çalıştırılan komutlar

```
# hazırlık (değer ekrana yazılmadı)
(umask 077; printf 'IP_MASKE_ANAHTARI=%s\n' "$(openssl rand -hex 32)" > .env)

# Z5 performans kararı (ana işten önce, veri tam 3.000.000 satırken)
docker compose exec -T spark spark-submit is/adim03_broadcast.py | tee kanit/adim03-broadcast-olcum.txt

# Z7 atomik yazma deneyi (ana makinede; her biri 2 biçim × 2 sinyal)
python3 analiz/adim03_atomik_kes.py erken --gecikme 2.5
python3 analiz/adim03_atomik_kes.py gorev
python3 analiz/adim03_atomik_kes.py commit

# ana iş, Spark UI açık bekler; devam: docker compose exec spark touch /tmp/spark_ui_devam
docker compose exec -T spark spark-submit is/toplu_hat.py --bekle > kanit/adim03-toplu-hat.txt

# grafikler
docker compose exec araclar pip install matplotlib==3.11.2
docker compose exec -T araclar python analiz/adim03_grafikler.py

# Z7 ikinci yazma
docker compose exec -T araclar python araclar/uretici.py --grup B231210372 --sablon log --toplu 214285 --gun 1 --ekle
docker compose exec -T spark spark-submit is/adim03_z7_ekle.py | tee kanit/adim03-z7-ekle.txt

# küçük dosyaların birleştirilmesi (Üye C onayından sonra)
docker compose exec -T spark spark-submit is/adim03_optimize.py | tee kanit/adim03-optimize.txt
```

İlk erken kesme çalıştırmasının kanıt dosyaları, betiğe `erken|gorev|commit` tetikleri eklendikten sonra `-erken` sonekiyle yeniden adlandırıldı; içerikleri aynı. Ölçüm betikleri:
- `is/hat_ortak.py`, `is/toplu_hat.py`, `is/adim03_broadcast.py`, `is/adim03_atomik.py`, `is/adim03_z7_ekle.py`,
- `analiz/adim03_atomik_kes.py`, `analiz/adim03_grafikler.py`.

## Ölçümler

| Ne | Değer | Kanıt |
|---|---|---|
| Ham satır / karantina / ayıklanan tekrar / temiz olay | 3.000.000 / 1.690 / 5.937 / 2.992.373 | `adim03-toplu-hat.txt` |
| Temiz tablo (v0) | 14 dosya, 42.724.656 B (olay başına 14,3 B, zstd) | `adim03-z7-ekle.txt` |
| En sık IP payı (düzeltilmiş) | %27,82 bütün tablo · %27,88 son 3 gün (iskelet: %6,0) | `adim03-toplu-hat.txt` |
| T2 sorgusu, broadcast açık | ort 4,271 s (4,179–4,411); 3 shuffle Exchange; 169,1 MB shuffle | `adim03-broadcast-olcum.txt` |
| T2 sorgusu, broadcast kapalı | ort 4,694 s (4,511–4,890); 5 shuffle Exchange; 191,7 MB shuffle | aynı |
| En uzun aşama (stage 38) | 6,8 s; görev 6,36–6,79 s; en çok ÷ medyan 1,014; spill 588,7 MiB bellek / 131,5 MiB disk | `spark-ui-2.png`, `adim03-spark-ui-asamalar.txt` |
| Ham yol aykırılığı | z_5xx en büyük +3,67, z_süre en büyük +3,89 (1.000 ham yol; Bonferroni sınırı 4,06) | `adim03-toplu-hat.txt` |
| Atomik deney, Delta | 4/4 kesmede 3.000.000 satır `surum=0`; görev ortasında 8 yetim dosya | `delta-atomik-delta-*.txt` |
| Atomik deney, Parquet | erken ve görev ortası: hata ya da 0 satır (veri kaybı); commit ortası: hatasız 642.855 satır (%21,4) | `delta-atomik-parquet-*.txt` |
| Ek parti | 214.285 → 126 karantina, 407 tekrar, 0 çakışma → 213.752 eklendi | `adim03-z7-ekle.txt` |
| versionAsOf 0 / 1 | 2.992.373 / 3.206.125 satır | aynı |
| OPTIMIZE (`tarih=2026-12-08`) | 9 → 1 dosya; 7.066.158 → 6.083.418 B; satır 427.540 (değişmedi); yeni sürüm v2 | `adim03-optimize.txt` |
| G1 | tepe 19:00 17.043/saat, dip 03:00 1.311/saat (13,0×); 17–22 payı %35,6 | `adim03-grafik-bulgular.txt` |
| G2 | `/urun/{id}` 77.141 5xx (%6,70); ilk 10 oran bandı %6,66–%6,77 | aynı |

## Kararlar, gerekçeleri ve alternatifleri

12. **`yol`, `durum`, `sure_ms` null'ları ana tabloda null kalır** (Üye A).
    - Gerekçe: hiçbir istek kaybolmaz ve T1 tam kalır. T2'de `durum` null satırlar orana girmez, `yol` null satırlar "(bilinmiyor)" grubuna gider.
    - Alternatifler: yol ve durumu karantinaya almak (T1'den 1.817 satır düşerdi) ya da üçünü birden karantinaya almak (2.693 satır).
13. **Günün saati TR (Europe/Istanbul), `tarih=` bölümü UTC** (Üye B).
    - Gerekçe: IP'lerin 1.841 / 2.000'i TR; bölümler ham klasörlerle aynı kalır.
    - Alternatifler: her şey UTC (tepe saatler 3 saat kaymış görünür) ya da her şey TR (ham ve temiz arasında gün sınırı kayar).
14. **Z7 ikinci yazma: üretici `--ekle --gun 1`** (Üye B).
    - Gerekçe: gerçek bir "geç gelen ek parti" senaryosu olur ve ham veri değişmez.
    - Alternatif: karantinadan düzeltme. Reddedildi: eksik ip ya da yöntem veriden doğrulanabilir biçimde doldurulamaz; Adım 1'de `/static/app.js`'e POST bile görüldü.
15. **Broadcast join açık, varsayılan 10 MB eşiği** (Üye B, Z5).
    - Gerekçe: ölçülen %9 hız, 2 shuffle eksik ve aynı sonuç (§4).
    - Alternatifler:
      - kapalı: her zaman sort-merge; tek avantajı sürücü belleğinin boyut tablosunun büyümesinden etkilenmemesi,
      - açık `broadcast()` ipucu: eşik güvenliğini kaldırır.
16. **Ek partinin küçük dosyaları OPTIMIZE ile birleştirilir** (Üye C, karar 6'nın sorumlusu). Gerekçe: karar 6'daki gün başına tek dosya düzeni. Alternatif: tabloyu v0'a döndürüp (`RESTORE`) ek partiyi `repartition("tarih")` ile yeniden eklemek; geçmişte bir geri alma ve bir yeniden yazma daha bırakırdı, OPTIMIZE ise satırlara dokunmadan yalnızca dosyaları birleştirir.
- **Uygulama kararları (sorumlu onayı gerekmeyen):**
  - Karantina tablosu ayıklanmaz: kanıt olarak olduğu gibi saklanır.
  - Ek parti tam kayıt anti join ile eklenir; aynı dosyanın ikinci kez eklenmesi `userMetadata` ile engellenir.
  - Atomik deney sabit gecikme yerine dosya görünmesiyle tetiklenir: sonuç zamanlamaya bağlı kalmaz.

## Sorunlar

1. **Erken kesme "yarım dosya" sorusunu yanıtlamadı.** 2,7 s'deki kesmede S3A henüz hiçbir dosyayı kapatmamıştı; dosya kapanışta yüklenir. Delta'da da Parquet'te de yeni dosya yoktu. Sabit gecikmeyi ayarlamak yerine S3'te dosya görünmesiyle tetiklenen iki kesme anı eklendi; asıl bulgular (yetim dosya, `_temporary` çöpü, sessiz yarım okuma) o deneylerden geldi.
2. **Ek parti 8 küçük dosya yazdı.** `adim03_z7_ekle.py` ilk (ve tek) çalıştırmada `repartition("tarih")` olmadan append etti; `tarih=2026-12-08` bölümüne 8 küçük dosya yazıldı (`numFiles=8`, karar 6'ya aykırı). Satır içeriği doğru. Betik düzeltildi (yorumla işaretli), v1 geri alınmadı. Üye C'nin onayıyla bölüm OPTIMIZE ile 9 dosyadan 1'e birleştirildi (v2, §8c).
3. **Stage 38 ve 41'de spill.** 588,7 ve 496,0 MiB bellek, 131,5 ve 123,6 MiB disk. Neden kitin 1 GiB sürücü belleği ve yerel kip. Adım 2'deki `MemoryManager: Total allocation exceeds 95%` uyarılarıyla aynı kaynaktan geliyor.
4. **Stage 3'te görev süresi yayılması** (0,51–5,71 s, aynı satır sayısı). Python işçisi başlatma açıklaması bir varsayım, ölçülmedi.
5. **SIGINT'te py4j hata izleri.** PySpark'ın sinyal işleyicisi `cancelAllJobs()`'u çağırırken JVM de kapanıyor (`reentrant call` ve `Py4JNetworkError`). Zararsız, çıkış kodu 130. Kanıt dosyalarında olduğu gibi duruyor.
6. **Z5 süresine HMAC dahil değil.** T2 `ip_maskeli`'yi kullanmadığı için UDF plandan budandı (§2). Maskelemenin kendi maliyeti ayrıca ölçülmedi; stage 38'in 6,8 s'sinin ne kadarı olduğu bilinmiyor.
7. **matplotlib kitte yok.** Çalışan `araclar` kapsayıcısına kuruldu. Kapsayıcı yeniden oluşturulursa kurulum tekrarlanmalı (README'de yazılı).

## Eksik kalanlar

- **Deney klasörleri S3'te duruyor.** `s3://tablolar/deney/` 80 nesne, 209,4 MB; `s3://islenmis/deney/atomik*` 40 nesne, 116,3 MB. Kanıt dosyaları depoda; silmek için onay gerekiyor. Delta'daki 8 + 8 yetim dosya için `VACUUM` çalıştırılmadı.
- **Maskeleme UDF'inin maliyeti** ayrıca ölçülmedi. Python UDF ↔ yerleşik `sha2`/`hmac` alternatifi Z5 için ikinci bir aday olabilir; ama "tek karar" kuralı gereği yapılmadı.
- **Ders slaytı.** H1 eşikleri hâlâ "ders slaytıyla karşılaştırılacak".
- **Akış hattı yok.** Akış soruları (5xx eşiği, en yavaş yol) bu adımın konusu değil. §6'daki saat kovası patlamaları ve `/api/arama` ölçümleri oraya taşınacak.
- **Üye adları** kapak ve katkı beyanına en sonda eklenecek.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **"Delta yarım kalan yazmada neden bozulmuyor? Klasörde fazladan 8 dosya var, okuyucu onları neden görmüyor?"**
   - Delta okuyucusu klasörü listelemez; `_delta_log`'daki son commit JSON'unun başvurduğu dosyaları okur. Yeni sürüm, tek bir log dosyasının yazılmasıyla atomik olarak var olur.
   - Kesilen yazmanın dosyaları hiçbir commit'te geçmediği için yetimdir. Ölçtük: kesmeden sonra klasörde 22, tabloda 14 dosya; okunan 3.000.000 satırın hepsi eski sürüm. Yetim dosyalar `VACUUM` ile temizlenir.
   - Çıplak Parquet'te aynı kesme ya veriyi yok etti (hata ya da 0 satır) ya da hatasız biçimde %21,4'ünü gösterdi.
2. **"Broadcast join'i neden açık bıraktınız; boyut tablosu büyürse ne olur?"**
   - Ölçtük: açıkken 4,271 s, kapalıyken 4,694 s, sonuç aynı. Kapalıyken büyük taraf `ip`'ye göre bir kez daha karıştırılıyor (2 shuffle, 2 sıralama, +22,6 MB).
   - `ip_bilgisi` diskte 43 KB, bellekte 2,1 MiB; eşik 10 MB. Eşiği koruyarak açık bıraktık: tablo büyürse Spark kendiliğinden sort-merge'e döner.
   - Açık `broadcast()` ipucu bu güvenliği kaldırır ve sürücü belleğini riske atardı. 1 GiB'lık sürücüde zaten spill görüyoruz.
3. **"Kopyalar zaten yan yana; tekrar ayıklama için shuffle gerçekten gerekli mi?"**
   - Bu veride 5.942 kopyanın hepsi bir önceki satırda. Combiner (ön-ayıklama) onları shuffle'dan önce atıyor; Spark bunu bilmediği için yine de 161 MiB karıştırıyor.
   - Ama bu, üreticinin bugünkü davranışı, bir garanti değil. Z7'deki geç gelen parti ya da Kafka'nın yeniden gönderimi kopyayı başka bir dosyaya düşürür.
   - Doğruluğu dosya yerleşimine bağlamamak için bütün kopyaların hash'e göre aynı göreve gelmesi gerekir. Bu shuffle'dan yalnızca tekrarları kaynağında önleyerek (idempotent üretici, olay kimliği) kurtulabiliriz; verimizde olay kimliği yok (karar 1).
