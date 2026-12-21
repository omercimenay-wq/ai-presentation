# 007 · Aynı kabloları değiştirince yankılar birlikte mi oynuyor?

21 Aralık 2026 · 09.04 İstanbul · [Plan](plan.md) · [Deney](deney.py) · [Sonuçlar](results.csv) · [Ölçülen süreler](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**Yeni 400 seste ortak bağlantı 210, bağımsız bağlantı 204, [006'nın](../006-isik-gecisi/) hizalı yöntemi 212 doğru oda seçti.** Ortak bağlantı üç bölmede kazandı, ikisinde eşit kaldı. Önceden belirlediğimiz dört galibiyete ulaşamadı.

## Soru ve ölçüm öncesi beklenti

006'da ses kaynağını tanımada kanalları karıştırmak (%53,61), hizalı bırakmanın (%52,88) gerisinde kalmamıştı. Belki hangi kablonun nereye bağlı olduğundan çok, kabloları değiştirince çıkışın ne kadar oynadığı işe yarıyordur. Birkaç anda aynı frekanslar güçlü kalıyorsa tek bir bağlantı değişikliğinin birden çok anda benzer etkisi olabilir.

**İki kanallı bir lamba düşün.** İki anda da ışık soldan geliyor. Çıkışta iki anda da sol delik açıksa düz kabloyla toplam 2, çapraz kabloyla 0 birim ışık geçer. İkinci anda yalnız sağ delik açıksa iki bağlantıda da toplam 1 geçer. Ortalama her iki örnekte 1. Dalgalanma ilkinde 1, ikincisinde 0. Kabloları her an bağımsız değiştirirsek bu fark kaybolur. Her iki örnekte de standart sapma yaklaşık 0,71 olur.

- [001'in](../001-darbe-sirasi/) 28 darbe tepkisi ve 006'nın ışık yayılımı sabit. 8×8 haritada iki eksen, normal ve ters geçirgenlik, 2, 4 ve 8 katman için 12 ayrı tepki ekledik.
- Her tepkide ortadaki sekiz kanalı bağlamanın tüm yolları için toplam çıkışın standart sapmasını ortalamasına böldük. Işık geçmiyorsa tepki sıfır. **Ortak** yöntemde tüm pencerelerin kablo düzeni aynı. **Bağımsız** kontrolde her pencerenin düzeni ayrı. Tek bir pencerenin çıkış dağılımı korunuyor. Sekiz katmanda zaten tek pencere var.
- Öncelikli sınama, altı oda açıkken yeni seslerde askı öncesi doğru kaynağı seçmek. Ortak profil hem ortalamada hem en az dört tohumda bağımsız profili geçmeliydi. [Plan](plan.md) ayrıca 006'ya karşı başarı ve hata koşullarını içeriyor.

## Gözlenen sonuçlar

Yüzdeler beş tohumun eşit ağırlıklı ortalamaları. ± tohumlar arası örnek standart sapması. Yeni ses sütununda yalnız 007 için seçilen kayıtlar var. Son üç sütun önceki altı odalı sınamaya ait. Eski ses sütununda da altı oda açık.

| Yöntem | Yeni ses | Eski ses | Genel doğruluk | Makro F1 |
|---|---:|---:|---:|---:|
| **007 ortak 40** | **52,50 ± 13,40** | 51,25 | 65,83 | 65,24 |
| Bağımsız 40 | 51,00 ± 12,45 | 51,75 | 66,21 | 65,72 |
| 006 hizalı 40 | 53,00 ± 12,30 | 52,88 | 65,50 | 64,74 |
| 006 karışık 40 | 49,55 ± 11,31 | 53,61 | 65,39 | 64,71 |
| Ortak 12 tek başına | 47,75 | 43,13 | 51,25 | 51,05 |
| Bağımsız 12 tek başına | 44,75 | 42,00 | 53,08 | 52,54 |
| 001 darbe 28 | 47,75 | 49,38 | 64,08 | 63,15 |
| V3 bölgesel 28 | 45,75 | 46,75 | 63,42 | 62,60 |
| Ham harita 64 | 52,00 | 51,25 | 59,13 | 56,57 |
| Sabit rastgele 40 | 50,99 | 49,83 | 56,43 | 54,06 |

| Yeni ses | 101 | 102 | 103 | 104 | 105 |
|---|---:|---:|---:|---:|---:|
| Ortak | 31,25 | 66,25 | 52,50 | 61,25 | 51,25 |
| Bağımsız | 31,25 | 63,75 | 52,50 | 58,75 | 48,75 |
| 006 hizalı | 33,75 | 63,75 | 51,25 | 63,75 | 52,50 |

- Ortak eksi bağımsız fark **+1,50 ± 1,37 puan**. Konuşmadan çevreye hata 67'den 63'e, çevreden konuşmaya 78'den 76'ya indi. Diğer odalara yanlış giden seslerin toplamı ikisinde de 51.
- 006 hizalıya göre fark **−0,50 ± 2,27 puan**. Ortak yöntem çevreden 6 fazla, konuşmadan 8 eksik doğru buldu. Karşılıklı ses hatası 138'den 139'a çıktı. 006'nın ek seslerinde de %51,00'dan %48,75'e düştü.
- Eski altı oda testinde 006'ya göre +0,33 ± 0,75 puan. İlk üç odanın doğruluğu adaylar altıya çıkınca %94,42'den %70,08'e düştü. 006'da %94,58 → %69,92. Ortak yöntemde genel askı %10,04, kabul edilenlerde doğruluk %68,44. Yeni seslerde askı %8,50, kabul edilenlerde doğruluk %52,50.

**Karar.** İki kanallı örnekte ortak dalgalanma iki düzeni ayırıyor. Gerçek seslerde bağımsız kontrol yakın sonuç verdi. Birlikte değişim eklemenin tutarlı yararı gösterilemedi. Bu biçimi sürdürmüyoruz. Yeni soru, çevre seslerinden 48'inin görüntü veya harekete giderken konuşmalarda bu sayının yalnız 3 olmasının, en enerjik kesiti seçmekle ilişkili olup olmadığı.

## Nasıl tekrar edilir?

[Veri hazırlığı](../../fpr/v3/veri.py) ve oda sırası 006 ile aynı. Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM kullanıldı. Biçim bilgisi ön işlemede var. Görüntüde alan ortalaması, seste 8 kHz'de en enerjik 128 ms, ivmede 20 Hz'de iki saniye. Zaman serileri zaman-frekans haritasına dönüştürüldü. Her harita kendi tepesine bölündü.

Her odada 240 referans, ayrı 80 kalibrasyon ve 80 eski test örneği var. O ana kadar görülen oda ortalamalarına uzaklıkla seçim yapılıyor. Ham harita dışında eksenlerin ölçeği referansların ortak standart sapması. Askı eşiği ilk iki uzaklığın göreli farkının kalibrasyondaki 10. yüzdeliği. Karışık ve rastgele kontrollerde 32 sabit çekilişin puanları ortalandı. Model eğitimi, testte görev etiketi veya testten ayar seçimi yok. Başarı kaynağı bulmayı ölçüyor. Rakam veya ses olayı sınıflandırması yapılmadı.

**Yeni sesler.** Her tohumda test konuşmacısından 40 FSDD ve test katından ESC-10 dışı 40 ESC-50 kaydı. Beş bölmenin eski FSDD indisleri, ESC-10 özgün kayıtları ve 006 ek kayıtları dışarıda. İlk veri ayırma girişiminde üç sınıfın ilgili katında yeni özgün kayıt kalmadığı görüldü. Puanlama başlamadan [üç kontenjanı döndürdük](plan.md). Böylece sınıf başına toplam beş farklı çevre kaydı kaldı. Bölme içinde konuşmacı, çevre kayıt grubu ve hareket kişisi ayrımı korundu. Eski sınamalar yeniden kullanıldı. Yeni sesler aynı koleksiyonlardan ve konuşmacılar tekrar ediyor. Beş bölme bağımsız tekrar sayılmaz. Cihaz ve kayıt ortamı etkileri ayrışmıyor.

**Maliyet.** 40 sayı için oda başına 320 bayt. İki ortak diziyle altı odada 2.560 bayt ve altı uzaklık hesabı. Sayaç ve geçici diziler hariç. Profil çıkarma süresi tek girdide 007 ortak için 1,39 ms, bağımsız için 1,94 ms, 006 için 1,08 ms. 240'lık pakette sırasıyla 9,85 / 10,29 / 7,47 ms. Tek CPU iş parçacığında referans girdileriyle bir ısınma, beş tekrarın medyanı ve beş tohumun ortalaması. Donanıma bağlıdır.

Depo kökünde `fpr-lab` dalını ve [006 ortamını](../006-isik-gecisi/) kullanın. Yerel arşiv varsa ilk komuta `--offline` eklenebilir.

```bash
d=experiments/fpr-lab/007-baglanti-dalgalanmasi
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

[CSV](results.csv) 14 yöntem × 5 tohum × 5 oda adımını içeriyor. `yeni_ses_dogru6` ana ölçüt. `yeni_ses_i_j` yeni seste i kaynağından j odasına giden sayı. `k_i_j` eski ana test, `ek_ses_` 006 ek sesleri, `ek_` hareket. `ses` iki adaylı tanı ölçümü. İki CPU koşusunda sonuç CSV'si birebir eşleşti. 006'nın 250 ortak satırı ve altı test doğrulandı.

## Hesap ve yakın çalışmalar

- [Wassily Hoeffding, 1951, The Annals of Mathematical Statistics, Teorem 2](https://doi.org/10.1214/aoms/1177729545) rastgele permütasyon toplamının varyansını veriyor. Her pencerede iki yarının kanal ortalamasını ayrı ayrı çıkarıp kalanları U ve V matrislerinin satırlarına yazdık. Kanalların toplam çıkışı için ortak varyans ‖UᵀV‖²_F / 7. Burada kareli norm matris elemanlarının kareleri toplamı. Bağımsız kontrolde aynı hesabı pencere başına yapıp varyansları topladık. Böylece 40.320 düzeni her girdide denemiyoruz. [Test](test_deney.py) sekiz kanalın tüm bağlantılarını ve üç kanallı küçük bir bağımsız örneğin 216 olasılığını sayıyor.
- [Josh H. McDermott ve Eero P. Simoncelli, 2011, Neuron](https://doi.org/10.1016/j.neuron.2011.06.032) ses dokularında tek kanal istatistikleri ile kanallar arası ilişkilerin katkısını sentez üzerinden inceliyor. Burada sabit bir ışık yayılımı sonrasında bağlantı değişikliklerinin ayrı veya ortak yapılmasını karşılaştırıyoruz. Varyans özdeşliği biliniyor. Katkı, bu kontrolü eğitimsiz kaynak seçimine uygulayıp sınamakla sınırlı.
