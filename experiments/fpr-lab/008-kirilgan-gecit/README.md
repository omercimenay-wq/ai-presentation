# 008 · Kırılgan geçitler yan yana mı?

21 Aralık 2026 · 12.06 İstanbul · [Ön plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Süreler](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**2.000 ayrı görüntüde komşuluk bilgisi dokuz hatayı düzeltti, yedi doğruyu bozdu.** Sırasız kontrole göre net iki doğru kazandık. Beş bölmenin ikisinde artış gördük. Dört galibiyet şartı sağlanmadı.

## Ölçüm öncesi soru

Bir köprüde tek şeridin kapatılması birkaç ardışık kesitte trafiği durduruyorsa yol boyunca dar bir geçit var demektir. Yazı çizgilerinin giysi yüzeylerinden daha fazla böyle geçit taşımasını bekledik. Peki bu konum bilgisi doğru odayı bulmaya da yardım eder mi?

Her satırdan bir hücre seçerek düz veya bir adım çapraz ilerliyoruz. Bir yolun gücünü en zayıf hücresi belirliyor. Her satırda tek hücre kapatıp en güçlü geçişi ne kadar zayıflatabileceğimizi ölçüyoruz. Her seferinde hücreyi geri açıyoruz. Hızlı hesap için her hücreye iki uçtan ulaşıp o hücreden geçen en güçlü yolu buluyoruz. Her yol satırda tek hücreye uğradığından en büyük kayıp o satırın en iyi iki geçiş değeri arasındaki fark.

**Örnek.** Dört satırda kayıplar (1, 1, 0, 0) ise yan yana çarpımların ortalaması 1/3, (1, 0, 1, 0) ise 0. Bütün sıralamaları eşit olasılıklı sayan kontrol ikisine de 1/6 veriyor. Kontrolde bu beklentiyi farklı iki konumun çarpımlarını ortalayarak hesaplıyoruz.

Yatay ve düşey yönlerde, parlak ve ters haritada, 4, 6 ve 8 katmanlı tüm pencerelerden 12 ayrı tepki elde ettik. Bunları [001'in](../001-darbe-sirasi/) 28 darbe tepkisine ekledik. Geçiş kontrolü kapatmadan önceki gücü, kayıp kontrolü tekli hasarların ortalamasını kullanıyor. Hiçbir yöntem eğitilmedi.

## Gözlenen sonuçlar

Yüzdeler beş tohumun ortalaması. ± örnek standart sapması. Yeni sütunda yalnız görüntüler var, altı oda da aday. Genel doğruluk ve makro F1 önceki altı kaynaklı testten. Hepsi askı öncesi kaynak seçimini ölçüyor.

| Yöntem | Yeni görüntü | Genel doğruluk | Makro F1 |
|---|---:|---:|---:|
| **008 komşu** | **89,80 ± 0,74** | 64,50 | 64,02 |
| Sırasız | 89,70 ± 0,99 | 64,67 | 64,16 |
| Ortalama kayıp | 90,85 ± 1,10 | 64,63 | 63,97 |
| Geçiş gücü | 83,40 ± 1,35 | 65,29 | 65,04 |
| 007 ortak | 91,05 ± 0,82 | 65,83 | 65,24 |
| 007 bağımsız | 91,05 ± 0,99 | 66,21 | 65,72 |
| 006 hizalı | 90,25 ± 0,35 | 65,50 | 64,74 |
| 001 darbe | 89,40 ± 0,45 | 64,08 | 63,15 |
| Bölgesel | 87,75 ± 1,70 | 63,42 | 62,60 |
| Ham harita | 82,10 ± 2,94 | 59,13 | 56,57 |
| Rastgele 40 | 77,85 ± 2,12 | 56,43 | 54,06 |

| Yeni görüntü | 101 | 102 | 103 | 104 | 105 |
|---|---:|---:|---:|---:|---:|
| Komşu | 90,25 | 89,00 | 90,25 | 89,00 | 90,50 |
| Sırasız | 90,50 | 88,75 | 90,25 | 88,50 | 90,50 |
| Fark (puan) | −0,25 | +0,25 | 0 | +0,50 | 0 |

- Parlak yol tepkisi yazıda 0,01402, giyside 0,00309. Beklediğimiz yön her bölmede görüldü. Ancak iki büyük kayıp birbirinden uzakta olsa da sırasız değer büyüyebilir. Bu 4,54 katlık fark tek başına komşuluğun kanıtı olamaz.
- Komşu eksi sırasız **+0,10 ± 0,29 puan**. İki görüntü odasının birbirine gitmesi 73'ten 75'e çıktı. Hareket odalarına giden görüntüler 124'ten 120'ye indi. 12 tepki tek başına %40,30, sırasız hali %39,90 verdi.
- Komşu yöntem 007 ortağın **1,25 ± 0,47 puan** gerisinde. Giyside 13 fazla, yazıda 38 eksik doğru. Yeni görüntülerde askı %3,30, kabul edilenlerde doğruluk %91,62. Eski testte bunlar %10,08 ve %66,61. Üçten altı adaya çıkınca ilk üç odanın doğruluğu %93,92'den %68,08'e indi. 007 ortakta %94,42'den %70,08'e indi.
- **Karar.** Komşu çarpımını sürdürmüyoruz. Ortalama kaybın avantajı keşif bulgusu. Ayrı bir sınamada, hasarın yalnızca parlaklık dağılımını mı yansıttığını görmek için her satırı bağımsız karıştırıp aynı kayıp ölçümünü karşılaştırmak anlamlı.

## Sınırlar ve tekrar

[007](../007-baglanti-dalgalanmasi/) ve [V3 veri kodu](../../fpr/v3/veri.py) ile aynı sıra ve 8×8 hazırlık kullanıldı. Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Biçim yalnız ön işlemede biliniyor. Her odada 240 referanstan ortalama, ortak eksen ölçekleri ve ayrı 80 girdiden göreli uzaklık farkının 10. yüzdeliği hesaplandı. En yakın merkez kazanıyor. Ham haritada ölçekleme yok. Rastgele kontrolde 32 ayrı ölçüm ortalandı. Eski test oda başına 80 örnek içeriyor.

İki resmî görüntü test havuzundan her tohum ve sınıf için 20 görüntü alındı. Beş eski bölmenin tüm görüntüleri ve eşit haritalar dışlandı. Yeni örnekler tekrarsız ama koleksiyonlar aynı, kişi veya ürün bağımsızlığı bilinmiyor. Eski test ve referanslar bölmeler arasında örtüşebilir. Beş sonuç bağımsız genelleme kanıtı sağlamaz. Testten ayar seçilmedi. Etiketler bölme ve değerlendirmede kullanıldı. Giysi veya karakter sınıfı tahmini yapılmadı.

**Maliyet.** Oda başına 320 bayt, iki ortak diziyle altı oda 2.560 bayt ve altı uzaklık hesabı. Geçici diziler ve sayaçlar hariç. Profil tek girdide 3,79 ms, 240 girdide 27,44 ms. 007 ortak için 3,46 ve 16,49 ms. 008 zamanlaması ortak hesapla dört okumayı da üretir. Tek CPU iş parçacığında referansla bir ısınma ve beş tekrarın medyanı, sonra beş tohumun ortalaması. Süre donanıma bağlı.

Depo kökünde `fpr-lab` dalı, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve [V3 bağımlılıkları](../../fpr/v3/) kullanıldı. Arşivler hazırsa ilk komuta `--offline` ekleyin.

```bash
d=experiments/fpr-lab/008-kirilgan-gecit
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

CSV'de 13 yöntem × 5 tohum × 5 adım var. `ek_dogru` ana ölçüt, `ek_i_j` yeni görüntülerde i kaynağından j odasına giden sayı, `k_i_j` eski test. `kazanc` ve `kayip` aynı örnekte değişen doğruluğu sayıyor. İki CPU koşusunda sonuç CSV'si birebir eşleşti. 007 ile 175 ortak satırın paylaşılan ölçümleri ve beş test doğrulandı.

## Yakın çalışmalar

[Heijmans, Buckley ve Talbot, 2005, Journal of Mathematical Imaging and Vision, *Path Openings and Closings*](https://doi.org/10.1007/s10851-005-4885-3) yönlü esnek yollarla gri düzeyli yapıları inceliyor. [Coniglio, 1982, Journal of Physics A, *Cluster structure near the percolation threshold*](https://doi.org/10.1088/0305-4470/15/12/032) bağlantıyı kesen bağları inceliyor. İkisi de hakemli. Burada yol hesabı bilinen bir araç. Sınadığımız fikir, tek hücrelik kesintilerin ardışık hasarını aynı hasarların tüm sıralamalarıyla karşılaştırarak kaynak seçmek. İlk olma iddiamız yok.
