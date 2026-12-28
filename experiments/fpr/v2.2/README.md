# V2.2 · Sabit operatörler ve sınıf istatistikleri

**Araştırma sorusu**  
Aynı sınıf bilgisi ve karar kuralıyla, altı sabit görüntü işlemi doğru uzmanı seçmeye ne kadar yardım ediyor?

[Denetlenen sonuçlar](sonuc/OZET.md) · [İlk üç deney](gelen/) · [Tekrarlar](tekrar/) · [Ek kontrol planı](KONTROL.md) · [V2.1](../v2.1/)

**Kapsam.** V2.2, V2.1’in karşılaştırma koludur. Ayrı bir sinir ağı eğitmeden sınıf ortalamalarını ve ortak kovaryansı veriden kestiriyoruz. Bu, düzenlileştirilmiş doğrusal ayırma analizi (LDA) ile denetimli öğrenmedir. İlk hipotezdeki “yönlendiricide hiçbir makine öğrenmesi algoritması kullanma” koşulunu karşılamaz. Ön deneyde ayrıca ortak bir ağ eğitiliyor.

## En önemli bulgu

Bir görüntü bir piksel sağa kaydığında altı işlem kullanan yöntem, aynı boyuttaki rastgele Fourier özelliklerini (RFF) **31,28 puan** geçti. İki kola da aynı ön işlemi uygulayınca fark **0,61 ± 0,73 puana** indi. Üç tohumdaki farklar +1,04, +1,03 ve −0,23 puandı. Ön işleme duyarlılığı hesaba katmadan bu avantajın tamamını altı işleme bağlayamayız.

### Aynı LDA kararıyla doğru görev oranı (%)

| LDA girdisi | Temiz | Gürültü | Parlaklık | 1 piksel sağa | 5° fark | 50 görev |
|---|---:|---:|---:|---:|---:|---:|
| Piksel | 80,37 | 71,34 | 78,05 | 28,73 | 59,45 | 58,16 |
| RFF, 304 boyut | 86,72 | 79,43 | 46,65 | 38,96 | 65,04 | 70,55 |
| Altı işlem, 304 boyut | 88,00 | 78,15 | 78,75 | 70,24 | 72,80 | 75,49 |
| Ön işlem + piksel | 77,05 | 63,74 | 76,79 | 75,85 | 60,92 | 57,14 |
| Ön işlem + RFF | 85,81 | 72,98 | 85,58 | 84,57 | 64,77 | 68,59 |
| Ön işlem + altı işlem | 86,68 | 67,78 | 86,28 | 85,19 | 71,03 | 72,84 |

Ön işlem, her görüntünün en küçük değerini çıkarır, parlaklık ağırlıklı merkezi tam piksele yuvarlayarak dairesel öteleme yapar ve vektörün normunu 4’e getirir. Eğitim ve testte aynı işlemi kullanırız. Kayma sınamasında yalnız test girdisi sağa bir piksel ötelenir ve soldaki boş sütun sıfırla doldurulur. Dairesel öteleme, görüntüden taşan kısmı karşı kenara getirir. Bu işlem ile sıfır dolgulu sınama farklıdır.

- **Temiz testte** altı işlem, piksel + LDA’ya 7,63 puan ve RFF + LDA’ya 1,28 ± 0,39 puan ekledi. FeCAM benzeri kol %89,78 ile daha yüksek çıktı.
- **Ön işlem her koşula yaramadı.** Altı işlemde kayma başarısı %70,24’ten %85,19’a yükseldi. Gürültü başarısı %78,15’ten %67,78’e düştü. Sadece piksel ve ön işlem bile kaymada %75,85 aldı.
- **Yakın görevlerde** 0° ile 5° MNIST ayrımında altı işlem %72,80, RFF %65,04 aldı. Aynı ön işlem uygulandığında altı işlemin farkı +6,25 ± 0,16 puan kaldı. Döndürme sırasında oluşan ara değerler bir ipucu olabilir. Eşit olasılıklı iki göreve aynı girdiler verildiğinde bütün kollar beklenen %50’de kaldı.
- **50 görevde** FeCAM benzeri kol %82,15 ile altı işlemin %75,49 sonucunu geçti. Görevlerle birlikte veri kaynakları ve sınıf yapısı da değişti.
- **Kaynak ve görev farklı ölçülerdir.** Temiz 15 görevde altı işlem 5.797 görüntünün 5.783’ünde doğru kaynağın bir uzmanını seçti (%99,76). Tam görev eşleşmesinde, her göreve eşit ağırlık verince sonuç %88,00. Uzmanların nihai sınıf tahminlerini bu deney ölçmüyor.

