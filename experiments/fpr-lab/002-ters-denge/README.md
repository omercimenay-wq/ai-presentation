# 002 · İki denge kuralı ters yönü gösterirse

20 Aralık 2026 · 18.01 İstanbul · [Ölçüm öncesi plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Dizin](../)

**Hipotez desteklenmedi.** İki tepkinin aynı yerde ters düşmesine baktığımızda doğru odayı %57,92 oranında seçtik. Konum eşleşmesini kaldıran kontrol %61,00 ile beş bölmenin tamamında daha iyiydi.

## İki denge arasındaki fark

Bir masanın dört köşesinde su dolu kaplar olsun. Bir köşegendeki iki kaptan eşit miktarda su alıp diğer iki kaba paylaştırıyoruz. Her satırın ve sütunun toplamı sabit kalıyor. İlk kopyada köşegenlerin toplamlarını, ikinci kopyada çarpımlarını eşitlemeye çalışıyoruz.

Bir köşegende 0,8 ve 0,1 litre, diğerinde 0,4 ve 0,4 litre olsun. İlk taraf toplamda önde (0,9 > 0,8), çarpımda geride (0,08 < 0,16). İlk kural o taraftaki her kaptan 0,025 litre alıyor, ikincisi her birine yaklaşık 0,047 litre ekliyor. Bu ters yönlü yankının, tek bir sivri tepe ile iki orta boy tepeyi ayırmaya yardım edeceğini düşündük.

Üst sıraya a, b ve alta c, d dersek a ve d'den alınan işaretli miktarlar toplam kuralında `T = (a+d−b−c)/4`, çarpım kuralında `U = (ad−bc)/(a+b+c+d)`. Negatif işaret ters akıştır. İlkinde kap boşalınca durulur. Tümü boşsa iki tepki sıfırdır.

## Ölçümden önce belirlenen karşılaştırma

Her 8×8 haritada dört bölge var. Her bölgede (1,1), (1,2), (2,1) satır ve sütun aralıklarında tüm dikdörtgenleri ayrı kopyalarda yokladık. Ortak 28 sayı, dört bölgenin büyüklüğü ve her bölge ile aralıktaki iki aktarımın kareli ortalama kökleri. Tüm bileşenleri girişin kareli ortalama köküne böldük. Boş giriş sıfır kalır.

- **Ters 40** her bölge ve aralık için `√ortalama(max(−T×U, 0))` ekliyor. Aynı dikdörtgenin iki zıt tepkisini okuyor.
- **Bağımsız 40** aynı ölçümleri kullanıyor. Bir bölge ve aralık içinde her T'yi her U ile eşit sıklıkta eşleştiriyor. Böylece tek tek değerler korunurken aynı yerde oluşma şartı kalkıyor.
- **Mutlak 40** konumu koruyor, iki yönü de `√ortalama(|T×U|)` ile sayıyor.

Başarı için Ters 40'ın bu iki kontrolü ve Ortak 28'i altı odada ayrı ayrı hem ortalamada hem en az dört bölmede geçmesini istedik.

## Sonuçlar

Yüzdeler beş bölmenin ortalamaları. Doğrulukta ± örnek standart sapması verildi. Askı öncesi bütün örnekler doğruluk ve makro F1'e girer. Kabul sütunu yalnızca askıya alınmayanlardaki doğruluktur.

| Yöntem | Oda doğruluğu | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|
| [001 sıralı 28](../001-darbe-sirasi/) | 64,08 ± 5,45 | 63,15 | 9,62 | 65,76 |
| V3 bölgesel 28 | 63,42 ± 3,87 | 62,60 | 11,00 | 65,82 |
| Doğrudan harita 64 | 59,12 ± 2,26 | 56,57 | 8,83 | 60,74 |
| Rastgele 40, 32 çekilişin ortalaması | 56,43 ± 1,95 | 54,06 | 9,90 | 58,41 |
| Yalnız ters tepki 12 | 33,42 ± 4,90 | 33,26 | 12,12 | 34,02 |
| Ortak 28 | 57,62 ± 4,09 | 56,52 | 9,62 | 58,90 |
| Bağımsız 40 | 61,00 ± 3,77 | 60,70 | 11,08 | 63,09 |
| Mutlak 40 | 56,79 ± 3,64 | 55,76 | 9,50 | 58,56 |
| **Ters 40** | **57,92 ± 5,40** | **56,97** | **10,38** | **59,63** |

