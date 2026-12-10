# Z11 için ön not — Kafka sıcak bölüm ve kapasite

Bu bölüm, Z8'de gözlenen riski Z11'e taşır; zorunlu arıza deneyinin tamamlandığını iddia etmez.

| Kırılma noktası | Tetikleyici | Gözlenen kanıt | Olası etki ve incelenecek gösterge | Önlem adayı |
|---|---|---|---|---|
| Kafka sıcak bölümü | `ip+yol_norm` anahtarının dengesiz dağılımı | 71 bölümlü konuda 20.038 mesajın 2.317'si tek bölüme; en dolu/ortalama 8,21. `kanit/adim04-kafka-dagilim71.json` | Tepe yükte o bölümün tüketim gecikmesi birikebilir; bölüm bazında offset farkı ve işlem hızı izlenmeli. Gerçek tepe yükte gecikme ölçülmedi. | Kullanıcının seçtiği anahtarı ve sıralamayı koru; yoğun anahtarlar ve bölüm bazında hız ölçülerek kapasite planını yenile. Tuzlama sıralama ödünü gerektirdiğinden karar alınmadan uygulanmaz. |
| Akışın toplam kapasitesi | 100.000 olay/s senaryo tepesi | Temizleme tek bölüm ortalaması 1.412,81 mesaj/s; iki pencere sorgusu ayrı ölçümlerde daha yavaş. `rapor-parcalari/adim-04.md` | Eşit dağılım varsayan 71 bölüm hesabı yetersiz kalabilir; gerçek tepe yük kapasitesi ve uyarı gecikmesi doğrulanmadı. | Gerçekçi çok bölümlü yük testi, bölüm başına lag izlemesi ve daha fazla işlem kapasitesi. |

Z11'in diğer kırılma noktaları ve gerçek arıza deneyi ayrıca yapılacak.
