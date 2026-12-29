# V3 Güncel · Ağ eğitmeden görev tanıma

**Ömer Çimenay · MYZ310E · 29 Aralık 2026**

[Son sunum · 28 slayt](<Sunum 2.pdf>) · [Deney protokolü](PROTOKOL.md) · [Kod rehberi](BENIOKU.md) · [Sonuçlar](sonuc/) · [Yeniden sayım](sonuc/kayit_denetimi.csv)

Bir görüntü geldiğinde görev etiketi verilmeden hangi uzmana gönderileceğine karar veriyoruz. Örneğin kuş ve kedi aynı uzmana aitse, kediye kuş diyen bir sistem doğru uzmana ulaşmış olur. **Görev doğruluğu** bu yönlendirmeyi ölçer. **Sınıf doğruluğu** ise kediyi doğru tanımayı gerektirir.

V3'te elde edilen en açık bulgu, görüntüdeki komşuluk bilgisinin değeridir. CIFAR-100'de yan yana duran piksellerin yerleri sabit bir permütasyonla karıştırıldığında, 3.204 özellikli Yerel Süzgeç'in görev doğruluğu %49,21'den %26,24'e indi. Görüntü ve özellik sayısı aynı kaldı. Bu sonuç, yerel yapının ayırıcı bir ipucu olduğunu destekliyor.

## 1 · Hazır sinir ağı olmadan Yerel Süzgeç

[Yerel Süzgeç](takim3.py) her 6×6 bölgenin parlaklık ve kontrastını dengeler. Sabit Gabor süzgeçlerinin tepkilerinden tahmini gürültü payını çıkarıp pozitif ve negatif tepkileri 3×3 bölgede ayrı ayrı ortalar. 698 süzgeç bu şekilde 12.564 değer üretir. [Karar adımı](t3_lig.py) sınıf ortalamaları ve ortak kovaryans ile düzenlileştirilmiş doğrusal ayırma analizi (LDA) uygular. Tahmin edilen sınıfın bağlı olduğu uzman seçilir.

| Görev doğruluğu | CIFAR-10 temiz | CIFAR-10 gürültülü | CIFAR-100 temiz | CIFAR-100 gürültülü |
|---|---:|---:|---:|---:|
| **Yerel Süzgeç** | **%77,97** | **%59,00** | **%51,57** | **%37,18** |
| Altı işlem | %63,02 | %33,40 | %37,35 | %10,93 |
| RanDumb uyarlaması | %58,04 | %52,53 | %32,00 | %31,17 |
| RanPAC tarzı rastgele izdüşüm | %57,07 | %51,29 | %30,91 | %27,37 |
| FeCAM uyarlaması | %54,97 | — | %31,39 | — |
| SLDA | %48,52 | %48,17 | %26,52 | %26,02 |
| NCM | %39,52 | %39,91 | %19,60 | %19,84 |
| Rastgele seçimin beklentisi | %20 | %20 | %10 | %10 |

Ana bölme CIFAR-10'da beş ikili, CIFAR-100'de on onlu sınıf grubundan oluşuyor. Her sütunda 10.000 görüntü var. Gürültü, [0,1] ölçeğinde standart sapması 0,1 olan Gauss gürültüsü. Çizgi, karşılık gelen ölçümün bulunmadığını gösteriyor. Tablo sunumdaki ilk FeCAM ayarını koruyor. Genişletilen doğrulama aralığı CIFAR-100'de %30,7 verdi. Buradaki uyarlamalar yerel piksel deneylerine ait. Yayımlanmış model puanlarıyla karıştırılmamalı.

