# 006 · Işığı ortada dağıtınca ne değişiyor?

21 Aralık 2026 · 06.08 İstanbul · [Ölçüm öncesi plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Süreler](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**Ses kaynağı doğruluğu [005](../005-kodlu-seritler/) ile %49,88, ışık profiliyle %52,88 oldu. Fakat kanalları karıştırınca %53,61 çıktı.** Artışı doğru hizalanmaya bağlayamıyoruz. Bu yüzden 006'yı yeni varsayılan olarak seçmiyoruz.

## Soru ve ölçümden önceki beklenti

005'te 800 ses kararının 305'inde konuşma ile çevre sesi birbirine karıştı. Bazı seslerde aynı frekans birkaç an boyunca güçlü kalabilir. Bunu üst üste duran delikli kartlarla düşün. Delikler aynı hizadaysa ortadaki buzlu cam ışığı dağıtıp çıkışı azaltır. Delikler zıt taraftaysa cam ışığın bir kısmını çıkışa taşıyabilir.

1. 8×8 haritanın her satırını sekiz gözlü bir filtre say. Hücre değeri ışığın geçen payı. Soldan sağa geçişi ölçmek için sütunları da aynı şekilde kullan.
2. Eşit ışıkla başla. Her filtreden sonra bir sonrakine giderken yarısı düz, dörtte biri sola, dörtte biri sağa gitsin. Kenarı aşacak pay yerinde kalsın. Çıkış **A** olsun.
3. Bir kez daha ölç. Yalnız orta geçişte kalan ışığı sekiz göze eşit dağıt. Çıkış **B** olsun. Aynı uzunluktaki bütün pencerelerin toplamlarını al. Tepki (A−B)/(A+B), hiç ışık yoksa sıfır.
4. 2, 4 ve 8 katman, iki eksen, normal ve ters geçirgenlik (1−x) için 12 ayrı tepki tut. [001'in](../001-darbe-sirasi/) 28 sabit darbe tepkisine ekle. Böylece 005 ile boyut aynı kalır.

**Elle kontrol edilebilen örnek.** Dört kartın ortadaki ikisi tamamen açık. İlk kartta soldaki iki göz açık. Son kartta açık iki göz soldaysa normal çıkış %19,14, sağdaysa %0. Ortada dağıtınca ikisi de %6,25. İki örnekte her komşu kart çiftinin çıkışı aynı olmasına rağmen dört kart birlikte ayrışıyor. Tüm haritayı aynalamak ise bu 12 tepkiyi değiştirmiyor. [Testler](test_deney.py) iki durumu da denetliyor.

**Karar kuralı.** Altı oda açıkken konuşma ve çevre sesinde doğru kaynağı seçmeye baktık. 006'nın yalnız A, yalnız B ve orta bağlantısı karıştırılmış profillerin her birini ortalamada ve en az dört tohumda geçmesini şart koştuk. [Plan](plan.md) ayrıca 005'e karşı genel doğruluk, ses karışması ve ek ses kontrolü içeriyor.

## Sonuçlar

Yüzdeler beş tohumun eşit ağırlıklı ortalaması. ± örnek standart sapması. Ses ve ek ses sütunlarında da altı aday açık. Yanlış bir görüntü veya hareket odası seçimi de hatadır. Genel doğruluk ve makro F1, askıdan önce ana testteki altı kaynağı kapsar.

| Profil | Ses | Ek ses | Genel | Makro F1 |
|---|---:|---:|---:|---:|
| **006 ışık 40** | **52,88 ± 11,30** | **51,00** | **65,50** | **64,74** |
| Yalnız A + 001 | 51,88 ± 11,82 | 49,75 | 65,38 | 64,54 |
| Yalnız B + 001 | 51,75 ± 11,89 | 50,00 | 64,67 | 63,84 |
| Karışık bağlantı + 001 | 53,61 ± 9,73 | 50,09 | 65,39 | 64,71 |
| Işık 12 tek başına | 50,50 ± 10,49 | 51,00 | 50,63 | 49,38 |
| 005 kodlu 40 | 49,88 ± 10,98 | 45,00 | 64,92 | 63,88 |
| 001 sıralı 28 | 49,38 ± 11,02 | 47,25 | 64,08 | 63,15 |
| V3 bölgesel 28 | 46,75 ± 9,01 | 46,00 | 63,42 | 62,60 |
| Harita 64 | 51,25 ± 5,90 | 50,50 | 59,13 | 56,57 |
| Rastgele izdüşüm 40 | 49,83 ± 6,36 | 49,08 | 56,43 | 54,06 |

| Tohum | 005 ses | 006 ses | Fark (puan) | Karışık ses | 006 genel |
|---|---:|---:|---:|---:|---:|
| 101 | 34,38 | 37,50 | +3,13 | 37,62 | 60,83 |
| 102 | 58,75 | 65,00 | +6,25 | 61,19 | 71,04 |
| 103 | 48,75 | 45,63 | −3,13 | 52,91 | 60,83 |
| 104 | 61,88 | 61,25 | −0,63 | 61,62 | 70,00 |
| 105 | 45,63 | 55,00 | +9,38 | 54,69 | 64,79 |

- **Öngörü desteklenmedi.** Yalnız A'ya karşı +1,00 ± 3,63 puan (3/5), yalnız B'ye karşı +1,13 ± 4,47 (3/5), karışık bağlantıya karşı −0,73 ± 4,04 (2/5). Karışık kontrolde orta geçişte ışığı taşıyan sekiz kanalı aynı sabit sırayla karıştırdık. İki rastgele kontrolde de 32 çekilişin puanlarını ortaladık.
- **Kazanç nereden geldi?** 005'e göre seste +3,00 ± 5,05 puan, 399 yerine 423 doğru. Konuşma → çevre 136'dan 130'a indi. Çevre → konuşma 169'da kaldı. 24 ek doğrunun yalnız altısı karşılıklı hata sayısındaki azalmaya denk geliyor. Diğer türlere giden sesler 96'dan 78'e indi. Ek seste +6,00 ± 4,09 puan (5/5).
- **Bedeli.** Genel fark +0,58 ± 2,38 puan. Hareket kaynağı doğruluğu %55,63'ten %52,75'e indi. İlk üç oda, adaylar altıya çıkınca %94,58'den %69,92'ye düştü. 005'te %92,67 → %70,42 idi. 006'da askı %10,04 ve kabul edilenlerde doğruluk %68,08.
- **Karar.** Karıştırma da her iki yarıdaki yoğunluk farklarına duyarlı. Doğru yolları eşleştirmeden benzer bilgi alınmış olabilir. Bu biçimiyle hizalama iddiasını bırakıyoruz. Yeni soru, yalnız iki yarıdaki ışık dağılımının ne kadar dengesiz olduğunu ölçmenin aynı bilgiyi taşıyıp taşımadığı.

## Veri ve sınırlar

[V3'ün arşivleri ve bölmeleri](../../fpr/v3/veri.py) sırayla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10, WISDM (0–5). Biçim bilgisi ön işlemede var. Görüntüde alan ortalaması, seste 8 kHz'de en enerjik 128 ms, ivmede 20 Hz'de iki saniye kullanıldı. Zaman serileri zaman-frekans haritasına çevrildi. Her harita kendi tepesine bölündü.

Her oda için 240 referansın ortalamasına uzaklıkla seçim yapıldı. Harita kontrolü dışında eksenler görülen referansların ortak standart sapmasına bölündü. Askı eşiği ayrı 80'er kalibrasyon örneğinde en yakın iki mesafenin göreli farkının 10. yüzdeliği. Testte oda etiketi verilmedi. Model eğitilmedi. Ölçüm kaynak seçimine ait. Rakam veya ses olayı sınıflandırması ölçülmedi.

Her tohumda oda başına 80 test var. Bölme içinde resmî görüntü testleri, konuşmacılar, çevre kayıt grupları ve hareket kişileri referanslardan ayrı. Eski testler ve [004'ün](../004-yanki-kaymasi/) 300 ek hareket penceresi tekrar kullanıldı. Ek 400 sesin 200'ü beş bölmenin tümünde kullanılmamış FSDD kayıtları, 200'ü ESC-10 dışı 40 ESC-50 sınıfından tekrarsız kayıtlar. Ek konuşmalarda aynı test konuşmacıları var. Kişiler bölmeler arasında örtüşebilir. Cihaz, kayıt ortamı ve kaynak etkileri karışabilir. Yeni bir koleksiyona genelleme gösterilmedi.

## Maliyet ve tekrar

Oda başına 320 bayt, iki ortak diziyle altı odada 2.560 bayt ve altı mesafe hesabı. Sayaçlar ve geçici diziler hariç. 001'e ek olarak 52 pencere için toplam 116 sekiz kanallı yayılım adımı var. Kod iki yarıyı zıt yönlerden işliyor. Yayılım simetrik olduğundan arka yarıyı ters okumak aynı toplam çıkışı veriyor.

Tek iş parçacığında yalnız profil çıkarma süresi, referansta bir ısınmadan sonra beş tekrarın medyanı, ardından beş tohumun ortalaması. Tek girdide 005 için 5,09 ms, 006 için 1,14 ms. 240'lık pakette 38,07 ve 7,45 ms. Bu süreler makineye bağlı.

Depo kökünde `fpr-lab` dalı, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0. Arşivler hazırsa ilk komuta `--offline` eklenebilir.

```bash
d=experiments/fpr-lab/006-isik-gecisi
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

İki CPU çalıştırmasında sonuç CSV'si bayt bayt aynı çıktı. 005 ile 125 ortak satır doğrulandı. [CSV](results.csv) her yöntem ve tohum için 2–6 oda adımlarını verir. `ses_dogru6` ana ölçüt, `ses` yalnız iki ses adayıyla tanı, `k_i_j` gerçek i için seçilen j sayısı. `ek_ses_` yeni sesleri, diğer `ek_` alanları hareketi gösterir.

## Yakın çalışmalar

- [Wechsler ve Kidode, IEEE Transactions on Pattern Analysis and Machine Intelligence, 1979](https://doi.org/10.1109/TPAMI.1979.4766923) doku ayrımı için rastgele yürüyüşün sınırda soğurulmasını ve homojen görüntüyle farkını kullanıyor. Burada yönlü akışı doğrudan hesaplayıp aynı örneğin ortasında ışığı dağıtmanın etkisini ölçüyoruz.
- [Hogan ve Illingworth, Quarterly Journal of the Royal Meteorological Society, 2000](https://doi.org/10.1002/qj.49712656914) bulut katmanlarının örtüşmesini radar gözlemlerinden inceliyor. Katmanların hizalanmasını rastgele örtüşmeyle karşılaştırma fikri buraya yakın. Bu deneydeki benzetme basitleştirilmiş bir geçirgenlik hesabı. İki katmanda fark, yayılmış ilk katmanla ikinci katmanın kanallar arası kovaryansına eşit. Yeni bir fizik yasası veya ilk kullanım iddiamız yok.
