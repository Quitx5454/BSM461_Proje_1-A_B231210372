# Düzeltme sonrası batch tekrarı — 1 günlük veri

- Tarih: 11.12.2026, Türkiye saati (UTC+3)
- Makine: Windows 11 Pro, Intel Core i7-13620H, 15,7 GB RAM; Docker 29.5.2
- Kod: `8565e76` + `is/toplu_hat.py` içindeki tek satırlık düzeltme
- Veri: önceki testte üretilen aynı 10.000 olay, 1 gün (yeniden üretilmedi)
- Komut: `docker compose exec -T -e MAKINE=Zekiye-Bagimsiz spark spark-submit is/toplu_hat.py`

## Sonuç

| Ölçüm | Değer |
|---|---|
| Çıkış kodu | 0 |
| Ham / temiz / karantina | 10.000 / 9.972 / 8 |
| Ayıklanan tekrar | 20 |
| `adim03-t1.csv` | başlık + 24 saat satırı; tek gün olduğu için `std` boş |
| `adim03-t2.csv` | başlık + 172 satır |
| Delta sürümleri | dört tabloda v2 (aynı test ortamındaki üçüncü yazım) |

Tam çıktı: `batch-cikti.txt`. Önceki denemelerin ham çıktıları `../ham-ciktilar/` klasöründe değiştirilmeden duruyor.

Kapsam: yalnız batch adımı tekrarlandı; akış, Elasticsearch ve Kibana adımları yeniden çalıştırılmadı.
