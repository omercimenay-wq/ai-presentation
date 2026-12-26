# V1.6 · Yankının bölgeler arasındaki farkı işe yarıyor mu?

20 Aralık 2026 · 18.19 İstanbul · [Plan](plan.md) · [Deney](FPR_deney_v1_6.py) · [Veri hazırlığı](veriler.py) · [Sonuçlar](FPR_sonuclar_v1_6.csv) · [Eşleşmiş farklar](farklar.csv)

**Karar.** V1.6'yı benimsemiyoruz. [V1.5](../v1.5/) ile aynı girdilerde iki ses kaynağının ayrımı iyileşti ama iki hareket kaynağının ayrımı beş bölmenin tamamında geriledi. Altı aday arasındaki gerçek seçim de kötüleşti.

## Önceden belirlenen soru

V1.5'in ek sınamasında doğru tür %89,38, doğru kaynak %64,54'tü. Bir tokadın yankısını dört mikrofonla dinlediğimizi düşünelim. Sesin her mikrofonda ne kadar güçlü olduğunu biliyoruz. Sağda mı solda mı daha güçlü olduğuna ayrıca ağırlık verirsek benzer iki kaynağı ayırabilir miyiz?

**Tek değişiklik.** Aynı yedi yoklamayı koruduk. Her biri için sol üst, sağ üst, sol alt ve sağ alt tepkiler a, b, c, d olsun. Dört sayıyı toplam, sağ-sol, üst-alt ve köşegen farkları olarak okuduk. Bunlar sırasıyla (a+b+c+d), (b+d−a−c), (a+b−c−d), (a+d−b−c). Her birini ikiye böldük. Böylece 28 sayı yine 28 sayı oldu. Bu bilinen iki boyutlu Haar dönüşümüdür.

V1.5 gibi her bileşeni o ana kadar görülen referanslardaki standart sapmasına göre ölçekledik. V1.6'da ölçekleme dönüşümden sonra yapılıyor. Böylece örneğin küçük bir sağ-sol farkı, referanslarda genelde çok az değişiyorsa kararda daha ağır basabiliyor.

**Başarı ölçütü.** İki ses ve iki hareket kaynağını kendi aralarında ayırma doğruluklarının ortalaması en az dört tohumda artmalı, her iki çift ortalamada iyileşmeli ve altı odada makro F1 düşmemeliydi. İki adaylı ölçümler tanı içindir. Gerçek kararda tür ve oda verilmez.

## Ölçümden sonra

V1.5'in özgün ve ek gruplarını her tohumda eşit ağırlıkla ortaladık. Değerler yüzde, değişimler yüzde puan ± beş eşleşmiş farkın örnek standart sapmasıdır.

| Ölçüt | V1.5 | V1.6 | V1.6 − V1.5 |
|---|---:|---:|---:|
| Ses çifti | 65,44 | 67,13 | +1,69 ± 3,46 |
| Hareket çifti | 62,50 | 58,69 | −3,81 ± 2,15 |
| **İki çiftin ortalaması** | **63,97** | **62,91** | **−1,06 ± 2,31** |
| Altı odada doğru kaynak | 64,44 | 62,50 | −1,94 ± 1,69 |
| Altı odada makro F1 | 63,77 | 62,32 | −1,45 ± 1,40 |

Ana ölçüt 101–105 sırasıyla −3,28 / +0,94 / −3,75 / +1,09 / −0,31 puan değişti. Yalnız iki tohumda yükseldi. Altı odada çevre sesi doğruluğu %27,38'den %31,63'e çıkarken HAR hareket kaynağında %69,63'ten %61,38'e indi. HAR'ın WISDM'e gitme oranı %28,38'den %35'e çıktı.

| Karşılaştırma | İki çiftin ortalaması | Altı odada doğru kaynak |
|---|---:|---:|
| Doğrudan 64 değerli harita | 66,34 | 59,21 |
| Küresel 7 yoklama | 62,84 | 61,77 |
| 32 rastgele dik dönüşümün ortalaması | 63,39 | 63,81 |
| Ölçeksiz V1.5 ve V1.6 | 59,25 | 52,79 |

**Neden fark çıktı?** Ölçekleme kapalıyken oda uzaklıklarının en büyük mutlak farkı 1,78 × 10⁻¹⁵ oldu. Dönüşüm aynı bilgiyi başka eksenlerde yazıyor. Kazanç veya kayıp bu eksenlerin ayrı ölçeklenmesinden geliyor. Hangi farkın hangi hataya yol açtığını bu deney tek başına ayırmıyor.

