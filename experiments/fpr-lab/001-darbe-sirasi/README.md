# 001 · İki darbenin sırası önemli mi?

20 Aralık 2026 · 15.04 İstanbul · [Plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Kontroller](test_deney.py) · [Dizin](../)

**Kısa cevap** — Sıranın bıraktığı iz, altı odalı deneyde aynı boyuttaki bağımsız yön kontrolüne göre **5,96 puan** kazandırdı. Beş bölmenin tamamında fark pozitifti. [V3 bölgesel profiline](../../fpr/v3/) karşı üstünlük ise belirsiz.

## İlk darbe, ikinci darbenin yankısını değiştirir mi?

Aynı kabartmanın iki kopyasını düşün. Birine önce yatay, sonra düşey basınç uygula. Ötekinde sırayı ters çevir. İlk basınç bazı çıkıntıları yayar. İkinci basınç artık farklı bir yüzeye gelir. İki son şeklin nerelerde ayrıldığını ölçersek tek tek darbelerin gizlediği bir özelliği görebiliriz.

Aşağıdaki iki desenin satır ve sütun toplamları aynı. Bağımsız yön kontrolü ikisinde de **28 sayının tamamını aynı** ölçüyor. Sırayı ters çevirmenin etkisi ise B'de daha büyük. Bunlar sonuçtan sonra mekanizmayı anlatmak için oluşturulmuş iki örnek. Başarı hesabına girmediler.

![İki farklı desenin sağ alt bölgelerindeki sıra farkları](ikizler.svg)

## Neyi değiştirdik?

1. 8×8 haritada yatay ya da düşey her komşu çifti için yüksek değerden düşük değere aktarım yap. İki değer arasındaki farkı önce bir üst sınırda kes, sonra dörde böl. Bütün çiftler aynı anda güncellenir. Üç sabit sınır kullanılır (1/16, 1/8, 1/4).
2. İki sırayı da uygula. Ölçümleri dört bölgede ayrı tut. Her bölgede büyüklüğü kareler toplamının kareköküyle ölç ve tam girişin büyüklüğüne böl. Boş girişte tüm tepkiler sıfırdır.
3. **Ortak 16** sayı, dört bölgenin ilk büyüklüğünü ve her sınırda iki son haritanın ortalamasının başlangıçtan ne kadar uzaklaştığını içerir.
4. **Bağımsız 28** için bu 16 sayıya ayrı kopyalara uygulanan tek yatay ve tek düşey darbenin farkından 12 ölçüm ekle. **Sıralı 28** için aynı yerlere yatay→düşey ve düşey→yatay sonuçlarının farkından 12 ölçüm koy. Böylece iki yöntem aynı sayıda bileşen ve aynı işlem yollarını kullanır.

Sınıra hiç takılmayan aktarımda iki sıra aynı sonucu vermeli. Gerçek haritalarda bu kontrolün en büyük mutlak farkı 3,33 × 10⁻¹⁶ oldu. Bu sayısal yuvarlama düzeyinde.

## Ne ölçtük?

Her oda bağımsız bir veri kaynağı. Sırayla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM eklendi. Bunlar iki görüntü, iki ses ve iki hareket kaynağı. [V3 veri hazırlığı ve kaynakları](../../fpr/v3/) aynen kullanıldı. Bölme başına her odada 240 referans, 80 kalibrasyon ve 80 test örneği var. Son adımda 480 test örneği yarışıyor. Tohumlar 101–105.

Hiçbir model eğitilmedi. Her oda için yalnız bir ortalama tutuluyor. O ana dek görülen referanslardan hesaplanan eksen sapmalarıyla ölçeklenen uzaklık en yakın odayı belirliyor. V3'teki doğrudan harita kontrolünde ölçekleme yok. Testte oda etiketi verilmedi. En yakın iki uzaklığın farkının toplamlarına oranı, görülen odaların kalibrasyon dilimindeki alt %10 eşiğini aşmıyorsa karar askıda. Testten eşik veya ayar seçilmedi.

| Altı oda · yüzde | Doğruluk ± ss | Makro F1 | Askı | Kabulde doğruluk | Doğru tür |
|---|---:|---:|---:|---:|---:|
| Ortak harita 64 | 59,12 ± 2,26 | 56,57 | 8,83 | 60,74 | 80,92 |
| Rastgele 28, 32 çekiliş ortalaması | 54,54 ± 2,29 | 52,23 | 10,12 | 56,40 | 77,29 |
| V3 bölgesel 28 | 63,42 ± 3,87 | 62,60 | 11,00 | 65,82 | 88,50 |
| Yalnız sıra farkı 12 | 53,21 ± 3,17 | 52,32 | 9,00 | 54,68 | 81,21 |
| Ortak 16 | 60,00 ± 4,98 | 58,32 | 10,67 | 62,30 | 82,33 |
| Bağımsız 28 | 58,12 ± 3,64 | 56,67 | 9,54 | 60,66 | 82,33 |
| **Sıralı 28** | **64,08 ± 5,45** | **63,15** | **9,62** | 65,76 | **90,67** |

