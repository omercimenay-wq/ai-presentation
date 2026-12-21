# 005 · Aynı yankıyı daha az darbeyle okuyabilir miyiz?

21 Aralık 2026 · 03.07 İstanbul · [Plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Süreler](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**[004](../004-yanki-kaymasi/) ile aynı oda kararlarını 129 yerine 39 yayılım hesabıyla aldık.** Altı odada doğruluk %64,92 kaldı. Tek girdinin profilini çıkarmak bu CPU'da ortalama 2,95 kat hızlandı.

## Ölçümden önce

Bir davula tokat atarken iki şeridini parmaklarınla bastırdığını düşün. [004](../004-yanki-kaymasi/deney.py) parmakların tek tek yarattığı değişimleri topluyor. Sonra iki parmağı birlikte bastırıp bu toplamdan farklı çıkan yankının nerede yoğunlaştığını ölçüyor. Peki titreşim yalnız komşu şeritlere ulaşıyorsa uzak yerleri aynı anda bastırabilir miyiz?

1. Yatay ardından düşey yayılım ile ters sıradaki yayılımın farkını al. Her adım kendi ekseninde en fazla bir hücre ilerler. Bir noktayı en çok 3×3 çevresi etkiler.
2. Satırları kapatırken `001011` dizisini tekrarla ve birer adım kaydırarak altı maske oluştur. 1 kapalı demek. Her satır için maskelerden biri örneğin `101` verir. Bu, üstü ve altı kapalı, kendisi açık satırın tam yankısıdır. O satırı aynı konumdan kopyala. Uzaktaki parmaklar sonucu etkileyemez.
3. Altı kaydırma bir veya iki şeridi kapalı bütün üçlüleri verir. `000` için ilk haritayı kullan. Üç şeridi birden kapatmak gerekmiyor. Sütunlarda işlemi tekrarla. Kenarlar birbirine bağlanmaz. Maskelemeden sonra yeniden ölçekleme yapılmaz.
4. Üç basınç sınırının her birinde 1 + 6 + 6 hesapla, 1 asıl + 16 tekli + 26 çiftli hesabın yanıtlarını kur. [001'in](../001-darbe-sirasi/) 28 sayısı ve 004'ün 12 göreli konumu aynı kalır.

[Öngörümüz](plan.md) en büyük yankı ve profil farkının 10⁻¹²'yi aşmaması ve tek bir seçimin ya da askı kararının değişmemesiydi. Hız için her iki paket boyutunda da en az 4/5 bölmede kazanım aradık.

## Gözlem

Beş bölmenin ortalaması ve örnek standart sapması. Değerler yüzde. Doğruluk ve makro F1 askı öncesinde ölçüldü. Hareket sütununda HAR veya WISDM için altı adaydan doğru kaynak seçilmeli.

| Profil | Doğruluk | Makro F1 | Hareket | Askı | Kabulde doğru |
|---|---:|---:|---:|---:|---:|
| **005 kodlu 40** | **64,92 ± 4,15** | 63,88 | 55,63 | 9,58 | 66,53 |
| 004 doğrudan 40 | 64,92 ± 4,15 | 63,88 | 55,63 | 9,58 | 66,53 |
| Üçlü desen ve tersi | 64,92 ± 4,15 | 63,88 | 55,63 | 9,58 | 66,53 |
| Okuma bir faz kaymış | 64,08 ± 3,96 | 62,96 | 51,13 | 8,58 | 66,33 |
| 003 güç 40 | 63,25 ± 5,62 | 62,31 | 51,25 | 9,38 | 65,61 |
| 001 sıralı 28 | 64,08 ± 5,45 | 63,15 | 53,00 | 9,63 | 65,76 |
| V3 bölgesel 28 | 63,42 ± 3,87 | 62,60 | 56,75 | 11,00 | 65,82 |
| Harita 64 | 59,13 ± 2,26 | 56,57 | 44,00 | 8,83 | 60,74 |
| Rastgele 40, 32 çekiliş ortalaması | 56,43 ± 1,95 | 54,06 | 40,85 | 9,90 | 58,41 |

**Tamlık sağlandı.** 12.300 harita kullanımının her birinde 126 maskeli alan karşılaştırıldı. En büyük fark hem alanda hem profilde sıfır. 2–6 oda boyunca 8.000 seçimde ve 300 ek hareket kararında değişen oda veya askı sayısı sıfır. Aynı kayıt farklı adımlarda yeniden sayılabilir.

**Neden çalıştı?** `100` ve `011` dizilerinin üçer kaydırması da tam sonucu verdi. Önemli olan her konumda gerekli komşulukları kapsamak. Aynı maskeleri bir faz yanlış okuyunca altı odada **320/2.400 seçim değişti** ama toplam doğru sayısı yalnız 20 azaldı. Sadece doğruluğa bakmak bu farkı gizlerdi.

**Sınır.** 64 yapay haritada yatay ve düşey adımları ikişer kez uygulayınca daha uzaktaki parmak da duyuldu. Aynı okuyucunun en büyük yankı hatası 0,04057 oldu. Bu sınama yalnız alanlar içindi.

İlk üç odanın başarısı altı oda açılınca %92,67'den %70,42'ye indi (−22,25 ± 5,93 puan). 842 hatanın 610'u aynı tür kaynaklar arasındaydı. FSDD → ESC-10 yönünde 136, tersinde 169 hata var. Hareket çiftinde HAR → WISDM 125, tersi 147. Ek harekette kodlu profil %53,33, V3 bölgesel %60,00. Hızlanma bu karışmaları çözmedi.

## Maliyet ve karar

| Tohum | Altı oda (%) | Tek girdi hız oranı | 240 girdi hız oranı |
|---|---:|---:|---:|
| 101 | 59,58 | 2,79 | 2,85 |
| 102 | 68,96 | 2,45 | 2,44 |
| 103 | 64,38 | 3,13 | 3,32 |
| 104 | 69,17 | 3,25 | 2,48 |
| 105 | 62,50 | 3,14 | 2,82 |
| Ortalama ± SS | 64,92 ± 4,15 | 2,95 ± 0,33 | 2,78 ± 0,36 |

Oran her tohumdaki doğrudan sürenin kodlu süreye bölümü. Tek iş parçacığıyla ısınma sonrası sırayı değiştirerek beş tekrarın medyanını aldık. Tek girdide bu medyanların ortalaması 18,05 → 6,13 ms, pakette 115,85 → 41,89 ms. Yalnız profil çıkarma ölçüldü. İki yolda da maskesiz hesap ortak, ölçüme denetim dahil değil. Süreler makineye bağlı.

Her hesap iki sırayı da içeriyor. Sayı %69,77 düştü. Geçici olarak eksen başına altı kodlu alan tutuluyor. Oda merkezleri 320 bayt/oda, iki ortak dizi 640 bayt. Altı odada sayaçlar ve sabit tablolar hariç 2.560 bayt. Her seçim altı mesafe gerektiriyor.

**Karar.** Tek adımlı yayılımda kodlamayı sürdür. İki adımlı yayılımda aynı kısayolu kullanma. Sıradaki soru, beş şeritlik komşulukları kapsayan maskelerin tam eşitliği geri getirirken doğrudan hesaptan hızlı kalıp kalmayacağı.

## Veri, karar kuralı ve tekrar

[V3 verisi](../../fpr/v3/veri.py) ve [004 bölmeleri](../004-yanki-kaymasi/deney.py) kullanıldı. Oda sırası Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Kaynak başına 240 referans, 80 kalibrasyon, 80 test. Biçim ön işlemede biliniyor. Görüntüler alan ortalamasıyla, sesin en enerjik 128 ms'si ve 2 saniyelik ivme pencereleri zaman-frekans dönüşümüyle 8×8'e indirildi. Her harita kendi tepesine bölündü.

Bölme içinde resmî görüntü testleri, konuşmacılar, çevre sesi kayıt grupları ve hareket kişileri referanslardan ayrı. Ek 300 pencere de 004'ten. Testler tekrar kullanıldı, tohumlar arasında kişiler ve örnekler örtüşebilir. Cihaz etkisi kalabilir. Yeni kaynaklara genelleme sınanmadı.

Model eğitilmedi. Oda seçimi için yalnız görülen referansların profil ortalamalarına uzaklık kullanıldı. Harita dışında eksenler ortak standart sapmaya bölündü. En yakın iki mesafenin göreli farkı kalibrasyonun 10. yüzdeliğini aşmazsa karar askıda. Testte görev etiketi verilmedi. Oda içi sınıflandırma ölçülmedi.

Depo kökünde Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, threadpoolctl 3.6.0. Arşivler yerelde varsa ilk komuta `--offline` eklenebilir.

```bash
d=experiments/fpr-lab/005-kodlu-seritler
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

İki çalıştırmada sonuç CSV'si bayt bayt aynıydı. 004'le ortak 150 satır ve beş test doğrulandı. CSV'de `kod40` ana deney, `kayma40` doğrudan, `uc40` alternatif, `faz40` yanlış okuma. `k_i_j` gerçek i için seçilen j sayısı (0–5). `hareket_dogru6` altı adaylı, `hareket` iki adaylı ölçüm. `genis_fark` her tohumda aynı yapay kontrolü gösterir.

## En yakın çalışmalar

- [Santanu Chattopadhyay, Asian Test Symposium, 2002](https://doi.org/10.1109/ATS.2002.1181709) devre çıkışlarını etkileyen yerel giriş birleşimlerini toplu desenlerle sınar. Burada yalnız tekli ve ikili baskıların gerektirdiği yerel durumları kapsayıp sürekli değerli yankıları geri kuruyoruz.
- [Pagès, Salvi, Collewet ve Forest, Image and Vision Computing, 2005](https://doi.org/10.1016/j.imavis.2005.05.007) yapısal ışıkta komşu şeritlerle konum kodlar. Burada konum biliniyor, hangi müdahaleden okuyacağımızı seçiyoruz. Altı faz tam bir de Bruijn dizisi oluşturmaz. Yerel kodlama biliniyor. Bu deneyde katkı, 004'ün doğrusal olmayan çiftli yankılarını ve kararlarını koruyan hesabı sınamak. İlk olma iddiamız yok.
