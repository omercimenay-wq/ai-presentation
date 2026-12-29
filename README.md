# Sürekli öğrenmede içsel görev tanıma

**Ömer Çimenay · MYZ310E**

Bir uzman 6 ile 7'yi ayırt edebiliyor. Peki sisteme bir 7 verildiğinde, görev etiketi olmadan o uzmana nasıl ulaşılır? Proje, yeni bir yönlendirme ağı eğitmeden doğru uzmanı seçmenin yollarını araştırıyor.

## [V3 Güncel · Son araştırma ve Sunum 2](v3-guncel/)

**[Sunum 2 · PDF](presentation2.pdf)** · [Bulgular ve sınırlar](v3-guncel/README.md) · [Protokol](v3-guncel/PROTOKOL.md) · [Kod rehberi](v3-guncel/BENIOKU.md) · [Ham sonuçlar](v3-guncel/sonuc/) · [Kontrol tablosu](v3-guncel/sonuc/kayit_denetimi.csv)

| Koşul | Yöntem | Veri | Doğru uzman | Doğru sınıf |
|---|---|---|---:|---:|
| Hazır ağ yok | Yerel Süzgeç + LDA | CIFAR-10 · 5 görev | %77,97 | %74,91 |
| Hazır ağ yok | Yerel Süzgeç + LDA | CIFAR-100 · 10 görev | %51,57 | %46,45 |
| Dondurulmuş ViT-B/16 | Katman İzi + ridge | CIFAR-100 · 10 görev | %90,08 | %89,42 |

**Yerel Süzgeç** görüntüyü küçük bölgelerde inceliyor. CIFAR-100'de önceki altı işleme göre 10.000 görüntüde net 1.422 ek doğru yönlendirme yaptı. **Katman İzi** önceden eğitilmiş ağın 12 katmanındaki görüntü parçalarını özetliyor. Bu iki deney farklı bilgi kaynaklarına dayanıyor. Her ikisi de sınıf etiketlerinden yararlanıyor.

İlk iki satır standart görev bölmesini, son satır aynı tahminlerin beş farklı görev bölmesindeki ortalamasını gösteriyor. Yüzdeler temiz test görüntülerine ait. V3'ün kodu, son sunumu ve sonuçları [ayrı klasörde](v3-guncel/) bulunuyor.

---

## Önceki çalışmalar

