# Adım 16 — Bağımsız testin raporlanması

## Yapılanlar

Zekiye Nur Kırat'ın beş commit'i fast-forward ile alındı; test özeti, ilk hata, düzeltilmiş kod farkı, batch tekrarı ve Kibana içe aktarma çıktısı incelendi. Bağımsız testin kapsamı ve hatası rapor, README ve devir kaydına eklendi.

## Sorumlu üye

Bağımsız testi Zekiye Nur Kırat yaptı; rapor güncellemesi ortak çalışmadır.

## Çalıştırılan komutlar

Git fetch ve `merge --ff-only`; mevcut kanıtların okunması ve PDF oluşturma/denetleme. Deney bu bilgisayarda tekrarlanmadı.

## Ölçümler

Zekiye-Bagimsiz: 1 gün, 10.000 ham, 9.972 temiz, 8 karantina ve 20 tekrar. İlk batch başarısız; tek satırlık düzeltme sonrası aynı veriyle yalnız batch tekrarı çıkış kodu 0 olarak raporlandı. Akış, Elasticsearch ve Kibana düzeltmeden sonra yeniden çalıştırılmadı. Ölçüm dosyası, tarihsel deneyler ve başka makine sonuçları değiştirilmedi.

## Kararlar, gerekçeleri ve alternatifleri

Kibana Saved Objects içe aktarması API ile yapıldığı için arayüz yolu denenmiş sayılmaz. İşlev testi kapasite garantisi olarak sunulmaz. NULL standart sapma sıfıra dönüştürülmez; tanımsız değer boş kalır.

## Sorunlar

İlk batch denemesinde tek günlük standart sapma NULL olduğundan `round()` TypeError verdi. Düzeltme `3a706aa` ile ekibe ait branch'te zaten yer alıyor.

## Eksik kalanlar

Nihai rapor, YZ beyanı ve fiili katkı onayları ile teslim commit kimliği bekliyor. Bağımsız testten sonra tüm hat yeniden çalıştırılmadı. Bu adımda GitHub'a push yapılmadı.

## Hocanın sorabileceği 3 soru ve kısa cevapları

1. **Test tepe kapasiteyi kanıtlar mı?** Hayır; küçük veriyle işlev testi.
2. **Tek gün hatası neden oluştu?** Örnek standart sapma tek gözlemde NULL; `round(None)` hata verir.
3. **Kibana nasıl aktarıldı?** Saved Objects API ile; arayüzden içe aktarma test edilmedi.
