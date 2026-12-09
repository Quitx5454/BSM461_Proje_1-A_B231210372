# Mimari — Z0 taslağı (yönerge Adım 5; son hâli Adım 15'te)

Grup kodu B231210372 · Şablon 1 (web sunucu log analizi) · Taslak tarihi 2026-12-09 (Adım 2)
Sorumlu: **Ortak** (üç üyenin onayı bekleniyor; bkz. "Onay")

"?" = henüz işlenmemiş ya da ölçülmemiş; ilgili adımda doldurulacak. Sürümler canlı sistemden okundu
(`docker-compose.yml`, `spark-defaults.conf`, `/opt/ivy/jars`, `pip list`, `confluent_kafka.libversion()`).

## 1. Omurga şeması (bizim sistemimiz)

```mermaid
flowchart LR
  K["Olay kaynağı<br/>e-ticaret web sunucuları<br/>(kitte: araclar/uretici.py, Python 3.12.16)"]
  T["Toplama<br/>confluent-kafka 2.6.1 / librdkafka 2.6.1 üretici<br/>acks=all · idempotent<br/>(kitte üreticinin içinde)"]
  Q["Günlük / Kuyruk<br/>Apache Kafka 4.0.0 (KRaft)<br/>konu web-loglari · anahtar ip → karar ip+yol_norm<br/>bölüm sayısı ? (Z8)"]
  A["Akış işleme<br/>Spark 3.5.3 Structured Streaming<br/>(spark-sql-kafka 3.5.3, kafka-clients 3.4.1)<br/>pencere ? · watermark ? (Z8)"]
  S["Servis deposu<br/>Elasticsearch 8.15.3 (tek düğüm)<br/>indeks / eşleme ? (Z6, Z9)"]
  P["Sunum<br/>Python grafikleri (kütüphane ?) + ES sorguları<br/>Kibana yok"]
  H["Ham depolama<br/>SeaweedFS 4.48 (S3 API)<br/>s3://ham/log/tarih=YYYY-MM-DD/*.jsonl"]
  B["Toplu işleme<br/>Spark 3.5.3 + Delta Lake 3.2.1 (hadoop-aws 3.3.4)<br/>s3://islenmis/log/ Parquet zstd, tarih=/ gün başına 1 dosya<br/>s3://tablolar/log Delta"]
  K --> T --> Q --> A --> S --> P
  K -- "kitte: üretici --toplu" --> H
  Q -. "üretimde: Kafka → S3 yazan iş ?" .-> H
  H --> B
  B -- "toplu sonuçlar ? (Z6)" --> S
  B -- "grafikler" --> P
```