Doğruluk ve makro F1 askı öncesindeki tüm kararları kapsıyor. Doğru tür, örneğin bir çevre sesinin ses odalarından herhangi birine gitmesi. Ölçülen hedef **kaynak seçimi**. Odadaki asıl işi, örneğin konuşulan rakamı tanımayı ölçmedik.

## Nerede kazandı, nerede kaybetti?

[Önceden belirlenen ölçüt](plan.md) karşılandı. Sıralı profil hem bağımsız yönleri (+5,96 ± 2,27 puan) hem ortak 16'yı (+4,08 ± 0,67 puan) beş bölmede de geçti. Tek başına sıra farkı %53,21'de kaldı. Bulgular sıra izinin ortak bilgiyi tamamladığıyla uyumlu.

V3'e karşı eşleşmiş fark **+0,67 ± 2,90 puan**. Tohum sırasıyla +0,21, +3,33, −1,67, +3,96 ve −2,50 puan. Farklar yuvarlamadan önce hesaplandı. Çevre seslerinde %26,75'ten %36,50'ye çıktık, ancak hâlâ %43,25'i konuşmaya gidiyor. HAR'da %68,25'ten %56,25'e düştük.

**Sürekli öğrenme açısından risk** — Üç odadan altıya çıkıldığında ilk üç odadaki doğruluk 24,33 puan düştü. V3'te bu kayıp 20,33 puandı. Eski merkezler sabit kalsa bile yeni rakipler ve değişen uzaklık ölçekleri kararı değiştirebilir. Bu deney ağırlık unutmasını ölçmüyor.

**Sınır ve karar** — Standart sapmalar beş bölmenin değişkenliğini gösteriyor. Bölmeler örtüşüyor, V3 testleri de tekrar kullanıldı. Ayrıca ön işleme veri biçimini biliyor. Bir ses ya da hareket kaydını zaman-frekans haritasına dönüştürmek kaynak ipucu bırakabilir. Bu bulguyla ana yöntemi değiştirmiyoruz. İzlenmeye değer soru, eski oda kaybının ne kadarının yeni rakiplerden geldiği. Bunu sınamak için üçüncü adımın uzaklık ölçeğini dondurup aynı merkezlerle altıncı adımı tekrar ölçebiliriz.

## Maliyet ve tekrar

Sıralı profilde örnek başına 12 yönlü geçiş var. Oda başına 28 adet 64 bit sayı (224 bayt), ayrıca eksen toplamları ve kare toplamları için 448 bayt tutulur. Altı odada merkez ve toplamlar 1.792 bayt eder. Sayaçlar, eşik, geçici diziler ve çevrimdışı kalibrasyon verisi bu hesaba dahil değildir. Karşılaştırma maliyeti ve kalıcı bellek oda sayısıyla doğrusal artar.

Depo kökünde `fpr-lab` dalında Python 3.12 ile çalıştır. İlk komut veri indirmeden dört denetim yapar. İkinci komut arşivler yoksa indirir. Arşivler hazırsa ikinci komuta `--offline` eklenebilir.

```bash
python -B experiments/fpr-lab/001-darbe-sirasi/test_deney.py
python -B experiments/fpr-lab/001-darbe-sirasi/deney.py --data data_fpr --output tekrar.csv
cmp tekrar.csv experiments/fpr-lab/001-darbe-sirasi/results.csv
```

Kullanılan sürümler NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0. İki CPU çalıştırmasında CSV dosyaları birebir eşleşti. Yeniden ölçülen üç V3 kontrolü de 75 satırın tamamında önceki değerleri verdi. CSV'de her tohum ve adım ayrı. Altıncı adımda `k_i_j`, sıfırdan başlayan kaynak sırasıyla gerçek oda i ve tahmin j sayısını verir. Rastgele kontrolde bunlar 32 çekilişin ortalamasıdır.

## Literatürle ilişki

[Shnitzer, Ben-Chen, Guibas, Talmon ve Wu, SIAM Journal on Mathematics of Data Science, 2019](https://doi.org/10.1137/18M1218157) farklı ölçüm türlerinden kurulan yayılım operatörlerinin bileşimleriyle ortak ve farklı yapıları inceliyor. [Weickert, ter Haar Romeny ve Viergever, IEEE Transactions on Image Processing, 1998](https://doi.org/10.1109/83.661190) doğrusal olmayan yayılımı eksenlere ayırarak filtreleme yapıyor.

Burada tek girdide iki sabit, sınırlı aktarımın sıra farkını bölge bölge ölçüp oda seçimindeki ek katkısını sınadık. Yayılımı yönlere ayırma ve işlem sırasını karşılaştırma fikirlerinin öncülleri var. Bu özel uygulama için de ilk olma iddiası taşımıyoruz.