- **Aynı görüntülerdeki değişim.** Altı işleme kıyasla CIFAR-10'da 2.231 hata düzelirken 736 yeni hata oluştu. CIFAR-100'de 2.323 hata düzeldi, 901 yeni hata oluştu. Net kazançlar +14,95 ve +14,22 yüzde puan. Yerel Süzgeç'in sınıf doğrulukları sırasıyla %74,91 ve %46,45.
- **Boyut ve tekrar.** Ana tablo büyük boyun standart bölmesidir. 3.204 özellikte üç ayrı süzgeç tohumu aynı sınıf gruplarıyla CIFAR-10'da %75,75 ± 0,36 ve CIFAR-100'de %49,27 ± 0,25 verdi. Dağılım örnek standart sapmasıdır. Büyük boy için üç bağımsız tekrar yok.
- **Sınır.** [Permuted MNIST](sonuc/t3_pmnist.json) on farklı piksel düzenine sahip. 3.222 özellikli Yerel Süzgeç %97,43 görev doğruluğu elde etti. Diğer bazı yöntemler %100'e ulaştı. Bu akışı iki rakamlı Split MNIST ile karşılaştırmıyoruz.

[Yerel Süzgeç, CIFAR-10](sonuc/t3_cifar10.json) · [CIFAR-100](sonuc/t3_cifar100.json) · [Piksel permütasyonu](sonuc/t3_cifar100_kar.json) · [Altı işlem ve kontroller, CIFAR-10](sonuc/cifar10.json) · [CIFAR-100](sonuc/cifar100.json)

## 2 · Dondurulmuş ViT-B/16 üzerinde Katman İzi

ImageNet-21K üzerinde önceden eğitilmiş omurganın 12 katmanında görüntü parçalarının ortalamaları alınır. Her katmandan 768 değer gelir. [Katman İzi](hazir.py) bu 9.216 değeri birleştirir ve sınıf etiketlerinden kapalı formda ridge katsayıları hesaplar.

| CIFAR-100, 10 görev | Görev doğruluğu | Özellik sayısı |
|---|---:|---:|
| **Katman İzi, 12 katmanda parça ortalaması + ridge** | **%90,08** | 9.216 |
| 12 katmanda sınıf belirteci (CLS) + ridge | %88,74 | 9.216 |
| LayUP, yazar karar kodu | %88,24 | 4.608 |
| LayUP, yerel uygulama | %88,15 | 4.608 |
| RanPAC | %87,01 | 10.000 |
| RanDumb | %85,50 | 10.000 |
| FeCAM, yazar karar kodu | %85,19 | 768 |
| SLDA | %84,96 | 768 |
| NCM | %83,46 | 768 |

Görev doğrulukları aynı sınıf tahminlerinin beş farklı sınıf gruplamasındaki ortalamasıdır. Bu beş değer bağımsız eğitim tekrarı sayılmaz. Sunumun 23. slaytında dört rakip için yerel ve yazar uygulamaları arasından yüksek değer gösteriliyor. [Yazar kodu denetimi](sonuc/yazar_kod.json) karar adımını sınar. Tam makale protokolleri yeniden üretilmedi.

**Hangi değişiklik yararlı oldu?** Katman sayısı, boyut ve ridge kararı eşitlendiğinde parça ortalamaları, CLS özetlerini 1,35 puan geçti. LayUP'ın karar koduna aynı parça ortalamaları verildiğinde sonuç %90,01 oldu. Bu yakınlık, kazancın önemli kısmının görüntünün nasıl özetlendiğiyle açıklanabileceğini gösteriyor. [Kontrol sonuçları](sonuc/hazir_cifar100.json)

**Öğrenen kontrolcü.** Üç ayrı sistem koşusunda Katman İzi %90,06, tüm geçmişe erişen güçlü kontrolcü %89,03, 2.000 örneklik kontrolcü %68,82, geçmiş örneksiz kontrolcü %10,50 doğru yönlendirme sağladı. Güçlü kontrolcüye karşı eşleşmiş farklar +1,04, +1,12 ve +0,93 puan. Bu küçük fark genellenebilir üstünlüğü kanıtlamaz. Uzmanlar aynı mimariyi kullanıyor. Güçlü kontrolün kodu uzmanları ayrı başlatıyor. Yönlendirmeden sonraki **sınıf** doğruluğu uzmanlarla %88,73, doğrudan ridge ile %89,42. Bu deneyde uzman eklemek son yanıtı iyileştirmedi. [Sistem koşuları](sonuc/sistem_cifar100_vit.json) · [Güçlü kontrolcü](sonuc/kiyas_cifar100_vit.json)