[Sunum 1 · arşiv](https://github.com/omercimenay-wq/ai-presentation/blob/09a6b4e69d401785f6d7c305a265b427edd95a42/S%C3%BCrekli%20%C3%96%C4%9Frenmede%20%C4%B0%C3%A7sel%20G%C3%B6rev%20Tan%C4%B1ma.pdf) · [İlk deney defteri](reference/Gorev_Yonlendirme.ipynb) · [Günlük deneyler](daily/) · [Önceki sonuçlar](results/)

## [V2.2 · Sabit operatörler ve sınıf istatistikleri](experiments/fpr/v2.2/)

Altı sabit görüntü işlemi ve sınıf etiketleriyle kurulan doğrusal ayırma analizi (LDA), 15 görevde %88,00 doğru yönlendirme sağladı. Aynı karar kuralı ham piksellerle %80,37 aldı. Bir piksel kayma testinde altı işlemin rastgele Fourier özelliklerine göre farkı +31,28 puandı. İki kola da aynı ön işlemi uygulayınca fark +0,61 ± 0,73 puana indi.

Bu karşılaştırmada sınıf ortalamaları ve ortak kovaryans veriden kestiriliyor. V2.1'in sekiz örnekli bellek sınırı burada geçerli değil.

[Doğrulama kontrolü](experiments/fpr/v2.2/sonuc/OZET.md) · [Ön deney](experiments/fpr/v2.2/ON_DENEY.md) · [Gönderilen dosyalar](experiments/fpr/v2.2/gelen/) · [Tekrarlar](experiments/fpr/v2.2/tekrar/)

## [V2.1 · Sınırlı bellekle uzman seçimi](experiments/fpr/v2.1/)

15 görevde, görev başına 8 rastgele örnek tutan eğitimsiz yönlendirici %68,31 ± 2,81 doğruluğa ulaştı. Aynı örneklerle ham piksel %64,38, sıralı MLP %55,91 ve görev başına otokodlayıcı %77,07 aldı. Sonuçlar üç tohumun ortalamasıdır.

[Deney raporu](experiments/fpr/v2.1/Gorev_Yonlendirme_Raporu.pdf) · [Tüm tablolar](experiments/fpr/v2.1/SONUCLAR.md) · [V1.1–V1.14 sürümleri](experiments/fpr/)

![Altı yöntemin görev sayısına göre doğru yönlendirme oranları](experiments/fpr/v2.1/sonuc/grafikler/ana_ornek_8.png)

## Ön bulgular

Split Digits'te doğru uzman verilince rakam doğruluğu %99,41 oldu. Doğru uzmanı ayrıca seçmek gerektiğinde başarı düştü. İlk üç deneysel yöntem, görev başına ortalama aktivasyon kontrolünü geçemedi. Her rakam için ayrı merkez saklamak ise görev tanıma başarısını %71,63'ten %87,11'e çıkardı.

| Split Digits, 5 görev | Doğru uzman | Son rakam tahmini |
|---|---:|---:|
| [Belirtiye göre devir](experiments/graph.py) | %60,30 | %60,26 |
| [Gözlenmeyen üçlüler](experiments/triples.py) | %53,19 | %53,07 |
| [İki yarının işaret uyumu](experiments/agreement.py) | %48,37 | %48,22 |
| Görev başına aktivasyon merkezi | %71,63 | %71,30 |
| Görev başına piksel merkezi | %81,67 | %81,30 |
| Rakam başına aktivasyon merkezi | %87,11 | %86,89 |
| Rakam başına piksel merkezi | %91,07 | %90,85 |
| Her uzmanın aktivasyon aralıklarını tarama | %88,56 | %88,41 |

Bunlar [beş tekrarın](results/main.csv) ortalamalarıdır. Merkez yöntemlerinde her rakamın ayrı tutulması eğitimdeki sınıf etiketlerini ve iki kat merkez belleğini gerektirir. Bu fark, yöntemleri değerlendirirken önemlidir.

**Maliyet.** Yirmi tam permütasyonda belirtiye göre devir ortalama 7,39 uzman ziyaretinde %90,86 görev doğruluğu sağladı. Sırayla arama 11,51 ziyarette %89,82 elde etti. Ziyaret sayısı işlem süresini doğrudan ölçmez. Aynı problemde piksel merkezleriyle %100 elde edilmesi, bu senaryonun kolayca ayırt edilebildiğini gösteriyor.

## İlk Digits deneylerini çalıştırma

Python 3.12 ile, depo kökünde etkin bir sanal ortam kullanarak aşağıdaki komutları çalıştırın. Digits verisi scikit-learn ile gelir. GPU gerekmez.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run.py --suite main --seeds 101
python run.py --suite all
```

Çıktılar varsayılan olarak `runs/` altına yazılır. Depodaki `results/` dosyaları ilk çalıştırmayı korur. Varsayılan tohumlar 101, 102, 103, 104 ve 105'tir. Tek deney için `--suite` ile aşağıdaki adlardan birini seçin.

| Komut seçeneği | Sınanan soru | Sonuçlar |
|---|---|---|
| `main` | Beş görevde hangi yöntem doğru uzmanı buluyor? | [15 koşu](results/main.csv) |
| `scale` | Yirmi tam permütasyonda kaç uzman ziyaret ediliyor? | [5 koşu](results/scale.csv) |
| `drift` | Ortak katman güncellenince işaretler ve görev doğruluğu nasıl değişiyor? | [30 koşu](results/drift.csv) |
| `sensitivity` | Devir eşiği ve görev sırası son göreve erişimi nasıl etkiliyor? | [40 koşu](results/sensitivity.csv) |

## Yöntem ve ölçüm

- [Veri ve model](experiments/model.py) her 8×8 görüntüyü 64 sayı olarak alır. Ana deneyde her görev için 96 ReLU nöronlu bir uzman eğitilir ve dondurulur. Bu düzenek parametre izolasyonunun basitleştirilmiş bir örneğidir.
- Split görevleri 0–1, 2–3, 4–5, 6–7 ve 8–9 çiftleridir. Permütasyonlarda görev başına aynı görüntülerin piksel konumlarının %25'i veya tamamı karıştırılır. Eğitim ve test kimlikleri ayrıdır.
- Her tekrarda verilerin %30'u test için ayrılır. Kalanların dörtte biri devir eşiğini belirlemek için kullanılır. Bütün uzmanlar geri kalan örneklerle eğitilir. Yönlendirme sırasında gerçek görev ve rakam etiketleri verilmez.
- [Merkez karşılaştırmaları](baselines/centers.py) her görüntüyü aynı dondurulmuş ilk uzmanın gizli katmanında veya doğrudan piksel uzayında ölçer. [Değerlendirme](experiments/evaluate.py) uzman seçimi ile rakam tahminini ayrı hesaplar.
- [Deney defteri](reference/Gorev_Yonlendirme.ipynb) ilk yöntemlerin matematiksel açıklamasını, kaynaklarını ve çalıştırılmış örnekleri içerir. Sonraki sınıf merkezi kontrolleri Python modüllerindedir. Defterdeki isteğe bağlı MNIST bölümü ayrı TensorFlow kurulumu ve veri indirme gerektirir. Buradaki sonuçlar Digits'e aittir.

## Günlük deneyler

[19 Aralık 2026 deneyinde](daily/2026-12-19/) ReLU'nun sıfırladığı negatif değerlerin yönlendirmeye katkısı sınandı. Her tarih klasörü ilgili Python kodunu, tekrar sonuçlarını ve Türkçe değerlendirmeyi içerir.

Bu çalışmanın sonuçları keşif amaçlıdır. Aynı küçük veri kümesinde tekrarlanan karşılaştırmalar, yeni verilerdeki başarıyı veya literatürde ilk olmayı kanıtlamaz.
