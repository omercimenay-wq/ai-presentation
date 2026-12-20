# 004 · Ek yankı hangi tarafa kayıyor?

21 Aralık 2026 · 00.06 İstanbul · [Ölçüm öncesi plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Testler](test_deney.py) · [Dizin](../)

**Altı oda açıkken hareket kaynağını doğru seçme oranı [003](../003-cift-susturma/) ile %51,25, yeni profille %55,63 oldu.** Kazanç beş bölmede de görüldü. Ek 300 hareket penceresinde fark +3,00 puandı. Daha basit V3 bölgesel profili bu iki sınamada da önde kaldı.

## Fikir ve öngörü

Bir davula tokat atarken yüzeyin iki şeridini önce tek tek, sonra birlikte bastıralım. İki parmağın birlikte çıkardığı fazladan yankı, tekli etkilerin yoğunlaştığı yerden ne kadar uzakta? Örneğin tekli etkiler soldan 2. şeritte, ek yankı 5. şeritte yoğunlaşıyorsa kayma +3. İkisi birlikte bir şerit sağa giderse fark yine +3.

1. [001'in](../001-darbe-sirasi/) yatay ve düşey yayılımını iki sırada uygula. İki son haritanın farkı yankı. Bir şeridi susturmak için o satırı ya da sütunu sıfırla.
2. [003'teki](../003-cift-susturma/deney.py) gibi, maskesiz yankıya göre iki tekli değişimi topla (T). İki şeridi birlikte susturduğunda ölçülen değişim B olsun. Ek yankı B−T'dir.
3. Her şerit çiftinin orta noktasına bir ağırlık koy. B−T haritasının kareler toplamıyla ağırlıklandırılmış ortalama konum **E**, T ile aynı hesabın sonucu **S** olsun. İki konumu da haritanın ortasına göre ölç. Enerji giriş enerjisinin 10⁻²⁴ katını aşmıyorsa o merkezi sıfır kabul et.
4. 003'ün toplam güç ölçüsünü **E−S** ile değiştir. İki eksen, iki şerit aralığı (1 ve 2), üç aktarım sınırı (1/16, 1/8, 1/4) için 12 kayma çıkar. 001'in aynı 28 sayısına ekle.

003'te aynı türdeki 23 ek hatanın 13'ü hareket çiftindeydi. [Planda](plan.md) başarı için HAR ve WISDM doğruluğunun 003'ü, E+S'yi ve karışık konumu ayrı ayrı ortalamada ve en az dörder bölmede geçmesini, ayrıca 003'e göre karşılıklı karışmanın azalmasını istedik. Devam için genel doğruluk 001'in altına inmemeli ve ek hareket sınamasında 003 geçilmeliydi.

## Sonuçlar

Yüzdeler beş bölmenin ortalaması, ± örnek standart sapması. **Her sütunda altı aday açık.** Hareket sütununda doğru kaynak gerekir. HAR örneğinin WISDM'e gitmesi bir hatadır. Genel ve makro F1 sütunları altı kaynağı kapsar. Askı öncesi tüm kararlar sayıldı.

| Profil | Hareket | Ek hareket | Genel | Makro F1 |
|---|---:|---:|---:|---:|
| **Kayma 40, E−S** | **55,63 ± 1,93** | **53,33** | **64,92 ± 4,15** | **63,88** |
| 003 güç 40 | 51,25 ± 5,48 | 50,33 | 63,25 ± 5,62 | 62,31 |
| Toplam 40, E+S | 51,00 ± 3,44 | 51,67 | 63,92 ± 4,45 | 62,77 |
| Karışık konum 40 | 51,98 ± 4,19 | 51,76 | 64,05 ± 4,65 | 63,12 |
| Yalnız E ekli 40 | 51,75 ± 3,63 | 52,00 | 64,04 ± 4,26 | 62,90 |
| Yalnız S ekli 40 | 49,63 ± 5,01 | 51,33 | 62,21 ± 4,95 | 60,92 |
| Yalnız kayma 12 | 29,38 ± 4,24 | 24,33 | 29,33 ± 1,40 | 28,07 |
| 001 sıralı 28 | 53,00 ± 5,05 | 50,67 | 64,08 ± 5,45 | 63,15 |
| V3 bölgesel 28 | 56,75 ± 4,43 | 60,00 | 63,42 ± 3,87 | 62,60 |
| Doğrudan harita 64 | 44,00 ± 2,78 | 50,67 | 59,13 ± 2,26 | 56,57 |
| Rastgele izdüşüm 40 | 40,85 ± 2,32 | 46,43 | 56,43 ± 1,95 | 54,06 |

Karışık kontrolde E ve S için şerit konumlarını aynı şekilde karıştırdık. Enerjiler ve eşleşmeleri korundu. İki rastgele kontrolün her birinde 32 çekilişin puanları ortalandı. En iyi çekiliş seçilmedi.

**Mekanizma ölçütleri karşılandı.** Hareket doğruluğunda Kayma 40'ın 003'e farkı 101–105 sırasıyla +6,875 / +0,625 / +10 / +0,625 / +3,75 puan. Eşleşmiş fark +4,38 ± 4,07 puan. E+S'ye karşı +4,63 ± 2,48, karışık konuma karşı +3,64 ± 2,47 puan. Üç karşılaştırmada da beş kazanım var.

- Ana harekette 800 karardan doğru olanlar 410'dan 445'e çıktı. HAR → WISDM sayısı 148'den 125'e, WISDM → HAR sayısı 156'dan 147'ye indi. Karşılıklı hata %38'den %34'e, başka tür seçimi %10,75'ten %10,38'e indi.
- Ek harekette fark +3,00 ± 5,70 puan. HAR'da 11 doğru karar kazanırken WISDM'de 2 kaybettik. 101'de toplam fark −6,67 puandı. Genel doğrulukta 001'e fark yalnız +0,83 ± 1,71 puan. Beş bölmede üç kazanım, bir eşitlik, bir kayıp var.
- Kayma 40'ta ilk üç odanın doğruluğu üçten altı adaya geçince %92,67'den %70,42'ye indi. 003'te %93,25'ten %67,75'e inmişti. Kayma 40'ın altı odada askısı %9,58, kabul edilenlerde doğruluğu %66,53.

**Karar.** Göreli konumu araştırmaya devam edeceğiz. İki etki birlikte yer değiştirince ortak hareketin çıkarılması işe yaramış olabilir. Ancak iki ucu eşit güçlü bir alanla yalnız ortası güçlü bir alan aynı merkezi verir. Kayma tek başına zayıf ve pahalı. V3 hareket çiftinde daha başarılı. Genel üstünlük iddiası için kanıt yetersiz. Takip sorusu, aynı göreli ölçümü tekli şerit maskeleriyle daha az işlemde koruyup koruyamayacağımız.

## Veri ve maliyet

[V3 bölmeleri](../../fpr/v3/veri.py) sırasıyla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Kaynak başına 240 referans, 80 kalibrasyon ve 80 test. Biçim bilgisi ön işlemede var. Görüntüde alan ortalaması, seslerde en enerjik 128 ms, ivmede 2 s kullanıldı. Zaman serileri zaman-frekans haritasına çevrildi. Tüm 8×8 haritalar kendi tepesine bölündü.

Bölme içinde görüntü testleri, konuşmacılar, çevre sesi kayıt grupları ve hareket katılımcıları referanslardan ayrıldı. Eski testler tekrar kullanılıyor. Ek testte aynı hareket test kişilerinden her tohum, kaynak ve etkinlik için 10 pencere alındı. Bu dalın beş özgün bölmesindeki tüm indeksler ve HAR'da örtüşebilen komşular dışlandı. Ek pencereler de tekrar kullanılmadı. Kişiler tohumlar arasında örtüşebilir. Cihaz etkileri kalabilir. Ek sınama yeni bir koleksiyona aktarımı kanıtlamaz.

Hiçbir model eğitilmedi. Görülen referansların oda ortalamalarından en yakını seçildi. Harita dışında eksenler ortak standart sapmaya bölündü. Askı eşiği ayrı kalibrasyonda en yakın iki uzaklığın göreli farkının 10. yüzdeliği. Testte görev bilgisi kullanılmadı. Oda seçimi ölçüldü. Görev içi sınıflandırma ölçülmedi.

Kayma 40 oda başına 320 bayt, iki ortak toplam dizisiyle altı odada 2.560 bayt ve altı mesafe hesabı gerektirir. Sayaç ve geçici diziler hariç. Her sınırda 1 asıl, 16 tek ve 26 çift maskeli harita var. Üç sınırda 129 çift sıralı yayılım gerekir. Kod, karşılaştırma için 001'in 3 hesabını ayrıca yapar. Konumu okumak 003'e yeni maske eklemiyor. Önbellekli iki CPU çalıştırması 54 ve 52 saniye sürdü. İki CSV bayt bayt aynıydı.

## Yakın çalışmalar

- [Bailey, Monthly Notices of the Royal Astronomical Society, 1998](https://academic.oup.com/mnras/article-pdf/301/1/161/18540562/301-1-161.pdf) yıldızları ayırt etmek için ışık merkezinin dalga boyuyla değişimini ölçüyor. Burada referans, tekli müdahalelerin toplam yankısı.
- [Mukuta, Ushiku ve Harada, ICCV Workshops, 2017](https://openaccess.thecvf.com/content_ICCV_2017_workshops/papers/w18/Mukuta_Spatial-Temporal_Weighted_Pyramid_ICCV_2017_paper.pdf) konumu koruyan düşük dereceli uzamsal özetler kullanıyor. [Tsang, Rambhatla ve Liu, NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/443dec3062d0286986e21dc0631734c9-Abstract.html) özellik etkileşimlerini model tahminleri üzerinden inceliyor. Merkez ve etkileşim hesabı biliniyor. Buradaki deneme, sabit yayılımda ek ve tekli yankı merkezlerinin farkını kaynak seçimi için sınamak. İlk olma iddiamız yok.

## Tekrar

Depo kökünde `fpr-lab` dalı, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0. İlk komut eksik arşivleri indirir. Hazırsa `--offline` eklenebilir.

```bash
d=experiments/fpr-lab/004-yanki-kaymasi
python -B "$d/deney.py" --data data_fpr --output tekrar.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

[CSV](results.csv) her tohum, yöntem ve 2–6 oda adımını verir. `k_i_j` gerçek i için seçilen j sayısı (0–5), `ek_i_j` ek hareket sayımı. `hareket_dogru6` ana ölçüt, `ek_dogru6` ek sınama. V3'ten gelen `hareket` sütunu yalnız iki adaylı tanıdır. Kod 003 ile ortak beş kontrolün 125 satırını karşılaştırır.