**Eski odalar.** Üçten altı adaya geçince ilk üç odanın başarısı V1.5'te %92,50 → %72,92, V1.6'da %91,54 → %69,88 oldu. V1.6 askı oranı %10,94, kabul edilenlerde doğruluk %65,14. V1.5'te bu değerler %10,69 ve %66,88. Ana doğruluk askı öncesi tüm örnekleri kapsıyor. Kaynak seçimi ölçüldü. Nihai sınıf başarısı ve ağırlık unutması ölçülmedi.

## Tekrar kullanılmış ve yeni örnekler

| Sınama | V1.5 çift ort. | V1.6 çift ort. | V1.5 altı oda | V1.6 altı oda |
|---|---:|---:|---:|---:|
| Özgün | 64,06 | 62,63 | 64,33 | 62,54 |
| V1.5 ek | 63,88 | 63,19 | 64,54 | 62,46 |
| V1.6 yeni, 300 örnek | 60,00 | 57,00 | 64,00 | 60,00 |

Özgün ve ek grupların sonuçları daha önce görülmüştü. Üçüncü grupta her kaynak ve tohum için 10 yeni örnek seçtik. Önceki indeksler ve HAR'ın örtüşen komşu pencereleri dışarıda tutuldu. Çevre seslerinde daha önce kullanılan özgün kayıtlar çıkarıldı. Görüntü ve konuşmada sınıf başına bir, harekette 4/3/3 örnek kullanıldı. Yeni grupta ses çifti %60'tan %54'e indi, hareket %60'ta kaldı. Bu kontrol küçük. Aynı koleksiyonlar, benzer cihazlar ve kimi aynı kişiler kullanıldığı için yeni veri türlerine aktarımı göstermiyor.

## Tekrar ve maliyet

[V1.3 veri kaynakları](../v1.3/) sırasıyla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC ve WISDM. Ön işleme veri biçimini biliyor. V1.5'in koşullu 128 ms ses kesiti sabit. Her oda için 240 referanstan ortalama alındı. Ayrı 80 kalibrasyon örneğiyle en yakın iki uzaklığın göreli farkının 10. yüzdeliği askı eşiği oldu. Üç sınamada da aynı eşik kullanıldı. Model eğitilmedi. 32 rastgele dönüşüm tek tek değerlendirildi, en iyisi seçilmedi.

Oda başına 224 bayt, altı oda ve iki toplam dizisi için 1.792 bayt. Sabit dönüşüm matrisi 128 bayt ekler. Geçici diziler ve çevrimdışı kalibrasyon hariç. Girdi başına yedi küçük 4×4 matris-vektör çarpımı ekleniyor. Uzaklık hesabı oda sayısıyla doğrusal büyüyor.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Hazır arşivlerde ilk komuta `--offline` eklenebilir.

```bash
python -B experiments/fpr/v1.6/FPR_deney_v1_6.py --data data_fpr --out tekrar
cmp tekrar/FPR_sonuclar_v1_6.csv experiments/fpr/v1.6/FPR_sonuclar_v1_6.csv
cmp tekrar/farklar.csv experiments/fpr/v1.6/farklar.csv
python -B experiments/fpr/v1.6/test_v1_6.py -v
```

CSV'de 5 tohum × 3 grup × 7 yöntem var. `k_i_j` gerçek i, tahmin j sayısıdır (0–5). `ses` ve `hareket` iki adaylı tanı, `ses_alti` ve `hareket_alti` aynı örneklerdeki altı adaylı doğruluktur. V1.5, doğrudan harita ve küresel profil önceki iki grupta yayımlanmış değerlerle doğrulandı.

**Benzer çalışma.** [Wang, Cheng, Feng ve Song, Remote Sensing, 2023](https://doi.org/10.3390/rs15030621) Haar dönüşümünü görüntü değişimi tespitinde kullanıyor. Burada işlem sabit yoklamaların bölgesel tepkilerine uygulanıyor. Dönüşüm için özgünlük iddiası yok.

## V1.7 için tek öneri

V1.5'in dört bölgesini koru. Her bileşeni ölçeklerken tüm referansların ortak ortalaması çevresindeki saçılım yerine her odanın kendi ortalaması çevresindeki saçılımları birleştir. Odalar arasındaki fark büyüdükçe o bileşenin etkisini yanlışlıkla azaltıyor olabiliriz. Aynı 28 tepki, aynı kesit ve aynı karar kuralıyla sınayacağız. V1.5'e göre ses ve hareketin ayrı ayrı ortalamada iyileşmesi, çift ortalamasının en az dört tohumda artması ve altı odada makro F1'in düşmemesi gerekecek.