**Gürültü.** Aynı 2.500 görüntü üzerinde Katman İzi %39,12, yerel LayUP %43,61 aldı. İki yönteme aynı temizleme uygulanınca sonuçlar %61,45 ve %58,73 oldu. Sıralama ön işleme duyarlı. Bunlar görevleri eşit ağırlıklandıran oranlardır. [Ortak ön işlem kontrolü](sonuc/hazir_cifar100_tem.json)

## Bulguların geçerli olduğu koşullar

- İki yöntemde de ayrı bir yönlendirme ağı eğitilmiyor. İkisi de eğitimde sınıf etiketlerini kullanıyor ve veriden karar katsayıları hesaplıyor. LDA ve ridge denetimli yöntemlerdir. Katman İzi ayrıca önceden eğitilmiş bir ağ gerektirir. V3, V2.4'ün ağ ve öğrenilmiş eşleme kullanmayan, görev başına 20 referansla sınırlı kolundan ayrı tutulmalıdır.
- [Özellik karşılaştırmaları](t3_lig.py) eğitim kümesinin %90'ından istatistikleri topluyor. Kalan %10 ayar seçimine ayrılıyor. Bu tablolar tüm görevler eklendikten sonraki kararı ölçüyor. Görevleri sırayla ekleyen [sistem deneyi](sistem.py) ayrı. Kodlar yeniden oynatma için eski görüntü gerektirmeyen özetler kullanabiliyor ancak deney ortamında veriler ve özellik dosyaları mevcut.
- Eski görüntü saklamamak düşük bellek garantisi vermez. 12.564 boyutlu ortak matrisin tek üçgeni FP32 ile 315,73 MB tutar. Kodun ayırdığı tam matris 631,42 MB. Sınıf toplamları, çözüm kopyaları ve geçici bellek buna eklenir. [Süre kaydında](sonuc/sure.json) büyük Yerel Süzgeç görüntü başına 3,982 ms, 360 özellikli sürüm 0,102 ms, RanDumb uyarlaması 0,171 ms sürdü. Süreler çalıştırıldığı ortama özgüdür.
- İlk Katman İzi ölçümünden sonra doğrulama sonuçlarına bakılarak karar kuralı LDA'dan ridge'e geçti ve test tekrar açıldı. Bu nedenle sonuçlar keşif niteliğinde. Protokoldeki başlangıç planı ile sonradan yapılan seçimler [ayrı kaydedildi](PROTOKOL.md). Bu çalışma ilk kullanım veya literatür rekoru iddiasında bulunmuyor.

## Kayıtları doğrulama

Python 3 ve NumPy yeterli. Özgün CIFAR Python dağıtımlarındaki `test_batch` ve `test` dosyalarını aynı dizine koyun. Aşağıdaki komutlar depo kökünden çalışır.

```bash
python v3-guncel/kayit_denetimi.py /veri/cifar > yeniden_sayim.csv
diff -u v3-guncel/sonuc/kayit_denetimi.csv yeniden_sayim.csv
```

[Denetim kodu](kayit_denetimi.py) dosya özetlerini kontrol eder, 188 tahmin dizisinden 482 görev oranını yeniden hesaplar ve JSON kayıtlarıyla karşılaştırır. Bir tahmin dizisi birden fazla görev bölmesinde sayılabilir. CSV'deki doğru sayısı görüntü toplamını, son sütun görevlerin eşit ağırlıklı ortalamasını gösterir. Dengesiz alt kümelerde bunlar farklı olabilir. Bu kontrol eğitim sürecini, MNIST'i ve her sistem koşusunu yeniden çalıştırmaz.

Tam deneyler için [dosya rehberini](BENIOKU.md) izleyin. Veri, model ağırlıkları ve ara özellik dosyaları bu depoda yer almıyor. Özgün çalışma yollarını kendi ortamınıza göre düzenleyin. Deney betikleri `sonuc/` altına yazdığı için yeniden çalıştırmada ayrı bir kopya kullanın.
