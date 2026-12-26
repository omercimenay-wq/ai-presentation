# Merdiven hareketinde P7'nin payı

21 Aralık 2026 · 14.31 İstanbul · [V1.13](../../) · [Kod](deney.py) · [Sonuçlar](sonuclar.csv)

## Ölçüm öncesi soru

[V1.13](../../) saat koşusunda yeni P7 olmadan da V1.12'nin 250 doğrusunu yakaladı. [V1.12'nin merdiven sınamasında](../../../v1.12/yan-deneyler/merdiven/) saat başarısı V1.5'e göre 7,98 puan artmıştı. Ancak o artışta hatalar HAR yerine ağırlıkla ESC-10 yönünde azaldı. Eşitsizlik tepkisinin bu kez katkısı olabilir.

Aynı merdiven pencerelerinde V1.12'nin dört P7 değerini çıkar. Diğer 24 tepki, altı aday, kişi kotaları, 101–105 bölmeleri ve oda başına 240 referans aynı kalsın. Saatte askı öncesi doğru WISDM seçiminde V1.12 eksi V1.13 hem ortalamada hem en az dört tohumda pozitifse ek katkı desteklenecek. Aksi durumda eldeki kanıt yetersiz. Telefon, V1.5 ve tam harita ikincil karşılaştırmalar.

## Gözlenen sonuçlar

Her cihazda 370 pencere. Beş tohumun eşit ağırlıklı doğru kaynak yüzdeleri. Farklar puan cinsinden ortalama ± tohumlar arası örnek standart sapması.

| Cihaz | Tam harita | V1.5 | V1.13 (P7 yok) | V1.12 (yeni P7) | V1.13 − V1.5 | V1.12 − V1.13 |
|---|---:|---:|---:|---:|---:|---:|
| Saat | 13,68 | 35,95 | 41,70 | 43,93 | +5,75 ± 2,80 | **+2,23 ± 1,28** |
| Telefon | 21,72 | 52,64 | 58,78 | 58,17 | +6,14 ± 5,72 | −0,60 ± 3,52 |

**Saatte ölçüt karşılandı.** Yeni P7'nin farkı 101–105 sırasıyla +2,50, +3,17, +2,50, +2,99 ve 0 puan. 12 hata düzeldi, 4 doğru bozuldu. V1.13'ten V1.12'ye geçerken ESC-10'a giden sayı 151'den 136'ya indi. Konuşmaya giden 34'ten 39'a, HAR'a giden 30'dan 32'ye çıktı. Net sekiz ek doğru, iki hareket kaynağını daha iyi ayırdığımızı göstermiyor.

Telefonda 10 hata düzeldi, 13 doğru bozuldu. Saat koşusunda görülmeyen bu katkı etkinliğe ve cihaza bağlı olabilir. Aynı kişilerin eski merdiven kayıtları tekrar kullanıldı. Cihazların kişi ve örnek sayıları eşit, zamanları farklı olabilir. Sonuç yeni kişilerde doğrulanmadı. Ana sürümün kararını koruyoruz.

## Tekrar

Depo kökünde V1.13 ortamıyla çalıştırın. Hazır arşiv varsa sona `--offline` ekleyin.

```bash
python -B experiments/fpr/v1.13/yan-deneyler/merdiven-p7/deney.py --data data_fpr
```

CPU'da 108 saniye sürdü. V1.12'nin üç kontrolünün altı odadaki sayıları birebir doğrulandı. Model eğitimi, testten ayar seçimi ve askı yok. Kaynak biçimi yalnız ön işlemede biliniyor. WISDM kaynağını bulmayı ölçüyoruz. `yalniz_p7` V1.12, `p7_yok` V1.13. Geçişler V1.13'ten V1.12'ye. Oda sırası ana sürümle aynı.
