# 003 · İki şeridi birlikte susturunca ne değişiyor?

20 Aralık 2026, 21.08 İstanbul (UTC+3) · [Ön plan](plan.md) · [Kod](deney.py) · [Ölçümler](results.csv) · [Testler](test_deney.py) · [Dizin](../)

**İki şeridin etkileşimi oda seçimini iyileştirmedi.** [001](../001-darbe-sirasi/) altı kaynakta %64,08 doğruluk verdi. Etkileşimi ekleyince %63,25'e indik. Aynı türden öteki kaynağı seçme oranı beş bölmede de arttı.

## Fikir ve ölçüm öncesi karar

Bir davula aynı tokadı dört kez attığını düşün. Önce serbestçe titreşsin. Sonra bir şeridine, diğer şeridine ve son olarak ikisine birden basınç uygula. Bir noktada ilk iki müdahale yankıyı ayrı ayrı 2 ve 3 birim değiştiriyorsa birlikte 5 bekleriz. 8 ölçersek fazladan 3 birimlik bir etkileşim var. Bu ek tepki aynı türdeki iki kaynağı ayırabilir mi?

8×8 haritada [001'in](../001-darbe-sirasi/deney.py) sınırlı yayılımını önce yatay sonra düşey, bir kopyada ters sırayla uyguluyoruz. İki son haritanın hücre hücre farkı yankımız. Susturmak, bir satırın veya sütunun değerlerini sıfırlamak anlamına geliyor.

- **T** iki şeridi ayrı ayrı susturmanın yankıda yarattığı değişimlerin toplamı. **B** iki şeridi birlikte susturmanın yarattığı değişim. Her değişim aynı maskesiz girişe göre ölçülüyor.
- **Fark 40** için B−T'yi hücre hücre hesaplıyoruz. Her çiftte bu değerlerin karelerini topluyoruz. Çiftler üzerindeki ortalamanın karekökünü ilk haritanın Öklid normuna bölüyoruz. Boş giriş sıfır kalıyor.
- Satırlar ve sütunlar, bitişik ve bir şerit aralıklı çiftler, üç yayılım sınırı (1/16, 1/8, 1/4) ayrı tutuluyor. Bu 12 sayıyı 001'in 28 sayısına ekliyoruz. **Artı 40** aynı işlemi B+T ile yapıyor. **Birlikte 40** yalnız B'yi, **Tekler 40** yalnız T'yi ekliyor.

[002'de](../002-ters-denge/) ilk üç odanın başarısı, ölçek sabitken yeni adaylarla %93'ten %68'e inmişti. Bu nedenle başarı için Fark 40'ın dört karşılaştırmayı da ortalamada ve en az dörder bölmede geçmesini, ayrıca 001'e göre aynı türden oda hatasını azaltmasını istedik.

## Gözlenen sonuçlar

Altı seçenek açık. Yüzdeler beş bölmenin ortalaması, ± örnek standart sapması. Doğruluk ve makro F1 askıdan önce tüm testleri kapsıyor. Kabul doğruluğu yalnız askıya alınmayanlar üzerinden hesaplandı. Aynı tür hatasının paydası tüm testler.

| Profil | Oda doğruluğu | Makro F1 | Aynı tür hatası | Askı | Kabul doğruluğu |
|---|---:|---:|---:|---:|---:|
| 001 sıralı 28 | 64,08 ± 5,45 | 63,15 | 26,58 | 9,62 | 65,76 |
| **Fark 40** | **63,25 ± 5,62** | **62,31** | **27,54** | **9,38** | **65,61** |
| Artı 40 | 63,875 ± 5,16 | 63,04 | 26,67 | 10,42 | 66,49 |
| Birlikte 40 | 64,04 ± 5,06 | 63,24 | 26,67 | 9,58 | 66,22 |
| Tekler 40 | 63,67 ± 5,35 | 62,81 | 26,67 | 10,88 | 66,25 |
| Yalnız fark 12 | 54,50 ± 2,09 | 53,59 | 27,54 | 9,58 | 56,11 |
| V3 bölgesel 28 | 63,42 ± 3,87 | 62,60 | 25,08 | 11,00 | 65,82 |
| Harita 64 | 59,12 ± 2,26 | 56,57 | 21,79 | 8,83 | 60,74 |
| Rastgele 40, 32 çekiliş ortalaması | 56,43 ± 1,95 | 54,06 | 22,29 | 9,90 | 58,41 |

Fark 40 eksi 001, 101–105 sırasıyla **−0,42 / −0,42 / −1,88 / −0,63 / −0,83** yüzde puan. Eşleşmiş fark −0,83 ± 0,61 puan. Artı 40'a göre −0,625 ± 1,72 puan. Fark 40, 40 bileşenli üç kontrolün her birini yalnız bir bölmede geçti.

### Yeni odalar hangi kararları değiştirdi?

[002'nin](../002-ters-denge/) kontrolünü genişlettik. İlk üç odanın referans ölçeğini dondurduk. Aynı örnekleri yeni üç merkezle birlikte tekrar değerlendirdik. Sayılar beş bölmede toplam 1.200 eski oda testi üzerinden.

| Profil | Önce doğru | Yeni odaya kaybedilen | Bunlardan aynı türdekine giden | İlk üç doğruluğu, önce → sabit ölçek → güncel ölçek |
|---|---:|---:|---:|---:|
| 001 | 1.116 | 300 | 268 (%89,33) | %93,00 → %68,00 → %68,67 |
| Fark 40 | 1.119 | 313 | 287 (%91,69) | %93,25 → %67,17 → %67,75 |

Güncel ölçekle altı oda için toplam 2.400 test kararında aynı türden hatalar 638'den 661'e çıktı. Artışın 13'ü iki hareket kaynağı, 8'i iki ses kaynağı, 2'si iki görüntü kaynağı arasında. Farklı türler arasındaki hata 224'ten 221'e indi. Böylece net 20 doğru karar kaybettik. Örneğin WISDM'in HAR'a gitmesi %37,25'ten %39'a çıktı.

**Yorum ve karar.** Yalnız ek yankıyı kullanınca doğruluk %54,50 oldu. Ancak kareleri toplarken hangi şeritlerin etkili olduğunu ve değişimin yönünü kaybediyoruz. Benzer hareket haritalarında bu ayrıntılar önemli olabilir. Bu açıklama ayrıca sınanmadı. İndisleri 3 farklı iki şeridi aynı anda gören bir hücre yok. Beklendiği gibi bu uzaklıkta en büyük mutlak etkileşim beş bölmede de sıfırdı. Mekanizma yerel ve maliyetli. Ön koşullar karşılanmadığı için bu eklemeyi bırakıyoruz. Yeni bir soruda, sabit boyutla şerit konumunu korumanın hareket çiftindeki karışmayı azaltıp azaltmadığı sınanabilir.

## Düzen, maliyet ve tekrar

[V3 verisi ve bölmeleri](../../fpr/v3/veri.py) aynı sırayla kullanıldı. Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Oda başına 240 referans, 80 kalibrasyon ve 80 test. Görüntüler alan ortalamasıyla, ses (8 kHz, en enerjik 128 ms) ve ivme (20 Hz, 2 s) zaman-frekans haritasıyla hazırlandı. Her harita kendi en büyük değerine bölündü. Ön işleme veri biçimini biliyor. Bölme içinde görüntü test seti, konuşmacılar, çevre sesi kayıt grupları ve hareket katılımcıları ayrıldı. Cihaz ve veri toplama ipuçları kalabilir. Tohumlar örtüşüyor, önceki testler tekrar kullanılıyor. Bu sonuç bağımsız bir genelleme sınaması sağlamıyor.

Model eğitilmedi. Girdi yalnızca görülen odaların referans ortalamalarıyla karşılaştırıldı. Harita dışında her ekseni o ana kadarki referansların standart sapmasıyla ölçekledik. Askı eşiği, ayrı kalibrasyonda en yakın iki mesafenin farkının toplamlarına oranının 10. yüzdeliği. Testte oda bilgisi verilmedi. Burada kaynak odasını seçme ölçüldü. Görev içi sınıflandırma veya ağırlık unutması ölçülmedi.

001 için üç, Fark 40 için maskesiz sonuçlar yeniden kullanılırsa **129** çift sıralı yayılım hesabı gerekir (her sınırda 1 asıl, 16 tek ve 26 çift maske). Deney kodu ayrıca 30 uzak çift hesabı yapıyor ve 001'i bağımsız yeniden hesaplıyor. Fark 40, oda başına 320 bayt ve iki ortak toplam dizisiyle altı odada 2.560 bayt kullanır. Sayaçlar, geçici diziler ve çevrimdışı kalibrasyon hariç. Seçimde oda başına bir mesafe hesaplanır.

Depo kökünde `fpr-lab` dalı, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0. İlk komut eksik arşivleri indirir. Hazır arşivlerle `--offline` eklenebilir. Önbellekli iki CPU çalıştırması yaklaşık 15 ve 16 saniye sürdü. CSV'ler bayt bayt aynıydı.

```bash
d=experiments/fpr-lab/003-cift-susturma
python -B "$d/deney.py" --data data_fpr --output tekrar.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

[CSV](results.csv) her tohum, yöntem ve 2–6 oda adımını ayrı verir. `k_i_j` yukarıdaki sırayla gerçek i için seçilen j sayısıdır (0–5). `once_dogru`, `yeniye_kayip`, `ese_kayip` sabit ölçekli sayımlardır. `uzak_maks_x1e16` uzak çift kontrolünü 10¹⁶ ile çarpar. V3'ten gelen `goruntu`, `ses`, `hareket` yalnızca sonradan iki adayla hesaplanan tanılardır. Altı odalı kararı etkilemezler.

## En yakın çalışmalar

[Tsang, Rambhatla ve Liu, NeurIPS 2020](https://proceedings.neurips.cc/paper_files/paper/2020/hash/443dec3062d0286986e21dc0631734c9-Abstract.html) ArchDetect ile bir modelin tahminindeki özellik etkileşimlerini dört değerlendirmeyle inceliyor. [Horovitz, Folding & Design, 1996](https://pubmed.ncbi.nlm.nih.gov/9080186/) proteinlerde tekli ve çiftli değişimlerin etkilerini karşılaştırıyor. İkisi de yayımlanmış çalışma. Dört ölçümün farkı bilinen bir işlemdir. Burada sınadığımız fikir, bunu sabit yayılımın iki sırası arasındaki fark haritasına uygulayıp şerit uzaklığına göre oda imzası çıkarmak. İlk olma iddiamız yok.
