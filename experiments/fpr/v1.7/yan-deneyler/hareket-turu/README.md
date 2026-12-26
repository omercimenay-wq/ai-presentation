# Saatteki kayıp hangi etkinlikte büyüyor?

20 Aralık 2026 · 20.24 İstanbul · [V1.7 ana deney](../../) · [Kod](deney.py) · [Sonuçlar](sonuclar.csv)

**Ölçüm öncesi.** V1.7'de sabit V1.5 kuralıyla 400 telefon penceresinin %92'si, 400 saat penceresinin %78'i iki hareket odasından birine gitti. Çevre sesi seçimi 29'dan 74'e çıktı. Yürürken bilek hareketi belirginleştiğinden en büyük tür kaybını yürüyüşte bekliyoruz. Telefon eksi saat hareket oranı yürüyüşte diğer iki etkinliğin her birinden ortalamada ve beş bölmenin en az dördünde daha büyük çıkarsa bu beklentiyi destekleyeceğiz.

Altı aday ve V1.5'in tüm özetleri sabit. Her etkinlikte değişen tek şey telefon veya saat kaydı kullanılması. Kişi ve etkinlik sayıları eşleşiyor. Aynı zaman dilimi garantisi yok. Etkinlik etiketi yalnızca karar sonrası sayım için kullanılıyor.

## Sonuç

**400 örnekteki net 56 hareket kararı kaybının 44'ü yürüyüşte oluştu.** En büyük düşüş beş bölmenin dördünde yürüyüşteydi. Ölçüm, altı aday arasında HAR veya WISDM'e yönlendirilen örnek yüzdesidir. Yürümeyi tanıma başarısı ölçülmedi.

| Etkinlik | Cihaz başına sayı | Telefon | Saat | Kayıp ± ss (puan) |
|---|---:|---:|---:|---:|
| Yürüyüş | 135 | %84,44 | %51,85 | 32,59 ± 18,96 |
| Oturma | 135 | %97,78 | %93,33 | 4,44 ± 4,83 |
| Ayakta durma | 130 | %93,85 | %89,23 | 4,62 ± 11,01 |

Saatte 135 yürüyüş kesitinden 54'ü çevre sesine, 11'i konuşmaya gitti. Telefonda bu sayılar 21 ve 0. Yürüyüşte saatten gelen haritaların iki ses odasıyla daha çok karışması, bilekteki hareketin etkisiyle uyumlu. Sensör, konum ve kayıt zamanı ayrı ayrı kontrol edilmediğinden nedenini belirleyemiyoruz. Beş bölmedeki kişiler örtüşebilir. Bu bulgu V1.7'nin aynı sınama verilerini yeniden kullanıyor. V1.8 için önceden seçilen koşu kontrolü farklı bir etkinlikte bu gözlemi sınayacak.

## Tekrar

V1.7 ortamında depo kökünden çalıştırın. Arşivler yoksa `--offline` seçeneğini kaldırın.

```bash
python -B experiments/fpr/v1.7/yan-deneyler/hareket-turu/deney.py --data data_fpr --offline
```

Kod her tohum ve cihazda altı oda sayımını [ana tabloyla](../../cihaz.csv) karşılaştırır. Hiçbir model eğitilmedi. Yönlendirme belleği V1.5 ile aynı. CSV'de oda 1 konuşma, 2 HAR, 4 çevre sesi ve 5 WISDM'dir.