Metin hâli (yönerge Bölüm 1'deki omurga):

```
[Web sunucuları]──▶[Üretici: librdkafka 2.6.1]──▶[Kafka 4.0.0 · web-loglari]──▶[Spark 3.5.3 Structured Streaming ?]──▶[Elasticsearch 8.15.3]──▶[Python grafikleri ? + ES sorguları]
       │  (kitte uretici.py)       acks=all, idempotent     │  anahtar ip+yol_norm (karar)        │                                          ▲
       │                                                     │  bölüm sayısı ?                     │                                          │
       └────▶[SeaweedFS 4.48 · s3://ham/log/tarih=…/]───────┴──▶[Spark 3.5.3 + Delta 3.2.1 · s3://islenmis (Parquet zstd) · s3://tablolar (Delta)]─┘
```

## 2. Bileşenler ve sürümler

| Kutu | Bileşen | Sürüm | Durum / kaynak |
|---|---|---|---|
| Olay kaynağı | `araclar/uretici.py` (kitin sahte veri üreticisi) | kit `main` bf6b716 · Python 3.12.16 | kitte web sunucularının yerine geçer |
| Toplama | üreticinin içindeki Kafka üreticisi | confluent-kafka 2.6.1, librdkafka 2.6.1 | `acks=all`, `enable.idempotence=true` (üretici çıktısı, Adım 1) |
| Günlük / Kuyruk | Apache Kafka (KRaft, ZooKeeper yok) | 4.0.0 | 1 broker, 1 KRaft denetleyici (kanıt: `kanit/adim02-cogaltma-kit.txt`) |
| Akış işleme | Spark Structured Streaming | Spark 3.5.3 (Scala 2.12, Java 17), spark-sql-kafka 3.5.3 | pencere, watermark, çıktı ? (Adım 11, Z8) |
| Servis deposu | Elasticsearch | 8.15.3 | karar (Adım 1); indeks, eşleme, analizör ? (Adım 9, 12) |
| Sunum | Python grafikleri + ES arama/toplama sorguları | Python 3.12.16; grafik kütüphanesi ? (araclar imajında matplotlib yok — denetlendi) | Kibana kullanılmıyor (karar) |
| Ham depolama | SeaweedFS (S3 uyumlu nesne deposu) | 4.48 | `s3://ham/log/tarih=YYYY-MM-DD/parca-*.jsonl`, gün başına 1 nesne (ölçüldü) |
| Toplu işleme | Spark + Delta Lake | Spark 3.5.3, Delta 3.2.1, hadoop-aws 3.3.4, parquet-hadoop 1.13.1, zstd-jni 1.5.5-4 | Parquet kodeği zstd, `tarih=/` gün başına 1 dosya (Adım 2 kararları); iş ? (Adım 8) |

## 3. Garanti tablosu (bildiğimiz kadarı)

① Kaç kopya? (kitte → üretimde) · ② Sıra garantisi var mı? · ③ Ağ bölünürse ne olur?
Ağ bölünmesi kararı (Üye A, Adım 2): **alım tarafı C, sunum tarafı A**.

| Ok | ① Kaç kopya | ② Sıra garantisi | ③ Ağ bölünürse | Kanıt / durum |
|---|---|---|---|---|
| Kaynak → Toplama | kitte 1 (aynı süreç, bellek) → üretimde sunucuda yerel log dosyası + toplayıcı ? | üretim sırası; **olay zamanına göre sıra yok**: akış örneğinde 135/3.008 olay (%4,49) 0,54–9,99 dk geç | kitte yok (aynı süreç); üretimde ? | Adım 1 ölçümü |
| Toplama → Kafka | kitte RF=1, `min.insync.replicas=1` → üretimde RF=3, `min.insync.replicas=2` | bölüm içinde var. Aynı anahtar aynı bölüme gider: kitte anahtar `ip`, kararla `ip+yol_norm`. İdempotent üretici yeniden denemede tekrar ve sıra bozulmasını önler. Bölümler arasında sıra yok | **C**: üretimde ISR 2'nin altına düşerse yazma reddedilir. Üretici tamponlar ve yeniden dener; zaman aşımında olay kaybolur (kayıp %1 sınırına sayılır) — davranış ? (Z11 Kafka durdurma deneyi, Üye C) | `kanit/adim02-cogaltma-kit.txt` |
| Kafka → Akış | okuma, Kafka'daki kopya sayısı geçerli | bölüm içinde ofset sırası; olay zamanına göre yok (geç veri → watermark ?) | tüketici ilerleyemez, gecikme birikir; checkpoint'ten devam ? | ? (Adım 11) |
| Akış → Servis deposu | kitte ES tek düğüm, replika atanamaz → üretimde 3 düğüm, birincil + 1 replika | yok; idempotent yazma (belge kimliği = pencere + anahtar) ? | yazma tarafında C (azınlık tarafına yazma reddedilir); akış işi yeniden dener ? | ? (Adım 9, 11) |
| Servis deposu → Sunum | — | — | **A**: son bilinen sonuç "bayat" işaretiyle gösterilir | karar (Adım 2) |
| Kaynak → Ham depolama | kitte SeaweedFS `replication=000` (tek kopya, 1 düğüm) → üretimde bulut S3 (çok AZ) ya da ≥3 düğüm SeaweedFS çoğaltma | dosya içinde yazma sırası; dosyalar `tarih=` önekine göre | kitte tek PUT; üretimde ? | `kanit/adim02-cogaltma-kit.txt`, `kanit/adim02-s3-ham.txt` |
| Ham → Toplu işleme | okuma | yok (Spark sırasız okur) | iş başarısız olur ya da yeniden dener ? (Z11 S3 durdurma deneyi, Üye B) | ? |
| Toplu → Parquet / Delta | S3 ile aynı | yok | çıplak Parquet'te yarım çıktı kalabilir (atomik rename yok, Z4); Delta'da commit yazılmazsa tablo eski sürümde kalır ? | ? (Adım 10, Z7) |
| Toplu → Servis deposu / Sunum | ? | ? | ? | ? (Adım 9) |

## 4. Kitin tek bilgisayar sadeleştirmeleri (Adım 15'te "üretimde" sütunu kesinleşecek)

| Sadeleştirme (kitte, kanıtlı) | Üretimde olması gereken (taslak) |
|---|---|
| Kafka tek broker, tek KRaft oylayıcısı (`CurrentVoters: [1]`), RF=1, `min.insync.replicas=1` | ≥3 broker (ayrı raf/AZ), 3 KRaft denetleyici, RF=3, `min.insync.replicas=2`, `unclean.leader.election.enable=false` (kitte de false) |
| SeaweedFS tek düğüm, bütün koleksiyonlarda `replication=000` | bulut S3 ya da çok düğümlü SeaweedFS (çoğaltma ya da silme kodlaması) |
| Elasticsearch `discovery.type=single-node`, `xpack.security.enabled=false` | 3 master-eligible düğüm, ≥1 replika, güvenlik açık |
| Kafka dinleyicileri PLAINTEXT (şifreleme, kimlik doğrulama yok) | TLS + SASL; IP kişisel veri (KVKK, Z10) |
| Spark yerel kip (tek JVM, `spark.driver.memory 1g`, `spark.sql.shuffle.partitions 8`) | Spark kümesi; bu makinede basit bir sorgu 1× ölçekte 1 günlük veride ~194 s, 365 günde ~19,6 saat sürerdi (Parquet zstd, doğrusal tahmin, `kanit/olcek-hesabi-v2.txt`) |

## Onay

Yönerge Adım 5: "şemanın taslağı depoda duruyor ve grubun üç üyesi de üzerinde anlaşmış". Taslak depoda; **Üye A, Üye B, Üye C onayı alınmadı** (bekliyor).