Ters 40'ın eşleşmiş farkı Bağımsız 40'a karşı −3,08 ± 2,39 puan. 101–105 sırasıyla farklar −5,63 / −1,04 / −5,00 / −3,54 / −0,21 puan. Ortak 28'e göre +0,29 ± 1,97 ve Mutlak 40'a göre +1,13 ± 2,72 puan kazandı. İkisini de yalnız üç bölmede geçti.

### Altı seçenek açıkken hangi kaynaklar karıştı?

| Gerçek kaynak | 001 sıralı | Bağımsız 40 | Ters 40 | Ters 40'ın en sık yanlış seçimi |
|---|---:|---:|---:|---|
| Fashion-MNIST · kıyafet | 87,50 | 77,75 | 77,25 | ESC-10 %8,50 |
| FSDD · konuşulan rakam | 62,25 | 75,25 | 73,25 | ESC-10 %26,50 |
| UCI HAR · telefon ivmesi | 56,25 | 50,25 | 37,75 | WISDM %41,75 |
| Kuzushiji-MNIST · Japon karakteri | 92,25 | 67,00 | 67,75 | Fashion %23,50 |
| ESC-10 · çevre sesi | 36,50 | 45,50 | 42,25 | FSDD %41,75 |
| WISDM · telefon ivmesi | 49,75 | 50,25 | 49,25 | HAR %29,50 |

Ters 40, 001'e göre iki seste de ilerledi. Bağımsız 40 iki seste de Ters 40'ı geçti. En büyük kayıp HAR'da, bağımsız eşleştirmeye göre 12,50 puan. Bu yüzden ses kazancını yerel tersliğe bağlayamıyoruz.

### İlk üç oda neden geriledi?

Üçüncü adımdaki ölçekleri dondurup önce yalnız aday ekledik. Sonra altı odanın referanslarından gelen ölçeği kullandık. Aynı eski örneklerdeki doğruluklar şöyle değişti.

| Profil | Üç oda | Altı oda, ilk ölçek | Altı oda, güncel ölçek |
|---|---:|---:|---:|
| 001 sıralı | 93,00 | 68,00 | 68,67 |
| Ters 40 | 90,17 | 60,50 | 62,75 |

001'de yeni adaylar 25,00 puan götürdü. Ölçek güncellemesi 0,67 puanı geri getirdi. Bu sırayla ölçtüğümüzde 24,33 puanlık düşüşü açıklayan baskın etki yeni rakipler. Bu sonuç ağırlık unutmasını ölçmüyor.

### Sınır ve karar

Sonradan [denetlediğimiz](test_deney.py) 16 ikili köşe deseninin hiçbirinde ters tepki oluşmadı. Çarpımlar farklıysa bir köşegen iki tane 1 içerir, dolayısıyla toplamı da daha yüksektir. Bu yüzden satranç tahtası ile düz yüzeyin yalnız ters tepkileri aynı olur.

Gerçek [referanslarda](referans.csv) ek 12 bileşenin %52,38'i Ters 40'ta, %87,84'ü Bağımsız 40'ta sıfırdan farklıydı. Ters 40'ın ek bölümünün tamamı 7.200 referans kullanımının yalnız 77'sinde sıfırdı. Seyreklik olası bir etken, tek başına neden olduğunu gösteremedik. Bu tanı sonradan eklendi, kuralı değiştirmedi.

