# Teknik soru-cevap hazırlığı

1. **Kafka neden var?** Üreticileri akış tüketicilerinden ayırır ve bölüm bazında tüketim sağlar; tek yerel broker arızaya dayanıklılık kanıtlamaz.
2. **71 bölüm nasıl seçildi?** 100.000 / 1.412,81 ≈ 70,78, yukarı yuvarlandı; doğrusal ilk tahmindir.
3. **Anahtar nedir?** `ip+yol_norm`; aynı anahtar aynı bölüme gider ve bölüm içi sıra korunur.
4. **Sıcak bölüm var mı?** 20.038 mesajın 2.317'si bir bölüme düştü; en dolu/ortalama 8,21.
5. **Tuzlama çözüm mü?** Dağıtabilir ama aynı anahtarın sırasını korumayı zorlaştırır; bu projede uygulanmadı.
6. **RF=1 ne demek?** Yerelde tek Kafka kopyası var; broker kaybına karşı çoğaltma sağlamaz.
7. **acks=all yeterli mi?** RF=1'de tek kopya onayıdır; çoklu broker dayanıklılığı sağlamaz.
8. **Batch ve streaming farkı?** Batch mevcut veriyi toplu işler; Structured Streaming sürekli gelen veriyi mikro partilerle işler.
9. **Hangi pencere kullanıldı?** Beş dakikalık pencere bir dakikada bir kayar; pencereler örtüşür.
10. **Event time ve processing time?** İlki olayın zamanı, ikincisi sistemin işlemesi sırasındaki zamandır.
11. **Watermark ne yapar?** Olay zamanı gecikmesi için durum yönetimini sınırlar; 10 dakika seçildi, genel kayıpsızlık garantisi yoktur.
12. **Neden 2 dakika değil?** %5 ve %30 geç veri deneylerinde sırasıyla %2,375 ve %14,570 tekil olay eksikti.
13. **Checkpoint nedir?** Akışın ilerleme ve durum bilgisini saklar; belirli kesinti deneyinde aynı noktadan yeniden çalıştırıldı.
14. **Tekrar nasıl ayıklanır?** Olay kimliği olmadığından tam kayıt kullanılır; aynı içerikli bağımsız olaylar ayırt edilemeyebilir.
15. **Exactly-once var mı?** Uçtan uca her arızada kanıtlanmadı; deterministik ES kimliği ve checkpoint belirli tekrarları destekler.
16. **At-least-once kanıtlandı mı?** Her olay ve her arıza için genel garanti gösterilmedi.
17. **Parquet neden?** Sütunlu biçimle ilgili alanlar okunabilir; Mac deneyinde zstd JSON'dan daha küçüktü.
18. **Zstd neden?** Snappy'den %16,7 küçük; dönüşümlü okuma farkı ölçüm saçılımı içinde değerlendirildi.
19. **Delta Lake ne sağlar?** İşlem günlüğü, sürüm ve kontrollü tablo yazımı; deneyde kesilen yazmada önceki sürüm korundu.
20. **Time travel nedir?** Delta'nın geçmiş tablo sürümünü sorgulamak; v0, v1 ve v2 korundu, VACUUM yapılmadı.
21. **Broadcast join neden seçildi?** Küçük boyut tablosu yayınlandı; Mac'te T2 zincir ortalaması 4,271 s, kapalı 4,694 s.
22. **S3 hangi sistem?** Yerelde S3 uyumlu SeaweedFS; ham, temiz ve tablo katmanları farklı amaçlarla kullanılır.
23. **CAP/PACELC tercihi?** Üretim hedefinde alımda tutarlılık, sunumda erişilebilirlik; yerel tek düğüm bunu bütünüyle sağlamaz.
24. **Elasticsearch mapping neden keyword?** Normalize yol tam eşleşme ve terms toplaması için keyword; metin alt alanı standard analizörlüdür.
25. **p99 nedir?** Ölçümlerin yaklaşık %99'unun altında kaldığı gecikme yüzdelik değeridir; küçük yerel deneyde 20,66/8,88/15,33 ms.
26. **Kibana verisi kesin mi?** Hayır; güncellemeler değişebilir, 600 saniyeden eski veri bayat işaretlenir ve üst filtre Vega'ya uygulanmaz.
27. **IP anonim mi?** HMAC takma adlandırmadır, anonimleştirme değildir; anahtar ve ham katman korunmalıdır.
28. **365 gün uygulanmış mı?** Senaryo hedefidir; yerelde üretim düzeyinde otomatik silme, erişim kısıtı ve şifreleme doğrulanmadı.
29. **ES kesintisinde ne oldu?** Spark yazma hatası verdi; yeniden başlatmada 170 belge eşleşti, toplam toparlanma süresi bilinmiyor.
30. **Bağımsız test neyi gösterdi?** Zekiye küçük veride sistemi denedi; tek gün batch hatası düzeltildi ve yalnız batch tekrarlandı. Kapasite testi değildir.