[On yöntemin sonuçları, belirsizlikleri ve eşleştirilmiş farklar](sonuc/OZET.md) · [Her tohum](sonuc/tohum.csv) · [Görev başına isabet sayıları](sonuc/gorev.csv)

## V2.1’den ne değişti?

V2.1'de 15 görev için her görevden sekiz rastgele görüntü saklayan ve işlemleri doğrulamayla seçen yöntem %68,31 aldı. V2.2’de altı işlem baştan sabit. Artık her görevin içindeki sınıf etiketlerini de kullanıyoruz. Görev içindeki iki sınıfı aynı ortalamada birleştirmiyoruz. Her sınıfı ayrı özetleyip en yüksek puanlı sınıfın bağlı olduğu görevi seçiyoruz. Bu nedenle %68,31 ile %88,00 arasındaki farkı doğrudan operatör kazancı olarak sunmuyoruz.

Altı işlem gradyan büyüklüğü (64), Fourier genliği (40), gradyanın Fourier genliği (40), kütle merkezine kaydırma (64), ortalaması çıkarılıp normalize edilen piksel vektörü (64) ve merkeze kaydırılmış yön histogramı (32) üretir. Birleşim 304 boyutludur. Rastgele Fourier kolunda 152 rastgele izdüşümün sinüs ve kosinüsleri toplam 304 boyut verir. Eşit boyut, eşit hesap veya bellek maliyeti sağlamaz.

Sınıf merkezi $\mu_c$, düzenlileştirilmiş ortak sınıf içi kovaryans $C$ ve özellik vektörü $z$ için sınıf puanı

$$s_c(z)=z^\top C^{-1}\mu_c - \tfrac12\mu_c^\top C^{-1}\mu_c.$$

Kod ters matris kurmak yerine doğrusal sistem çözer. Kazanan sınıfın görev numarasını döndürür. Kayıtları güncellemeye devam etmek için 30 merkez ve simetrik saçılımın sadece üçgen kısmı bile 30 × 304 + 304 × 305 / 2 = **55.480 sayı** tutar. V2.1'in sekiz örnekli kolunda 7.680 piksel değeri ve seçilen işlem kimlikleri vardır. Bunlar kuramsal durum hesaplarıdır. Sayaçlar, sınıf eşlemesi, RFF matrisi, tam matris saklama ve geçici bellek bu sayılara dahil değildir. Gönderilen kodun büyüme döngüsü her adımda geçmiş eğitim verilerini tekrar okur.

## Hangi sonuç hangi betikten geldi?

| Gönderilen dosya | Ne ölçüyor? | Nasıl okunmalı? |
|---|---|---|
| [on_deney.py](gelen/on_deney.py) · [çıktı](gelen/on_deney_cikti.txt) | Beş görevlik dizilerde aday sayısının ve ortak gövde değişiminin etkisi | [Ön deney incelemesi](ON_DENEY.md). Gelecek görevlerin ve eski görevlerin eğitimine erişen tanısal hesaplar içerir. |
| [guclu_yontem.py](gelen/guclu_yontem.py) · [çıktı](gelen/guclu_yontem_cikti.txt) | Sabit altı işlem, 304 ve 328 boyutlu RFF, ön işlem + RFF | Aynı LDA hesabını kullanır. Büyüme eğrisi her aşamayı baştan hesaplar. |
| [egitimsiz_rakipler.py](gelen/egitimsiz_rakipler.py) · [çıktı](gelen/egitimsiz_rakipler_cikti.txt) | Altı işlem ile altı kıyas yöntemi | İlk sürümde testten ayar seçimi var. Dosya adı gönderildiği gibi korundu. |

[Gelen dosyaların parmak izleri](GELEN.sha256) · [Yeniden çalıştırma çıktıları](tekrar/)

### Ayar seçimindeki sorun ve ek kontrol

Gönderilen rakip betiğinde 118. satır, bazı rakiplerin ayarlarını ilk tohumun temiz testindeki başarıyla seçiyor. 120. satırda az veri için her tohumun en iyi test değeri alınıyor. Bu seçim test sonuçlarını iyimser gösterebilir. Gönderilen betikleri ve metinleri olduğu gibi sakladık.