**Karar.** Aynı konumdaki tersliği önceliklendirmeyi bırakıyoruz. Sonraki olası soru, aynı türden yeni bir oda eklenince eski kararların ne kadarının doğrudan o odaya geçtiği. 001'deki aday etkisi bunu ölçek ayarıyla uğraşmaktan daha açıklayıcı kılıyor.

## Veri, maliyet ve tekrar

[Veri kaynakları ve hazırlık](../../fpr/v3/) 001 ile aynı. Tablodaki sırayla her oda için 240 referans, 80 kalibrasyon ve 80 test örneği alındı. Konuşmacı, kaynak kayıt ve hareket katılımcıları bölme içinde ayrıldı. Görüntü alan ortalamasıyla, ses ve hareket zaman-frekans dönüşümüyle hazırlandı. Ön işleme biçimi biliyor. Kaynak veya cihaz ipuçları kalabilir. Beş bölme örtüşüyor ve eski testler kullanıldı. Bu bağımsız doğrulama sağlamıyor.

Model eğitilmedi. O ana kadar görülen odaların referans ortalamaları arasında en yakın olanı seçtik. Harita dışında uzaklıklar görülen referansların eksen sapmalarıyla ölçeklendi. Askı eşiği ayrı kalibrasyondaki en yakın iki uzaklığın göreli farkının 10. yüzdeliğinden geldi. Test etiketi sadece puanlamada kullanıldı. Görev içi sınıflandırma ölçülmedi.

Her haritada 84 dikdörtgen ve her birinde iki aktarım var. Bağımsız kontrol tüm çiftlerin sonucunu pozitif ve negatif kısım ortalamalarıyla doğrusal sürede hesaplar. 40 bileşende oda başına 320 bayt, iki toplam dizisiyle altı odada 2.560 bayt ve altı uzaklık hesabı gerekir. Sayaçlar, geçici diziler ve çevrimdışı kalibrasyon bu hesaba dahil değil.

Depo kökünde `fpr-lab` dalında Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0 kullanıldı. İlk komut eksik arşivleri indirir. Arşivler hazırsa `--offline` eklenebilir.

```bash
python -B experiments/fpr-lab/002-ters-denge/deney.py --data data_fpr --output tekrar.csv --reference-check referans_tekrar.csv
cmp tekrar.csv experiments/fpr-lab/002-ters-denge/results.csv
cmp referans_tekrar.csv experiments/fpr-lab/002-ters-denge/referans.csv
python -B experiments/fpr-lab/002-ters-denge/test_deney.py -v
```

[CSV](results.csv) her tohum, yöntem ve adımı ayrı verir. Altı odada `k_i_j` gerçek i için seçilen j sayısıdır (0–5). `sabit_ilk_uc` ilk ölçekli doğruluğu, `aday_farki` ve `olcek_farki` ardışık puan değişimlerini gösterir.

## Yakın çalışmalar

En yakın doku yaklaşımı [Portilla ve Simoncelli, International Journal of Computer Vision, 2000](https://www.cns.nyu.edu/~eero/ABSTRACTS/portilla99-abstract.html). Komşu konum, yön ve ölçeklerde dalgacık tepkilerinin ortak istatistiklerini doku sentezinde kullanıyor. [VanderWeele ve Knol, Epidemiologic Methods, 2014](https://doi.org/10.1515/em-2013-0005) toplamsal ve çarpımsal etkileşimin farklı sonuç verebildiğini gösteriyor. [Diaconis ve Sturmfels, The Annals of Statistics, 1998](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Diaconis/Diaconis8.pdf) satır ve sütun toplamlarını koruyan tablo hareketlerini incelemişti.

Buradaki deneme bu fikirleri aynı dört köşedeki ters aktarımı ölçmek için birleştiriyor. Çarpım tepkisi özünde toplamla ölçeklenmiş 2×2 determinanttır. Özgünlük iddiamız sınırlı. Sınanan katkı bu tepkiyi toplamsal tepkiyle konum konum eşleştirmenin oda seçiminde sağladığı ek bilgi.
