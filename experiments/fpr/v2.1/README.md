# V2.1 · Görev kimliği gizliyken uzman seçimi

[Sürüm dizini](../) · [PDF raporu](Gorev_Yonlendirme_Raporu.pdf) · [Tablolar](SONUCLAR.md) · [Ana CSV](sonuc/ana_tablo.csv) · [R matrisleri](sonuc/R/) · [Matris görüntüleyicisi](Gorev_Matrisleri.html)

[Ölçüm planı](OLCUM.md) · [Seçici](secici.py) · [Karşılaştırmalar](rakip.py) · [Denetim](DENETIM.txt)

Matrisleri senaryo, yöntem ve tohuma göre incelemek için HTML dosyasını indirip tarayıcıda açabilirsin. Çalıştırma komutlarının başlangıç dizini depo içinde `experiments/fpr/v2.1/` klasörüdür.

Bu paket, parametre izolasyonu altında yönlendiriciyi tek başına değerlendirir. Görevler sırayla gelir. Testte tek görüntüden bir uzman kimliği seçilir. Uzmanın iç sınıflandırması ve uzman ağırlıklarının unutması ölçülmez.

## Ana sonuç

![Görev sayısı arttıkça altı yöntemin doğruluğu](sonuc/grafikler/ana_ornek_8.png)

15 görev tamamlandığında gerçek örnekler kullanan seçici, görev başına sekiz örnekle %68,31 ± 2,81, yirmi örnekle %76,85 ± 0,09 makro doğruluk aldı. Aynı gerçek örnekleri kullanan ham piksel tabanına göre fark sırasıyla +3,93 ± 1,60 ve +3,22 ± 0,69 puan oldu. Sekiz örnekli seçici ile aynı örneklere erişen sıralı MLP arasındaki eşleşmiş fark +12,41 ± 1,79 puan. Otokodlayıcıya göre fark −8,75 ± 2,93 puan. Yirmi örnekte otokodlayıcıya göre fark −0,22 ± 0,13 puan. Üç tohumun her birinde otokodlayıcı öndeydi.

K-ortalama kontrolü sekiz referansta rastgele örnekli seçicinin 14,11 ± 2,93 puan, yirmi referansta 9,80 ± 0,21 puan önünde. Önceden belirlediğimiz 2 puanlık küçük fark eşiği iki durumda da aşıldı. **Yalnız gerçek örnekli kol eğitimsiz tanımına uyuyor.** K-ortalama kullanımı ayrı bir kümeleme deneyi. Aynı merkezlerle yalnız piksel kullanmaya göre operasyon eklemek sekiz merkezde −0,99 ± 0,31 puan, yirmi merkezde +0,12 ± 0,07 puan değiştirdi. İlk araştırmanın yüksek doğruluğunu sadece işlem bankasına bağlayamayız.

### Bulguların yorumu

- 15 görevde 8 rastgele örnekle kaynak hatası 389,33’ten 136,00’ya indi. Kaynak doğruyken yanlış göreve gitme 1.695,00’dan 1.727,33’e yükseldi. Bunlar üç tohumun toplam hata sayılarının ortalamasıdır. Kazancın önemli bölümü kayıt kaynağını ayırt etmekten geliyor. Bu sonucu tüm benzer görevlerin daha iyi ayrıştığı şeklinde genellememeliyiz.
- 50 görevde 8 gerçek örnekli seçici %53,21 ± 2,56, aynı örnekli tekrarlı MLP %28,27 ± 0,99 ve kapı %57,78 ± 0,62 aldı. Toplu MLP %79,09 ± 0,52. Bu, 15 görevli ana deneyden farklı bir problem. Son görevler farklı yazı sistemleri ve harflerden oluşuyor.
- 20 eğitim örneği verildiğinde 8 örnekli yöntemin toplu MLP’ye karşı farkları 101, 102, 103 sırasıyla +11,13 / +8,78 / +11,45 puan. 50 eğitim örneğinde aynı farklar −4,29 / −4,78 / −1,86 puana döndü. Ağı sabit tur sayısıyla eğittiğimiz için az veri daha az ağırlık güncellemesi de demek.
- 5° görev farkında seçici %52,17, toplu MLP %73,29 aldı. Girdinin tam aynı olduğu deneyde ise her yöntem %50 aldı. İlk sonuç mevcut seçicinin, ikincisi eldeki bilginin sınırına işaret ediyor.
- Parlaklık artışında 8 örnekli sistemin üç doğruluğu %26,40 / %59,50 / %58,70. Aynı üç tohumda bir piksel kaydırma %65,84 / %43,57 / %64,33 verdi. Tohumla birlikte hem referanslar hem seçilen dönüşümler değiştiği için bunları tek bir operatöre bağlamıyoruz.
- 28 × 28’de 8 örnekli seçim %71,77 ± 1,18, 20 örnekli seçim %80,59 ± 1,50 aldı. 8 örnekte ham piksele fark +6,51 ± 1,20 puan. Otokodlayıcı %41,28 ± 0,05’e geriledi. Kapının gizli boyutu her iki çözünürlükte 16 tutuldu. Girdinin 64’ten 784’e çıkması sıkıştırma oranını da değiştirdi. Bu nedenle otokodlayıcılar hakkında genel bir sonuç çıkarmıyoruz.