[Kontrol kodu](kontrol.py) ayarlanabilir rakiplerin adaylarını sadece geliş anındaki yeni görev doğrulamasında puanlar. Ortak ayarı seçtikten sonra test sonuçlarını hesaplar. Az veride 20 eğitim ve 5 doğrulama örneği vardır. İlk deneydeki ön işlem + RFF koluna aynı ön işlemin piksel ve altı işlem sürümlerini ekledik. [Ayar kayıtlarında](sonuc/ayar.csv) tüm adaylar görülebilir. Bu ek kontrol yeni bir test kümesi sağlamıyor. Hesaplama, daha önce sonuçları görülen veriler üzerinde yapıldı.

Ana akışta FeCAM benzeri kolun ayarı 0,3’ten 1’e geçti. Temiz test sonucu yaklaşık %90,2’den %89,78’e, parlaklık sonucu %60,5’ten %31,32’ye değişti. Bu fark, tek bir ayarın sonuçları ne kadar etkileyebileceğini gösteriyor. Yöntem adları makalelerin sade uyarlamalarını ifade eder. Yazarların tam uygulamalarıyla doğrudan bir üstünlük kıyası yapılmadı.

## Tekrar çalıştırma

Depoda bu klasör ile [V2.1](../v2.1/) yan yana durmalıdır. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve PyTorch 2.8.0+cpu kullandık. İlk çalıştırmada V2.1'in veri yükleyicisi eksik verileri indirir ve özetlerini doğrular. Aşağıdaki komutları bu klasörden çalıştırın.

```bash
python -m pip install -r requirements.txt
python denetle.py
python kontrol.py --veri veri --cikti yerel_sonuc
python denetle.py --sonuc yerel_sonuc --yaz
```

Gönderilen betikleri de tekrar çalıştırmak için PyTorch ön deneyde gereklidir. Yalnızca tek bir betik için son komutta `hepsi` yerine dosya adını uzantısız yazabilirsiniz.

```bash
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python tekrar.py hepsi
```

[tekrar.py](tekrar.py) hesaplanan satırları gönderilenlerle karşılaştırır. [denetle.py](denetle.py) kaydedilmiş tekrarları, gelen dosyaların bütünlüğünü, ayar seçimini, 3.870 görev kaydını, 240 son ölçümü ve özdeş girdi sınamasını denetler. Süreler farklı bilgisayarlar arasında karşılaştırılmaz.

Üç betik de başarıyla tamamlandı. Güçlü yöntem ve rakipler için toplam 59 sonuç satırı yazdırılan hassasiyette aynı çıktı. Ön deneydeki en büyük mutlak fark 0,10 puandı. Ek kontrolün iki çalıştırması aynı üç CSV dosyasını üretti.

## Sınırlar ve ilgili çalışmalar

- Veri bölümü ve görev sırası sabittir. Üç tohum rastgele izdüşümü, az veri alt kümesini veya gürültüyü değiştirebilir. Sabit bir kolun üç kez aynı sayıyı vermesi bağımsız doğrulama sağlamaz. Sonuçlar bu görev sırası ve bu bölmeyle sınırlıdır.
- V2.1 yükleyicisi MNIST ve Fashion-MNIST'in resmî test havuzlarını yeniden böler. Bu sonuçlar standart eğitim/test protokolündeki makale puanlarıyla doğrudan kıyaslanamaz.
- Bundan sonraki ayırt edici deney aynı bütçeyle, yeni veri bölmeleri ve farklı görev sıralarında, ön işlemin taban çıkarma, öteleme ve normalizasyon bileşenlerini tek tek kapatmaktır.
- [Rios ve Itti](https://arxiv.org/abs/2011.04783) prototiplerle görev seçimini, [Hayes ve Kanan](https://arxiv.org/abs/1909.01520) çevrimiçi LDA’yı ele alır. [RanDumb](https://arxiv.org/abs/2402.08823) rastgele Fourier özellikleriyle ortak kovaryanslı bir karar kullanır. Bu deneyde bu aileye sabit görüntü işlemleriyle kontrollü bir karşılaştırma ekledik.
- [FeCAM](https://proceedings.neurips.cc/paper_files/paper/2023/hash/15294ba2dcfb4521274f7aa1c26f4dd4-Abstract.html) ve [RanPAC](https://proceedings.neurips.cc/paper_files/paper/2023/hash/2793dc35e14003dd367684d93d236847-Abstract-Conference.html) diğer kıyaslara esin verdi. Karar kuralının ilk kez geliştirildiği iddiasında bulunmuyoruz.
