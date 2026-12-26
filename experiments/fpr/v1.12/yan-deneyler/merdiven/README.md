# Saatteki koşu kazancı merdivende de görülüyor mu?

21 Aralık 2026 · 11.39 İstanbul · [V1.12](../../) · [Kod](deney.py) · [Ölçümler](sonuclar.csv)

## Önceden belirlenen soru

V1.12'nin P7 değişikliği V1.5'e göre saat koşusunda +11,63 puan, önceki üç etkinlikte 0 puan verdi. Tekrarlı ve hareketli bir başka etkinlikte aynı artış görülür mü?

Sadece WISDM test etkinliğini koşudan merdivene (C) değiştir. Altı oda, referans, profil ve karar kuralları aynı kalsın. V1.8'in iki saniyelik pencereleri ve kişi başına koşu kotalarıyla, her tohumda iki etkinlik ve iki cihaz için ortak sayıyı kullan. Eksikse koşuda aynı kişinin önceden karıştırılmış ilk pencerelerini al. Merdiven seçiminde V1.8 seçicisi ve 101–105 tohumları. Kararda kişi, cihaz veya etkinlik yok. Saatte askı öncesi doğru WISDM oranında merdiven için V1.12 eksi V1.5 hem ortalamada hem en az dört tohumda pozitifse aktarım desteklenecek. Telefon ve tam harita ikincil kontroller.

## Gözlenen sonuçlar

Her satırda 370 pencere var. Yüzdeler beş tohumun eşit ağırlıklı ortalaması. Son sütun V1.12 eksi V1.5 farkını ve tohumlar arası örnek standart sapmasını puan olarak veriyor.

| Cihaz ve hareket | V1.5 | V1.12 | Tam harita | Fark ± ss |
|---|---:|---:|---:|---:|
| Saat, koşu | 53,82 | 65,95 | 66,96 | +12,12 ± 11,30 |
| Saat, merdiven | 35,95 | 43,93 | 13,68 | **+7,98 ± 2,74** |
| Telefon, koşu | 30,57 | 26,97 | 68,09 | −3,61 ± 5,78 |
| Telefon, merdiven | 52,64 | 58,17 | 21,72 | +5,53 ± 7,69 |

Saatte merdiven için artış beş tohumda da görüldü. Ölçüt karşılandı. Ancak hatanın kaynağı değişti. Koşuda HAR'a kaçış 155'ten 111'e indi. Merdivende HAR'a kaçış 26'dan 32'ye çıktı, ESC-10'a kaçış 172'den 136'ya indi. Dolayısıyla saat kazancının tamamını iki hareket kaynağının daha iyi ayrılmasıyla açıklayamıyoruz. Telefonda merdiven kazancı üç tohumda görüldü.

Aynı kişinin iki cihazda aynı anı kaydetmesi şart koşulmadı. Yeni etkinlikte de aynı veri koleksiyonu ve örtüşen kişiler kullanıldı. Bağımsız kişi genellemesi belirsiz. Eşleme nedeniyle ana koşu grubundan altı pencere eksik. Ölçülen değer altı aday arasından doğru kaynağı bulma oranı. Hareket sınıfı tahmini, eğitim, ayar seçimi ve askı uygulanmadı. Ana sürüm kararı değişmedi.

## Tekrar

Depo kökünde [V1.12'nin](../../) bağımlılıklarıyla çalıştırın. Önbellek hazırsa sona `--offline` ekleyin. CPU'da yaklaşık 103 saniye sürdü.

```bash
python -B experiments/fpr/v1.12/yan-deneyler/merdiven/deney.py --data data_fpr
```

CSV'de `yalniz_p7` V1.12'yi, `oda_0` ile `oda_5` arasındaki sayılar V1.3 sırasıyla seçilen odaları gösterir. Doğru oda 5'tir.