### Hangi dönüşüm seçildi?

15. adımda, M=8 gerçek örnekle seçilen üçlüler aşağıda. Gradyan → Fourier üçünde de var. Önce komşu piksellerdeki değişimlerin büyüklüğü, ardından bu değişimlerin uzaysal frekansları ölçülüyor. Bu işlemin tek başına katkısı için aynı koşullarda onu bankadan çıkarmak gerekir. Seçilme sıklığı tek başına nedensel kanıt sağlamaz.

| Tohum | Seçilen işlemler |
|---|---|
| 101 | Kütle merkezine kaydır, Gradyan → Fourier, Hellinger |
| 102 | DCT genliği, Gradyan → Fourier, düşük frekanslı DCT |
| 103 | Kütle merkezine kaydır, Gradyan → Fourier, yerel kontrast |

Ölçümden sonra ilk üç kaynağın beşer görevini ayrıca grupladık. Bu gruplama, yönlendiriciye kaynak bilgisi vermez. M=8 gerçek örnekle seçicinin piksel tabanına göre farkı Optdigits’te +7,95 ± 0,63, MNIST’te +1,86 ± 4,34 ve Fashion-MNIST’te +1,98 ± 1,40 puan oldu. Bu oranlar, ilgili kaynaktan gelen görüntünün **doğru uzmana** yönlendirilmesini ölçer. [Kaynaklara göre eşleşmiş farklar](sonuc/kaynak_fark.csv) ve [tohum kayıtları](sonuc/kaynak_tohum.csv) ek analizlerdir.

## Deney planı ve kullanım

