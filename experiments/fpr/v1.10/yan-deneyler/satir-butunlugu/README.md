# Satırın zaman içindeki izini korumak işe yarıyor mu?

21 Aralık 2026 · 05.31 İstanbul · [V1.10](../../) · [Kod](deney.py) · [Ölçümler](sonuclar.csv)

## Ölçüm öncesi

[V1.10](../../) her zaman sütununu ayrı sıraladığında koşu kaynağı doğruluğu telefonda 51,46 ve saatte 44,73 puan düştü. Bir frekans ilk anda güçlü, sonra zayıfsa iki değer artık farklı satırlara gidebiliyor. Bu kopuş kaybın bir parçası olabilir.

Tek değişken sıralamanın kapsamı. Her 4×4 bölgede dört satırı, dört sütundaki toplamlarına göre küçükten büyüğe diz. Eşitlikte satırın değerlerini soldan sağa karşılaştır. Böylece dört sütuna aynı sıralama uygulanır. Bir satırın kendi içindeki zaman izi korunur. İki komşu bölge yine farklı sıralanabilir. Özgün satır numarası iki yöntemde de kullanılmaz.

Yalnız V1.10 ana koşu grubu, beş tohum, aynı telefon ve saat pencereleri, aynı 240 referans, 80 kalibrasyon ve altı ölçeklemesiz Öklid uzaklığı. Tam harita ve V1.10 sütun sıralaması kontrol. Her dönüşüm tüm odalara aynı uygulanır. Model eğitimi, testten ayar seçimi ve karar sırasında görev bilgisi yok.

**Öngörü.** Satırı birlikte taşımak V1.10 sütun sıralamasına göre askı öncesi WISDM doğruluğunu iki cihazda da ortalamada ve en az dörder tohumda artırırsa zaman izinin katkısı desteklenecek. Bir koşul bile eksikse ortak etki sonucuna varmayacağız.

## Gözlenen sonuç

**Öngörü desteklenmedi.** Ana koşu grubunda her cihazda 376 pencere var. Tohumlar eşit ağırlıklı. Son sütun birlikte sıralama eksi V1.10 sütun sıralaması, yüzde puan ve örnek standart sapması.

| Cihaz | Tam harita (%) | Sütun sütun (%) | Satır bütün (%) | Fark |
|---|---:|---:|---:|---:|
| Telefon | 67,68 | 16,22 | 12,29 | −3,93 ± 5,34 |
| Saat | 67,75 | 23,02 | 14,91 | −8,11 ± 3,95 |

Telefonda bir kazanım, bir eşitlik, üç düşüş var. Saatte beş düşüş var. WISDM koşularından çevre sesine gidenlerin sayısı telefonda 46'dan 70'e, saatte 110'dan 134'e çıktı. Altı oda genel doğruluğu da %56,72 → %55,63 ve %57,81 → %56,09 oldu.

Bir frekansın aynı bölge içindeki zaman izini korumak kaybı gidermedi. Güçlü izlerin hangi frekansta olduğu önemli olabilir. Ancak toplamla sıralamak en güçlü hücreleri her sütunda aynı sıraya getirmiyor ve bölge sınırlarında izler kopabiliyor. Buradan zaman bilgisinin yararsız olduğu çıkarılamaz. Testler tekrar kullanıldı. V1.10 ve V1.11 planı değişmedi.

## Tekrar

[V1.10 ortamında](../../) depo kökünden çalıştırın. Önbellek varsa `--offline` eklenebilir.

```bash
python -B experiments/fpr/v1.10/yan-deneyler/satir-butunlugu/deney.py --data data_fpr
```

Tam harita ve V1.10 seçim sayıları her tohumda ve her oda için denetlendi. Girdi başına 16 satır toplamı ve dört bölgesel sıralama gerekiyor. Karar belleği V1.10 ile aynı. CSV'de `birlikte` doğru WISDM seçimi, `_aski` koşu askısı, `_alti` ve `_F1` altı oda doğruluğu ve makro F1'dir.
