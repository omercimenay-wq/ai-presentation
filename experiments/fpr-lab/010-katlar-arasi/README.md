# 010 · Parlak noktalar kat değiştirebilir mi?

21 Aralık 2026 · 18.04 İstanbul · [Plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Süre](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**Satır bilgisine özel katkı için kanıt yetersiz.** Satırları korumak, tüm haritayı karıştırmayı beş bölmede de geçti. Ama yalnız pencereyi korumakla karşılaştırınca üç galibiyet ve iki beraberlik var. Önceden dört galibiyet istemiştik.

## Ölçüm öncesi soru

[009'da](../009-tek-gecit/) satır içi karıştırmayla beklenen hasarı temel 28 tepkiye eklemek yeni görüntülerde %89,00 → %92,25 verdi. Bu fark için parlaklıkların hangi satırda olduğunu bilmek gerekiyor mu?

İki katlı bir binanın her katında iki kapı olsun. Toplam iki kapı açık. Her katta bir açık kapı varsa kapıları kendi katlarında rastgele dizince yarı yarıya aynı hizaya gelirler. İkisi de alt kattaysa üst kattan geçiş imkânsız. Katlar arasında takasa izin verirsek iki durumda da altı yerleşimden ikisi hizalanır. Bu tek geçidi kapatan bir darbe, geçişi tamamen keser.

8×8 haritada bir sütunun gücünü en zayıf hücresi belirliyor. Bir hücreyi kapatınca en büyük olası kayıp, en güçlü iki sütunun güç farkı. Bu kaybın ortalamasını alırken **yalnız takas alanını** değiştiriyoruz.

- **S** her satırın değerlerini kendi içinde karıştırıyor. Bu, 009'un beklenen hasarı.
- **P** aynı 4, 6 veya 8 satırlık pencere içindeki değerleri kat sınırı olmadan dağıtıyor.
- **G** 64 hücreyi birlikte karıştırıp aynı pencereyi okuyor.

Her uzunlukta yatay ve düşey yönler, parlak ve ters haritalar ayrı. Her kanalda kayan pencerelerin ortalamasını alıp 12 değeri [001'in](../001-darbe-sirasi/) 28 darbe tepkisine ekliyoruz. Değişiklik yalnız bu 12 değerde. İlk 28 kanal her zaman konum bilgisi taşıyor. [Plandaki](plan.md) koşul S'nin G ve P'yi hem ortalamada hem aynı en az dört tohumda geçmesi.

## Ölçümden sonra

Altı oda açıkken askı öncesi **kaynak seçimi** ölçüldü. 2.000 yeni görüntüde giysi veya karakter sınıfı tahmin edilmiyor. ± beş tohumun örnek standart sapması. Son iki sütun eski altı kaynaklı testin yüzdeleri.

| Profil | Yeni görüntü (%) | Genel doğruluk | Makro F1 |
|---|---:|---:|---:|
| 28 + S | 91,30 ± 0,84 | 67,00 | 66,66 |
| 28 + P | 90,50 ± 1,35 | 67,21 | 66,96 |
| 28 + G | 88,25 ± 1,08 | 66,04 | 65,83 |
| 28 + G, yinelenen yönler çıkarılmış | 89,60 ± 0,58 | 66,88 | 66,40 |
| 28 + 12 parlaklık yüzdeliği | 90,50 ± 1,21 | 67,83 | 66,90 |
| 009 gözlenen + beklenen hasar ve 28 | 91,00 ± 0,59 | 66,50 | 65,75 |
| 007 ortak | 89,75 ± 1,24 | 65,83 | 65,24 |
| 001 temel 28 | 88,15 ± 0,38 | 64,08 | 63,15 |
| Bölgesel 28 | 86,75 ± 2,25 | 63,42 | 62,60 |
| Ham harita | 81,25 ± 2,02 | 59,13 | 56,57 |
| Rastgele 40 (32 çekiliş) | 78,03 ± 1,72 | 56,43 | 54,06 |

| Yeni görüntü | 101 | 102 | 103 | 104 | 105 | Ortalama fark ± ss (puan) |
|---|---:|---:|---:|---:|---:|---:|
| S − G | +4,00 | +1,75 | +2,75 | +3,00 | +3,75 | +3,05 ± 0,89 |
| S − P | 0 | 0 | +0,50 | +1,00 | +2,50 | +0,80 ± 1,04 |
| P − G | +4,00 | +1,75 | +2,25 | +2,00 | +1,25 | +2,25 ± 1,05 |

**Farkın kaynağı.** G'den S'ye geçince 78 yanlış düzeldi, 17 doğru bozuldu. Görüntülerin ses odalarına gitmesi 54 → 4, hareket odalarına gitmesi 73 → 71, giysi ve yazının karışması 108 → 99 oldu. P'den S'ye geçince 39 düzeltme ve 23 kayıp var. Giyside 23 ek doğruya karşılık yazıda 7 doğru kayboldu. Tek başına 12 kanal S ile %63,10, P ile %65,10 verdi.

**Sınır.** G'de iki yön aynı değeri veriyor ve uzaklık hesabında iki kez sayılıyor. Yalnız bir kez sayınca G 1,35 puan kazandı. Ayrıca basit yüzdelikler yeni görüntülerde P ile eşit ve eski altı odada S'nin önünde. Sonuç genel parlaklık bilgisinin yetersiz olduğunu kanıtlamıyor. S ile yeni görüntülerde askı %2,10 ve kabul doğruluğu %92,34. Eski altı odada bunlar %10,00 ve %69,27. Üçten altı adaya çıkınca S'de ilk üç odanın doğruluğu %95,08 → %70,08.

**Karar.** S'yi varsayılan yöntem yapmıyoruz. Sonraki soru, P'nin G'ye göre avantajının farklı yönleri ayrı tutmasından gelip gelmediği. Yeni görüntülerde P'nin iki yönünü her uzunluk ve kutupta ortalayıp iki kez yazmayı, sonra aynı ağırlıktaki G ile karşılaştırmayı öneriyoruz.

## Hesap ve yakın çalışmalar

P ve G için rastgele örnekleme yok. Sıralı parlaklıklar arasındaki her eşik aralığında n hücreden r tanesi açık. Boyu h olan sekiz sütundan tam birinin tümüyle açık olma olasılığını hesaplayıp aralık uzunluğuyla çarpıyor, ardından topluyoruz. P'de n = 8h, G'de n = 64. G'de pencere dışında kalan hücreler de takasa dahil.

$$
\Pr(Z=1)=\frac{\sum_{k=1}^{\min(8,\lfloor r/h\rfloor)}(-1)^{k-1}k\binom{8}{k}\binom{n-kh}{r-kh}}{\binom{n}{r}}
$$

Önce k sütunun tamamını açıp kalan yerleri seçiyoruz. İşaretler ve k katsayısı, birden fazla tam sütunu olan yerleşimleri eliyor. Küçük ızgaralarda her yerleşimi tek tek sayarak doğruladık.

En yakın tasarım [N. J. Gotelli, 2000, Ecology](https://esajournals.onlinelibrary.wiley.com/doi/abs/10.1890/0012-9658%282000%29081%5B2606%3ANMAOSC%5D2.0.CO%3B2). Türlerin birlikte bulunmasını incelerken satır toplamlarını koruyan ve serbest bırakan rastgele düzenleri karşılaştırıyor. [J.-L. Marichal ve P. Mathonet, 2013, Statistics & Probability Letters](https://doi.org/10.1016/j.spl.2012.11.018) sistemlerin arıza sırasına duyarlılığını güvenilirlik fonksiyonuyla hesaplıyor. İkisi de hakemli. Buradaki deneme, farklı takas sınırlarında tek geçit kaybının tam beklentisini eğitimsiz görev seçimine taşıyor. İlk olma iddiası yok.

## Veri ve tekrar

[V3](../../fpr/v3/veri.py) sırasıyla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Biçim ön işlemede biliniyor. Her aşamada oda başına 240 referanstan merkez ve ortak eksen ölçekleri, ayrı 80 kalibrasyon girdisinden göreli marjın 10. yüzdeliği, 80 eski test. En yakın merkezi seçiyoruz. Ham haritada ölçekleme yok. Kararda görev etiketi, eğitim, testten ayar seçimi yok.

İki resmî görüntü testinden sınıf ve tohum başına 20 yeni örnek seçildi. Beş eski bölme, 008 ve 009 ek görüntüleri ve birebir aynı haritalar dışlandı. Kişi ve ürün bağımsızlığı bilinmiyor. Aynı koleksiyonlar ve örtüşebilen referanslar nedeniyle beş tohum bağımsız tekrar sayılmaz.

40 kanal için oda başına 320 bayt, iki ortak diziyle altı odada 2.560 bayt. Sayaçlar, sabit olasılık tablosu ve geçici diziler hariç. Tek CPU iş parçacığında S / P / G profil süreleri tek girdide 8,72 / 2,24 / 1,15 ms, 240 girdide 114,44 / 17,32 / 8,69 ms. S kodu gözlenen hasarı da hesaplıyor. Yalnız referanslarla bir ısınma ve beş tekrarın medyanı, beş tohum üzerinden ortalama. Süre donanıma bağlı.

`fpr-lab` dalının kökünde Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0 ile çalıştırıldı. Önbellek hazırsa ilk komuta `--offline` eklenebilir.

```bash
d=experiments/fpr-lab/010-katlar-arasi
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

İki CPU koşusunda sonuç CSV'si birebir aynı çıktı. Altı test geçti. 009'un 525 satırında ortak ölçümler doğrulandı. CSV'de S, P, G sırasıyla `beklenti40`, `pencere40`, `havuz40`. `ek_dogru` yeni grup, `ek_i_j` yeni grupta i kaynağından j odasına giden sayı, `onceki_ek_` 009 grubu, `k_i_j` eski test, `kazanc_` ve `kayip_` ilgili kontrolden S'ye geçişler.
