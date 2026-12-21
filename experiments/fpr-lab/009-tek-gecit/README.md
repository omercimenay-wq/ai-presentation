# 009 · Tek geçit tesadüfen de oluşur mu?

21 Aralık 2026 · 15.11 İstanbul · [Plan](plan.md) · [Kod](deney.py) · [Sonuçlar](results.csv) · [Süreler](maliyet.csv) · [Testler](test_deney.py) · [Dizin](../)

**Öngörü desteklenmedi.** 2.000 yeni görüntüde rastlantısal hasarı çıkarmak 43 hatayı düzeltti, 46 doğruyu bozdu. En iyi görüntü sonucu, çıkarmaya çalıştığımız bilgiyi temel profile ekleyen kontrolden geldi.

## Soru ve ölçüm öncesi karar

[008'de](../008-kirilgan-gecit/) ortalama hasar %90,85, komşu hasar %89,80 vermişti. Bir el yazısı çizgisi boyunca tek geçit oluşması anlamlı mı, yoksa her satırda çok az parlak nokta olması zaten bunu açıklıyor mu?

İki katlı bir binada her katta biri açık iki kapı düşünün. Kapılar aynı sütundaysa düz geçiş var. Birini kapatınca geçiş tamamen kesilir. Farklı sütunlardaysa baştan geçiş yok. Kapıları her katta bağımsız karıştırırsak iki örnekte de yarı yarıya hizalanırlar. Gözlenen kayıp **D** ilkinde 1, ikincisinde 0. Beklenen kayıp **N** ikisinde de 0,5. Adayımız **D−N** böylece +0,5 ve −0,5 üretir.

- 008'in esnek yollarını düzleştirdik. Her sütunun gücü en zayıf hücresidir. Tek bir hücreyi kapatınca oluşabilecek en büyük kayıp, en güçlü iki sütun arasındaki farktır.
- 8×8 haritada parlak ve ters değerlerle iki yönde 4, 6 ve 8 katmanlı tüm pencereleri gezdik. Her yapı için pencere ortalamasını ayrı tutup 12 sayıyı [001'in](../001-darbe-sirasi/) 28 tepkisine ekledik.
- Ana karşılaştırmada iki profil de düz geçit kullandı. Yalnız N çıkarma işlemi değişti. [Planda](plan.md) D−N'nin D'yi ortalamada ve en az dört tohumda, N ve D+N'yi de ortalamada geçmesini istedik. 008 ile doğrudan kıyas yol biçimini de değiştiriyor.

## Gözlenen sonuçlar

Altı oda açık. İlk sütun yeni görüntülerde askı öncesi doğru kaynağı bulma yüzdesi. ± beş tohumun örnek standart sapması. Son iki sütun önceki altı kaynaklı testten. Giysi veya karakter sınıfını tahmin etmiyoruz.

| Profil | Yeni görüntü | Genel doğruluk | Makro F1 |
|---|---:|---:|---:|
| 28 + (D−N), aday | 91,10 ± 1,06 | 66,33 | 65,55 |
| 28 + D, ana kontrol | 91,25 ± 1,27 | 64,50 | 63,59 |
| 28 + N, beklenen hasar | **92,25 ± 0,92** | **67,00** | **66,66** |
| 28 + (D+N) | 91,70 ± 1,48 | 66,50 | 65,75 |
| 008 ortalama hasar | 90,05 ± 1,04 | 64,63 | 63,97 |
| 007 ortak | 90,30 ± 0,74 | 65,83 | 65,24 |
| 007 bağımsız | 90,60 ± 0,84 | 66,21 | 65,72 |
| 001 darbe | 89,00 ± 2,15 | 64,08 | 63,15 |
| Bölgesel | 86,50 ± 1,70 | 63,42 | 62,60 |
| Ham harita | 80,65 ± 1,84 | 59,13 | 56,57 |
| Rastgele 40 | 77,17 ± 1,30 | 56,43 | 54,06 |

| Yeni görüntü | 101 | 102 | 103 | 104 | 105 |
|---|---:|---:|---:|---:|---:|
| Aday | 90,25 | 91,50 | 90,25 | 90,75 | 92,75 |
| Ana kontrol | 91,25 | 92,75 | 89,75 | 90,25 | 92,25 |
| Beklenen hasar | 92,75 | 92,25 | 91,25 | 91,50 | 93,50 |
| Aday − ana kontrol (puan) | −1,00 | −1,25 | +0,50 | +0,50 | +0,50 |

**Hata nerede?** Çıkarma etkisi −0,15 ± 0,89 puan. Giysiyle yazının birbirine karışması 57'den 49'a indi. Buna karşılık görüntülerin hareket odalarına gitmesi 109'dan 122'ye çıktı. Adayda yeni görüntülerin %3,15'i askıda, kabul edilenlerde doğruluk %93,13. Genel testte askı %9,96, kabul doğruluğu %68,64. Üç odadan altıya geçince ilk üçün doğruluğu %94,33 → %72,17.

**Beklenmedik bulgu.** 28 + N, adayı beş bölmede de geçti (+1,15 ± 0,76 puan). İki görüntü odasının karşılıklı hatası 49'dan 89'a yükselse de ses ve hareket odalarına kaçış 129'dan 66'ya indi. Satırların ne ölçüde dolu olduğu, görüntüyü diğer türlerden ayırmaya yardım ediyor olabilir. N tek başına %63,40 verdi. %92,25 sonucunda mekânsal bilgi taşıyan ilk 28 tepki de var. Eski altı odada 28 + N, 007 ortağı yalnız üç tohumda geçti (+1,17 ± 2,22 puan). ESC-10'da 26 fazla, konuşmada 14 eksik doğru verdi. İlk üç odada %95,08 → %70,08 görüldü.

**Karar.** Çıkarma fikrini bırakıyoruz. N bir kontrol olarak öne çıktı, yeni birincil sonuç saymıyoruz. Bir sonraki sınamada ayrı görüntülerde satır başına parlaklık dağılımını koruyan N ile harita genelinde parlaklığı koruyup satır farklarını silen bir kontrolü karşılaştırmak uygun.

## Beklentiyi nasıl bulduk?

Parlaklık eşiğini sıfırdan bire yükseltin. Yalnız bir sütunun açık olduğu eşik aralığının uzunluğu D'dir. N için her aralıkta bağımsız satır karıştırmasıyla **yalnız bir** açık sütun olma olasılığını hesaplayıp aralık genişliğiyle çarptık. Eşitlikler sıfır genişlikli. Satır başına açık hücre sayısı korunur. Yatay okumada satır ve sütun yer değiştirir.

<details><summary>Tam hesap</summary>

Eşikte açık sütun sayısı Z, satır i içindeki açık hücre sayısı rᵢ olsun. Belirli k sütunun hepsinin açık kalma olasılığı satırlar üzerinden C(rᵢ,k)/C(8,k) oranlarının çarpımıdır. Bu olasılığı C(8,k) ile çarpmak E[C(Z,k)] verir. İçerme ve dışlama ile k=1,…,8 için bunların (−1)^(k−1) k katsayılı toplamı P(Z=1) olur. Kod her kapanışta çarpımı günceller. Rastgele dizilim örneklemez. Küçük haritalarda bütün permütasyonlar, sekiz sütunda doğrudan eşik hesabı ile kontrol edildi.

</details>

## Veri, maliyet ve tekrar

[008](../008-kirilgan-gecit/) ve [V3](../../fpr/v3/veri.py) ile aynı sırada Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Biçim ön işlemede biliniyor. Her odada 240 referanstan merkez ve ortak eksen ölçekleri, ayrı 80 kalibrasyondan göreli marjın 10. yüzdeliği, 80 eski test örneği. En yakın merkez seçiliyor. Ham haritada ölçekleme yok. Rastgele kontrolde 32 sabit çekilişin sonuçları ortalandı. Eğitim, kararda görev etiketi ve testten ayar seçimi yok.

Resmî görüntü testlerinden sınıf ve tohum başına 20 örnek aldık. Önceki beş bölmenin görüntüleri, 008 ekleri ve aynı 8×8 haritalar dışarıda. Yeni görüntüler birbirinden ayrı. Aynı koleksiyonlarda kişi ve ürün bağımsızlığı bilinmiyor. Eski testler ve referanslar örtüşebildiğinden beş tohum bağımsız doğrulama sağlamıyor.

40 sayı için oda başına 320 bayt. İki ortak diziyle altı oda 2.560 bayt, altı uzaklık hesabı, geçici diziler ve sayaçlar hariç. Tek örnekte aday 4,03 ms, düz kontrol 1,00 ms, 007 ortak 1,83 ms. 240 girdide sırasıyla 80,47 / 13,82 / 15,72 ms. Tek CPU iş parçacığında yalnız referanslarla bir ısınma ve beş tekrarın medyanı, beş tohumun ortalaması. Süre donanıma bağlı.

Depo kökünde `fpr-lab` dalında [008 ortamıyla](../008-kirilgan-gecit/) çalıştırın. Önbellek hazırsa ilk komuta `--offline` ekleyin.

```bash
d=experiments/fpr-lab/009-tek-gecit
python -B "$d/deney.py" --data data_fpr --output tekrar.csv --timing sure.csv
cmp tekrar.csv "$d/results.csv"
python -B "$d/test_deney.py" -v
```

İki CPU koşusunda sonuç CSV'si birebir eşleşti. Yedi test geçti ve 008'in 325 satırındaki ortak ölçümler doğrulandı. CSV, 21 yöntem × 5 tohum × 5 adım. `ek_dogru` ana ölçüt, `ek_i_j` yeni grupta i kaynağından j odasına giden sayı, `eski_ek_` 008'in ek grubu, `k_i_j` eski altı oda. `fark40` aday, `duz40` ana kontrol, `beklenti40` 28 + N.

## Yakın çalışmalar

[Heijmans, Buckley ve Talbot, 2005, Journal of Mathematical Imaging and Vision](https://doi.org/10.1007/s10851-005-4885-3) gri düzeyli görüntülerde yönlü geçitleri inceliyor. [Wang, Zhao ve Zhang, 2015, Scientific Reports](https://doi.org/10.1038/srep16923) birden çok rastgele kümenin kesişim olasılıklarını hesaplıyor. [Theiler ve arkadaşları, 1992, Physica D](https://www.sciencedirect.com/science/article/pii/016727899290102S) yapay karşılaştırma verileriyle bir varsayımı sınama yaklaşımını açıklıyor. Üçü de hakemli yayın. Burada bu fikirleri tek hücre kapatma hasarının beklenen payını çıkararak eğitimsiz kaynak seçimini sınamak için birleştirdik. İlk olma iddiası yok.