- [OLCUM.md](OLCUM.md) denemelerden önce kaydedilen ölçüm planı. OLCUM.sha256 bütünlüğü denetler. Bu yerel kayıt, bağımsız zaman damgalı bir ön kayıt değildir.
- [Ana tablo](sonuc/ana_tablo.csv) altı temel yöntem, M=8, birinci eşleme, 15. adım. [Bütün tablolar](sonuc/tablo_tum.csv) iki temsil ve iki bütçeyi içerir. “kol” sütunu tablonun hangi karşılaştırmaya ait olduğunu, “yontem_temsili” yöntemin gerçekte hangi temsili kullandığını gösterir. Bütçeden bağımsız ağ satırlarının farklı tablolarda tekrarlanması yeni bir koşu anlamına gelmez.
- [Kısa tablolar](SONUCLAR.md) ile [senaryolara göre CSV dosyaları](sonuc/tablolar/) ve [temsil kontrolü](sonuc/temsil.csv) birlikte okunabilir.
- [R matrisleri](sonuc/R/) senaryo, yöntem, temsil, M ve tohum veya özet türüne göre adlandırıldı. Her satır t, her sütun j. t < j ise hücre boş. Değerler yüzde. Örneğin [8 örnekli seçicinin ortalama matrisi](sonuc/R/ana/arac_ornek_8_ortalama.csv). İnternet gerektirmeyen **Gorev_Matrisleri.html** dosyasında senaryo, yöntem ve tohumu seçerek gezebilirsin. Resmî CSV dosyaları sekiz ondalık basamaklı, okuyucu altı basamaklıdır.
- [Grafikler](sonuc/grafikler/) altı yöntemi aynı eksenlerde verir. Seçim için tüm geçmişi kullanan yedinci kıyas ayrı grafikte. Açı, görev sayısı ve referans türlerine göre grafikler de var.
- [Adımlara göre ham ölçümler](sonuc/adim_tohum.csv), [adım özetleri](sonuc/adim_ozet.csv), [son ölçümler](sonuc/son_ozet.csv) ve [eşleşmiş farklar](sonuc/eslesmis_fark.csv). Her yöntemin aynı tohumdaki farkı sol eksi sağdır. Tekrarlardaki standart sapma n−1 böleniyle hesaplandı.
- [Bellek](sonuc/bellek.csv) mantıksal veri miktarını, seçim kodlarını ve programdaki kalıcı sayı dizilerinin ek maliyetini ayırır. Ham ölçüm JSON dosyaları **ham/** altında. Kişisel bilgi, ağırlık dosyası veya görüntü tahmin etiketi listesi içermez. Çıktılarda görev başına sayımlar yer alır.

## Önceki çalışmalar ve katkı

[Amanda Rios ve Laurent Itti, *Lifelong Learning Without a Task Oracle*, arXiv 2020](https://arxiv.org/abs/2011.04783) görev kimliği verilmediğinde prototipler dahil çeşitli görev atama yöntemlerini karşılaştırır. Çalışmamızda görev başına sabit sayıda referans saklama bu araştırma çizgisine dayanıyor.

[Rahaf Aljundi, Punarjay Chakravarty ve Tinne Tuytelaars, *Expert Gate: Lifelong Learning with a Network of Experts*, CVPR 2017](https://openaccess.thecvf.com/content_cvpr_2017/papers/Aljundi_Expert_Gate_Lifelong_CVPR_2017_paper.pdf) görev başına otokodlayıcılarla uzman seçimini ele alır. Karşılaştırmamız ortak piksel girdisinde görev başına küçük otokodlayıcı ve en düşük yeniden kurma hatası kullanan sade bir uyarlama. Makalenin uzman eğitimi, aktarım veya derin özellik düzenini yeniden üretmiyoruz.

**Katkımız, bu fikirlerin eğitimsiz operatör bankası ve otomatik operatör seçimiyle birleştirilmesi.** Özellikle önceki görevlerin doğrulama kümeleri tutulmadığında referansların kendi kendine oy vermesini engelleyen seçimi sınadık. Öncelik veya literatürün tamamına karşı üstünlük iddiası yoktur.

## Yönlendirici

Her görevde eğitim görüntülerinden yerine koymadan üniform M örnek saklanır. K-ortalama kolu aynı eğitim kümesinde beş başlangıçla M merkez çıkarır. Eğitim örneği sayısı M ise tüm noktalar merkez olur. Operatör seçimi ve piksel kontrolü aynı referansları paylaşır. Tekrarlı sıralı MLP’nin kullandığı örnek indisleri de aynı tohum ve aynı fonksiyonla seçilir. M=8 örnekleri M=20 seçiminin alt kümesidir.

Eski görevlerin M referansının her biri doğrulama sorgusu gibi kullanılır. i numaralı sorgunun i numaralı referansa uzaklığı sonsuz yapılır. Öteki referanslara izin verilir. Doğrulama yerine kullanılan örnek, kendi görevinde M−1 merkezle karşılaştırılır. Yeni görevde ayrı doğrulamadan en çok M örnek gelir. Yeni doğrulamadan v örnek varsa her eski sorgu v, her yeni sorgu M oy alır. Böylece her görevin toplam ağırlığı Mv olur. Doğru oy toplamının en yüksek olduğu seçim kullanılır. Eşitlikte daha kısa grup ve ardından işlem sırası kazanır. Birinci adımda tek uzman olduğundan piksel yeterlidir.

Her işlemin her görev puanı, o işlemin uzayında en yakın referansına Öklid uzaklığıdır. Önemli ayrıntı, her işlemin aynı görev içinde başka bir referansa yakın olabilmesidir. Ölçek, her referansın görev içindeki kendisi hariç en yakın uzaklığının tüm referanslardaki medyanıdır. Sıfıra çok yakın medyanda pozitif medyan veya 1 kullanılır. Eski ölçüm dosyalarında FPR-V2 adı V1.2 işlemine karşılık gelir. FPR bileşenleri referansların ortalama mutlak sapmasıyla dengelenir. Ölçekler sonraki göreve aktarılmaz. Gerekince referanslardan yeniden üretilebilir.

40 sabit işlemden 40 tekli, 780 ikili ve 9.880 üçlü kombinasyon sınanır. Seçili ölçümlerin normalize edilmiş uzaklıkları eşit ağırlıkla toplanır. En küçük toplam uzaklığın uzmanı seçilir. İşlem örnekleri arasında piksel, Fourier, DCT, SVD, gradyan, Laplace, yayılım, FPR, morfoloji, hizalama, simetri, yön histogramı, Hellinger, merkezli kosinüs, Haar ve yerel sıra vardır. Bazı işlemler kendi içinde ardışık iki dönüşüm içerir. İşlemlerin bütün permütasyonları denenmez.

Ana deneyde **arsiv** kontrolü geçmiş eğitim ve doğrulama özelliklerine sınırsız erişir. Ölçek, eğitim görüntülerinin kendi en yakın merkezlerine uzaklıklarını ve FPR için standart sapmayı kullanır. Seçim tüm görülmüş doğrulama örneklerinin ham doğru sayısıyla yapılır. Bu kıyas eski uygulamaya yakın bir bilgi avantajı senaryosudur. Ölçek ve oy havuzu da değiştiğinden tek başına geçmiş erişiminin nedensel etkisi diye yorumlanmamalıdır. Her tohumda bir üst sınır vermesi gerekmez.

## Kıyas ve maliyet

- **sirali** yalnız yeni görevin eğitim verisiyle devam eder. **tekrar** her turda aynı M eski örneği, yeni görev verisiyle birer kez karıştırır. Yeniden ağırlıklandırma yok. **toplu** her adımda tüm görülmüş eğitimle baştan eğitilir.
- MLP 96 ReLU, deney başında ayrılan T çıkış, softmax çapraz entropi. Eğitimde tüm çıkışlar, testte yalnızca o ana kadar görülmüş çıkışlar kullanılır. 16 tur, Adam adımı 0,003, yığın 128. Sıralı ağ ağırlıkları taşır, Adam durumunu her görevde yeniden başlatır. 50 görev kıyasında ilk 15 görev aynı olsa da ayrılan çıkış boyutu 50 olduğu için ağ sonuçları değişebilir.
- **kapi** her görev için D → 16 ReLU → D doğrusal çıkış, ortalama karesel hata, 20 tur. Adam adımı 0,003 ve yığın 128. Yeni görev yalnız kendi kapısını eğitir. Eski örnek veya ek doğrulama yoktur.
- D piksel, t görülmüş görev, T ayrılan uzman sayısı. Yönlendirici tMD sayı ve en çok üç işlem kimliği taşır. MLP 96(D+1)+97T parametre, kapı t(32D+16+D) parametre taşır. Tekrarlı MLP buna ek olarak tMD gerçek örneği saklar. Ortak örnek bütçesi toplam bellek eşitliği anlamına gelmez.
- **toplam** parametreler, referanslar ve kalıcı ham veri eşdeğeridir. **kalici** bu sayıya seçim kimliklerini ekler. **uygulama_sayilari** ayrıca toplu ağın eğitim etiketlerini ve geçmişli seçimin hız için sakladığı gerçek 40 dönüşüm dizisini hesaba katar. Geçmişli kıyasta her 64 piksel başına 2.282 dönüşüm değeri vardır. Birincil seçici bu arşivi taşımaz. Görev sırasına göre gruplanan örnekler için ayrı örnek etiketi saklanmaz. Bellek birimi skaler sayı. Geçici tensörler, çalışma ortamının deney havuzu, uzmanlar, sonuç günlükleri ve Python nesne üstverileri dahil değildir.
- **egitim_sn** ve **test_sn** kümülatif süreç CPU süreleridir. **guncelleme_sn** ve **tahmin_sn** ilgili adımın süreleridir. Toplam süre tüm aşamaların eğitim/seçim ve test işlerini içerir. Ortak referans kurulumunu her ilgili yönteme yazdık. Veri indirmesi, ayrım, bozulma oluşturma ve raporlama hariçtir. Tek iş parçacığı sınırıyla birden çok bağımsız koşu aynı makinede yürütüldü. Donanım ve iş yükü mutlak sürelerde belirgin oynama yaratabilir.

## Ölçümler

A, R satırının görev başına eşit ortalamasıdır. F, eski görevlerin her birinin t dahil o ana kadarki en iyi oranından son oranı çıkarıp ortalama alır. Birinci adımda eski görev olmadığı için boş bırakılır. Yeni, R[t,t] değeridir. A_akis ve yeni_akis o ana kadarki adım ortalamalarıdır. Mikro ölçümde her görüntü eşit ağırlıktadır. Bozulma ve doğruluk farkları yüzde puanıdır. Başarısız tahminler, tahmin edilen uzmanın kaynağı farklıysa kaynak hatası, aynı kaynağın yanlış uzmanıysa görev hatası olarak sayılır.

## Sınırlar

1. Rastgele örnek kolunda ek yönlendirme ağı, kümeleme veya eğitilen bir filtre yoktur. Etiketli doğrulamada doğru sayarak seçim, veriden uyarlama içerir. Etiketsiz bir kurulum değildir. K-ortalama kolu araştırmanın katı sınırının dışındaki kontroldür.
2. Eski sorgularda bir referans eksilmesi ve yeni görevin ayrı doğrulama görüntüsünden yararlanması asimetri yaratır. M=8 ile 15 görevde yalnız 120 oy örneği 10.700 adayı ayırır. Kombinasyon seçimi oynak olabilir. Seçim, mükemmel görev ayrılabilirliği kanıtı değildir.
3. Test görüntüleri yeni referans seçimi, ölçek belirleme, durdurma, MLP veya otokodlayıcı eğitimi için kullanılmaz. Deney altyapısı havuzları tutar, yönlendiriciye geçerli görev ve izin verilen durum gider. Etiketler veri ayrımı ve görevlerin tanımı için zorunludur. Test tarafında yalnız ölçüm yapmak için kullanılır. Önceki çalışmada bu sınama havuzlarının bir bölümü daha önce görülmüştür.
4. Optdigits’in resmî testi korunmuştur. MNIST, Fashion-MNIST, KMNIST ve EMNIST’te test adlı havuzlar yeniden bölündü. Standart literatür skorlarıyla doğrudan karşılaştırma yapılamaz. 28 × 28’de Optdigits büyütülmüştür. Yeni fiziksel ayrıntı gelmez.
5. Tohumlar örnek seçimi, başlangıç ve karıştırmayı etkiler. Veri ayrımı ve görev sırası sabittir. Üç tekrar genellenebilir üstünlüğü veya istatistiksel anlamlılığı göstermez. Sıralı MLP için örnek dengeleme ve hiperparametre araması yapılmadı. Sonuç tek bir eğitim protokolü için geçerlidir.
6. 15 → 30 → 50 koşulu görev sayısıyla birlikte kaynakları ve görev içi sınıf sayısını da değiştirir. 8 ve 20 bütçeleri karşılaştırılabilirlik için sabittir. Parametre yakınlığı sadece ana 8 × 8, 15 görev, M=8 koşulunda sağlanır. Girdisi aynı iki görev eşit öncüllü olduğunda bir çiftte tam bir karar doğru olur. Yan bilgi yoksa %50 sınırı yapısaldır. Dönüş açısında %60 sınırı deneysel bir yorum eşiğidir.

## Yeniden çalıştırma

Python 3.12 ortamında paketin ana dizininden çalıştır. Temel kayıt denetimi veri indirme gerektirmez.

```bash
python -m pip install -r requirements.txt
python denetle.py --sadece-kayit
```

Tam deney için aşağıdaki akış ayrı bir çıktı dizini kullanır. say.cpp derlenirse hızlı sayım kullanılır. Derleyici yoksa aynı sıralama Python’da yürür ve daha uzun sürer. Windows gibi sistemlerde bu isteğe bağlı satır atlanabilir. Veri dosyalarını indirebilmek için ağ gerekir. İlk hazırlama aşaması dosyaları bir kez alır. Doğrulama toplamları ek.py içindedir.

```bash
g++ -O3 -march=native -fopenmp-simd -ffp-contract=off -fPIC -shared say.cpp -o say.so
python denetle.py --data veri --sadece-kod
python calistir.py --data veri --out tekrar_ham --is 4
python rapor.py --ham tekrar_ham --out tekrar
python grafik.py --out tekrar
python tablolar.py --inpath tekrar --md Yeni_Tablolar.md
python gezgin.py --inpath tekrar --html Yeni_Matrisler.html
python denetle.py --data veri --ham tekrar_ham --out tekrar
```

Küçük bir uygulamada aşağıdaki kullanım yeterlidir. Her görev için yalnız yeni eğitim ve doğrulama görüntülerini ver. Boyut (N, 8, 8) veya (N, 28, 28). Veriler [0,1] ölçeğinde. Görev başına en az M eğitim görüntüsü gerekir. Görev kimliği ekleme sırasından gelir. Dönüş değeri deney ölçümü için geçici ara değerleri içerdiğinden uygulamada saklama.

```python
from secici import Secici
secici = Secici(m=8, kind="ornek", seed=101)
for egitim, dogrulama in gorev_akisi:
    secici.ekle(egitim, dogrulama)
tahmin = secici.tahmin(tek_goruntu)[0]  # İndisler sıfırdan başlar.
```

Çalıştırıcı tamamlanmış JSON dosyalarını atlar. Yeni protokol veya farklı tohumlarla çalışırken boş dizin kullan. Sadece ana koşu için calistir.py komutuna `--senaryo ana` ekle. Kısmi grafik üretiminde grafik.py için `--kismi` kullan. Tam kayıt denetimi tüm senaryoları bekler. ozet_pdf.py yalnız arşivdeki koşunun yazılı yorumlarıyla uyumludur. Yeni bulgulara uygularken metinleri güncelle.

**Dosya düzeni.** karisim.py veri akışı ve ölçüm, deney.py operatör bankası, ek.py veri yükleme, secici.py kalıcı durum ve seçim, secim.py iki temsil ve ayrıcalıklı kıyas, rakip.py ağlar, calistir.py sıra ve çalıştırma, rapor.py ölçüm tabloları, grafik.py grafikler, gezgin.py matris görüntüleyicisi, denetle.py tutarlılık sınamaları.

Arşivde `DENETIM.txt` kod ve kayıt denetiminin çıktısını, `gunluk/` ise aşamaların başlangıç ve bitişlerini içerir. Günlüklerdeki süreler paralel süreçlerin duvar saati süreleridir. Tablolarda CPU zamanı raporlanır. Dosya bütünlüğü Linux ortamında `sha256sum -c DOSYALAR.sha256` ile denetlenebilir. Windows üzerinde Türkçe dosyalar için Python’u UTF-8 kipinde çalıştırabilirsin.

## Veri kaynakları

- E. Alpaydin ve C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI ML Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). optdigits.tra [yansıdan](https://github.com/leolanggeng/assgn3_bagging_svm/blob/main/optdigits.tra) değiştirilmeden alındı. Sınama scikit-learn load_digits ile yüklendi.
- Y. LeCun, C. Cortes ve C. Burges, [MNIST](https://github.com/fgnt/mnist). H. Xiao, K. Rasul ve R. Vollgraf, [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist). MNIST için sağlama toplamlarıyla denetlenen iki indirme kaynağı bulunur.
- [Kuzushiji-MNIST](https://github.com/rois-codh/kmnist), [dosya yansısı](https://github.com/Mediotaku/Kanji-Recognition). [NIST EMNIST Letters](https://www.nist.gov/itl/products-and-services/emnist-dataset), [dosya yansısı](https://github.com/unamlegend/cnnArtificialNeuralNetwork/tree/83d8ca3bcfd4130e0277d0e1468e1886c3ae77d4). EMNIST harfleri transpozla doğru yöne getirildi. Bu dört havuzun ham görüntüleri pakette yer almıyor.
- [Projedeki FPR V1.2 kaynak kodu](../v1.2/FPR_deney_v1_2.py). Önceki deneydeki 40 sabit dönüşüm, kare görüntü boyutu desteği ve seçim değişiklikleriyle kullanıldı.
