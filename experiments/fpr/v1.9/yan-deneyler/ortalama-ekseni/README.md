# Hangi eksende ortalama almak daha çok etkiliyor?

21 Aralık 2026 · 02.24 İstanbul · [V1.9](../../) · [Kod](deney.py) · [Ölçümler](sonuclar.csv)

## Plan

V1.9'da tam haritaya göre koşu kaynağı doğruluğu telefonda 46,98, saatte 40,09 puan geriledi. Bu kayıp her iki eksende aynı ölçüde görülür mü? Eğer belirleyici olan bölge içi frekans ayrıntısıysa, zaman boyunca ortalamak daha az zarar vermeli.

Tek değişken dört hücreyi birleştirdiğimiz eksen. V1.9'un her 4×4 bölgesinde bir sütundaki dört frekans yerine bu kez bir satırdaki dört zamanı ortalıyoruz. Her iki kontrol de 16 bağımsız değeri 64 hücreye yayar. İkisi de bölge toplamını korur. Zaman ortalaması, frekans ortalamasından iki cihazda da hem ortalamada hem en az dörder tohumda daha yüksek WISDM doğruluğu verirse beklenti desteklenecek.

V1.9'un aynı 376 telefon ve 376 saat koşu kesiti, 101–105 tohumları, altı oda, aynı referans ve kalibrasyonlar, sabit ölçeklemesiz Öklid kuralı. Birincil sonuç askı öncesi WISDM seçimi. Ek pencereler bu küçük kontrole dahil edilmiyor. Kararda oda bilgisi yok, model eğitilmiyor.

## Sonuç

**Aynı sayıda değere indirgemek iki eksende çok farklı sonuç verdi.** Altı aday açıkken WISDM'e doğru giden koşu kesitlerinin yüzdesi aşağıda. Son sütun eşleşmiş farkın ortalaması ± beş tohumun örnek standart sapmasıdır.

| Cihaz | Tam harita | Frekansları ortala | Zamanları ortala | Zaman eksi frekans (puan) |
|---|---:|---:|---:|---:|
| Telefon | 67,68 | 20,70 | 68,21 | +47,51 ± 7,37 |
| Saat | 67,75 | 27,66 | 68,75 | +41,09 ± 5,09 |

Zaman ortalaması iki cihazda da beş bölmenin tamamında frekans ortalamasını geçti. Tam haritaya göre telefon farkı +0,52 ± 3,61 puan. Saatte +1,00 ± 2,24 puanlık farkın tamamı tek bölmeden geldi. Tam haritaya üstünlük çıkarmıyoruz.

Koşu kaynağını seçerken her frekansın kısa zaman aralığındaki ortalaması ayırt edici kalmış olabilir. Ortalama almanın kendisi V1.9 kaybını açıklamıyor. İki eksende silinen enerjiler eşit olmak zorunda değil. Frekans sırası ile frekanslar arasındaki şiddet farkı hâlâ ayrışmadı. Aynı testler tekrar kullanıldı. Bu kontrol V1.5'i ve V1.10 kararını değiştirmiyor.

## Tekrar

[V1.9 ortamında](../../) depo kökünden çalıştırın. Arşivler hazırsa `--offline` eklenebilir.

```bash
python -B experiments/fpr/v1.9/yan-deneyler/ortalama-ekseni/deney.py --data data_fpr
```

Tam harita ve frekans ortalaması sayımları V1.9 ile doğrulanır. CSV'de `satir_ort64` frekans ortalaması, `zaman` zaman ortalaması, `_har` diğer hareket odasına giden yüzdedir. Her iki ortalama da 16 dörtlü işlem ve V1.9 ile aynı yönlendirme belleğini kullanır.
