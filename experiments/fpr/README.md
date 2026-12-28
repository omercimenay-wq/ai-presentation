# Görev tanıma deneyleri

## [V2.2 · Sabit operatörler ve sınıf istatistikleri](v2.2/)

Altı sabit görüntü işlemi ve sınıf etiketleriyle kurulan doğrusal ayırma analizi (LDA), 15 görevde %88,00 doğru yönlendirme sağladı. Aynı karar kuralı ham piksellerle %80,37 aldı. Bir piksel kayma testinde altı işlemin rastgele Fourier özelliklerine göre farkı +31,28 puandı. İki kola da aynı ön işlemi uygulayınca fark +0,61 ± 0,73 puana indi.

Bu karşılaştırmada sınıf ortalamaları ve ortak kovaryans veriden kestiriliyor. V2.1'in sekiz örnekli bellek sınırı burada geçerli değil.

[Doğrulama kontrolü](v2.2/sonuc/OZET.md) · [Ön deney](v2.2/ON_DENEY.md) · [Gönderilen dosyalar](v2.2/gelen/) · [Tekrarlar](v2.2/tekrar/)

## [V2.1 · Sınırlı bellekle uzman seçimi](v2.1/)

Optdigits, MNIST ve Fashion-MNIST üzerinden 15 görevi sırayla ekledik. Görev başına 8 rastgele örnekle operatör seçimi %68,31, aynı örneklerle ham piksel %64,38 ve sıralı MLP %55,91 doğru yönlendirme sağladı. Üç tohumda operatörlerin ham piksele katkısı +5,77, +2,95 ve +3,07 puan oldu. K-ortalama ayrı bir kontroldür.

[Rapor](v2.1/Gorev_Yonlendirme_Raporu.pdf) · [Sonuç tabloları](v2.1/SONUCLAR.md) · [Ölçüm planı](v2.1/OLCUM.md) · [Matrisler](v2.1/sonuc/R/) · [Kod](v2.1/secici.py)

## V1 serisi · Kırılma profiliyle görev tanıma

Eski sürüm numaralarının başına 1 eklendi. Örneğin eski V2 artık V1.2, eski V14 ise V1.14. Dosya adlarında alt çizgi kullanıyoruz. CSV içerikleri, deney içi kısa adlar ve alan adları korunuyor. Bu yüzden örneğin `v14_kosu` etiketi V1.14 ölçümlerini gösteriyor.

Bir nesneye vurunca çıkan ses, nasıl dağıldığı veya hangi tarafının daha fazla titreştiği bize ne anlatır? Bu çalışmada girdiyi sabit işlemlerle yokluyor, tepkileri ayrı tutuyor ve en yakın ortalama tepkiyi veren odayı seçiyoruz. Karar sırasında gerçek görev etiketi verilmez. Ek bir yönlendirici eğitilmez.

| Sürüm | Neyi değiştirdik? | Ne öğrendik? |
|---|---|---|
| [V1.1](v1.1/) | Dört yoklama ve dört bölge | Split Digits'te tek ortalama %22,78, dört tepki %25,74, bölgesel profil %41,74. |
| [V1.2](v1.2/) | Yayılım, bağlantı, düşey enerji merkezi ve karma kalibrasyon | Bölgesel profil aynı rakamlarda %67,37'ye çıktı. Gürültüde daha az askı, daha yüksek doğruluk getirmedi. |
| [V1.3](v1.3/) | Görüntü, ses ve hareketten altı kaynağı sırayla ekledik | Altı kaynakta bölgesel profil ortak harita merkezini ortalama 4,29 puan geçti. Benzer kaynaklar karıştı. |
| [V1.4](v1.4/) | İki ses kaynağında en enerjik kesitle orta kesiti karşılaştırdık | ESC-10 %26,75 → %21,25. Konuşma %66,75 → %73,25. |
| [V1.5](v1.5/) | Boş orta haritada en enerjik kesite döndük. Altı kaynağı 2.400 ek örnekle de sınadık. | Çevre sesinde V1.3'e göre fark eski grupta +2,50, ek grupta −2,50 puan. |
| [V1.6](v1.6/) | Her yoklamanın dört bölgesini ortak düzey ve üç farkla ifade ettik | Çift ortalaması %63,97 → %62,91. Yeni 300 örnekte altı oda doğruluğu %64 → %60. |
| [V1.7](v1.7/) | V1.5'in tepki ölçeğini her odanın kendi içindeki saçılımdan hesapladık | Ses +0,75, hareket −1,63 puan. V1.5'in hareket türü başarısı telefonda %92, saatte %78. |
| [V1.8](v1.8/) | V1.5'i sabit tutup WISDM telefon ve saat testini koşuda tekrarladık | Hareket %97,48 / %96,43. Doğru kaynak %30,54 / %55,02. Saatte hareket kaybı yalnız üç bölmede görüldü. |
| [V1.9](v1.9/) | Harita kontrolünde bölge içindeki dört satırı sütun sütun ortaladık | Koşuda WISDM seçimi telefonda %67,68 → %20,70, saatte %67,75 → %27,66. Ek pencerelerde de kayıp görüldü. |
| [V1.10](v1.10/) | Harita kontrolünde her bölgesel sütunun dört değerini sıraladık | Koşuda WISDM seçimi telefonda %67,68 → %16,22, saatte %67,75 → %23,02. Eski etkinliklerde fark küçük kaldı. |
| [V1.11](v1.11/) | V1.10 sıralamasını V1.5'in yedi yoklamasından önce uyguladık | Koşuda WISDM telefonda %30,54 → %29,26, saatte %55,02 → %68,78. Altı odada saatin kazancı yalnız 0,15 puan. |
| [V1.12](v1.12/) | Sıralamayı yalnız dört bölgenin enerji merkezine uyguladık | Koşuda saat %55,02 → %66,66, telefon %30,54 → %26,23. Saat grubunda altı oda doğruluğu yalnız 0,19 puan arttı. |
| [V1.13](v1.13/) | Dört P7'yi çıkardık, ortak 24 tepkiyi tuttuk | Saat koşusunda V1.12 ile aynı 250/376 doğru. V1.5'e göre saat +11,71, telefon −4,10 puan. HAR'dan WISDM'e hata 116 → 137. |
| [V1.14](v1.14/) | Yalnız sorgunun dört P7 değerini ortak referans ortalamasına sabitledik | V1.5'e göre saat +13,29, telefon −3,26 puan. HAR'dan WISDM'e hata V1.13'e göre 137 → 140. İki hedef birlikte 1/5 tohumda tuttu. |

V1.1 ve V1.2'de rakam çiftleri, V1.3–V1.14'te farklı veri kaynakları birer odadır. V1.2 ile V1.3'ün yüzdeleri doğrudan çıkarılamaz. Her sürümün kendi karşılaştırmaları ilgili klasördedir. Projenin [günlük deneyleri](../../daily/) ayrı bir dizidir.
