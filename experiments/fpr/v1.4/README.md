# V1.4 · Sesin hangi 128 milisaniyesini dinleyelim?

20 Aralık 2026 · 17.17 İstanbul · [V1.3](../v1.3/) · [Kod](FPR_deney_v1_4.py) · [Ölçümler](FPR_sonuclar_v1_4.csv)

## Ölçümden önceki plan

V1.3'te altı oda açıkken bölgesel profil çevre seslerinin (ESC-10) %26,75'ini tanıdı. %37,25'ini konuşmaya (FSDD) gönderdi. Konuşma doğruluğu %66,75'ti. Uzun bir kayıtta en sert tokadı bulmak, çevrenin sürekli yankısını kaçırıp konuşmadaki kısa bir patlamaya benzeyen anı seçiyor olabilir.

**Tek değişiklik.** İki ses kaynağında da en enerjik 128 ms yerine kaydın ortasındaki 128 ms alınacak. V1.3'ü önce yeniden çalıştıracağız. Aynı kayıtlar, diğer dört kaynak, oda sırası, 101–105 tohumları, 8 kHz, 1.024 örnek, spektrum, ölçekleme, yedi yoklama, dört bölge, uzaklık ve askı kuralı sabit. Referanslar ve kalibrasyon da ilgili kesit kuralını kullanacak. Başka pencere denenmeyecek.

**Karar ölçütü.** Birincil sonuç altı oda açıkken askı öncesi ESC-10 doğruluğu. Ortalama artar ve beş eşleşmiş bölmenin en az dördünde yükselirse kazanımı tutarlı sayacağız. Çevreden konuşmaya giden payın azalması önerilen açıklamayı destekler. Ortalama gerilerse hipotez zayıflar. Karışık sonuçta kanıt belirsiz kalır. Konuşma doğruluğu veya genel makro F1 ortalamada düşerse orta kesiti varsayılan yapmayacağız. Ayrıca ters yöndeki karışmayı, yalnız ses çiftini, doğrudan haritayı ve tamamen boş kesitleri izleyeceğiz. Bunlar keşif ölçütleridir.

## Ölçümden sonra

**Orta kesit hedefi tutturamadı.** ESC-10'da 400 karardan 54'ü düzeldi, 76'sı bozuldu. Doğru karar sayısı 107'den 85'e indi. Konuşmaya giden çevre sesleri 149'dan 168'e çıktı. Konuşma tarafında ise 65 hata düzeldi, 39 doğru bozuldu. Genel ortalama bu zıt değişimleri gizliyor.

Altı oda açıkken beş bölmenin ortalamaları yüzde cinsinden. Fark sütunu aynı kayıtlarda orta eksi tepe, yüzde puan ± örnek standart sapması. Son iki sütun aynı 8×8 haritada doğrudan merkez kontrolü.

| Ölçüt | FPR tepe | FPR orta | FPR farkı | Harita tepe | Harita orta |
|---|---:|---:|---:|---:|---:|
| **Çevre doğru** | **26,75** | **21,25** | **−5,50 ± 5,77** | 20,00 | 18,50 |
| Çevre → konuşma | 37,25 | 42,00 | +4,75 ± 6,09 | 37,50 | 41,00 |
| Konuşma doğru | 66,75 | 73,25 | +6,50 ± 18,17 | 82,50 | 77,00 |
| Konuşma → çevre | 23,75 | 15,75 | −8,00 ± 17,36 | 9,25 | 16,50 |
| Yalnız iki ses arasında¹ | 64,62 | 65,25 | +0,62 ± 10,26 | 71,88 | 68,00 |
| Tüm odalarda doğru | 63,42 | 64,96 | +1,54 ± 2,66 | 59,12 | 59,50 |
| Makro F1 | 62,60 | 63,65 | +1,05 ± 2,85 | 56,57 | 57,41 |
| Askı | 11,00 | 9,83 | −1,17 ± 2,99 | 8,83 | 8,21 |
| Kabul edilenlerde doğru | 65,82 | 66,72 | +0,90 ± 2,97 | 60,74 | 61,21 |

¹ Yalnız tanı amacıyla gerçek tür bilindiğinde iki aday arasında yapılan karşılaştırma. Ana kararda altı oda da açık. Doğruluk ve F1 askı öncesi. Farklar yuvarlamadan önce hesaplandı.

101–105 sırasıyla çevre doğruluğu değişimleri **+1,25 / −10 / −12,50 / −1,25 / −5** puan. Konuşmadaki ortalama artış da yalnız iki bölmeden geliyor. V1.3'teki boş ses haritası sayısı sıfırken ortadan kesilen 400 çevre kaydının **34'ünde (%8,5)** harita tamamen sıfırdı. Konuşmada bu sayı sıfır kaldı. Ortadan kesmek bazı olayları kaçırıyor olabilir. 34 boş harita tek başına 22 net hatanın nedenini göstermez. Referans merkezleri ve ölçekler de değişiyor.

**Diğer odalar.** İlk üç odanın doğruluğu üçten altı odaya geçince tepede %91,92'den %71,58'e, ortada %92,33'ten %74,83'e düştü. WISDM eklenmeden HAR'a gidiş %88'den %92,50'ye, eklendikten sonra WISDM doğruluğu %45,25'ten %50,25'e çıktı. Ses dışı haritalar sabitken de yeni rakipler ve ortak ölçekler kararı etkileyebilir. Yalnız aynı tür çiftinde görüntü %92,12 → %92,50, hareket %62,12 → %63,75. Ölçüm kaynak seçimini kapsıyor. Nihai sınıf başarısı ve ağın unutması ölçülmedi.

## V1.5 kararı

**V1.3 tepe kuralını koruyoruz.** V1.5'te boş haritaların etkisini ayırmak için V1.4'e tek bir kontrol eklenecek. Her iki ses kaynağında yalnızca orta harita tamamen sıfırsa aynı kaydın en enerjik 128 ms'sine dön. Bu kuralı referans, kalibrasyon ve testte aynı uygula. Diğer her şeyi sabit tut. V1.4'e göre ESC-10 doğruluğunun beş bölmenin en az dördünde ve ortalamada yükselmesi, çevre → konuşma oranının azalması bekleniyor. Boşluk giderildiği halde kayıp sürerse başka nedenler aranacak. V1.3'e göre çevre, konuşma ve makro F1'i de raporla. V1.4'ü geçmek tek başına benimsemek için yeterli değil.

## Denetimler, maliyet ve tekrar

[V1.3 kaynakları ve ayrımları](../v1.3/) aynen kullanıldı. Fashion-MNIST, FSDD, HAR, Kuzushiji-MNIST, ESC-10 ve WISDM sırayla eklendi. Oda başına 240 referans, 80 kalibrasyon ve 80 test örneği var. Konuşmacı, çevre kaydının kaynak grubu ve hareket katılımcıları aynı bölmede ayrıldı. Seslerin içerik ve sıra eşleşmesi denetlendi. Dolgu eklenmedi. Her harita kendi tepesine bölündü. Ön işleme biçimi biliyor. Cihaz ve kayıt ortamı ipuçları kalabilir. ESC-10'un beş test katı 400 kaydı birer kez kapsıyor. V1.3 aynı kayıtları kullandı, referans kümeleri örtüşüyor ve yeni bağımsız sınama yok. Sonuç keşif niteliğinde.

Model eğitilmedi. Her bölgede basınç ve yayılım dahil yedi tepki ayrı tutuldu. Görülen referansların eksen sapmalarıyla ölçeklenen en yakın oda ortalaması seçildi. Harita kontrolünde doğrudan Öklid uzaklığı kullanıldı. Askı eşiği görülen odaların kalibrasyon marjlarının 10. yüzdeliğinden geldi. Testten ayar seçilmedi. Altı oda için 28 boyutlu merkezler ve iki toplam dizisi 1.792 bayt tutar. Sayaçlar, geçici diziler ve çevrimdışı kalibrasyon hariç. Her yeni oda 224 bayt ve bir uzaklık hesabı ekler. Orta kesit enerji taramasını kaldırır, kod çözme ve yeniden örnekleme devam eder.

Depo kökünde Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 ve threadpoolctl 3.6.0 ile çalıştırın. İlk çalıştırma yaklaşık 1,1 GB arşiv indirir. Hazır arşivlerde ilk komuta `--offline` ekleyin.

```bash
python -B experiments/fpr/v1.4/FPR_deney_v1_4.py --data data_fpr --output tekrar_v1_4.csv
cmp tekrar_v1_4.csv experiments/fpr/v1.4/FPR_sonuclar_v1_4.csv
python -B experiments/fpr/v1.4/test_v1_4.py -v
```

CSV'de 2 kesit × 5 tohum × 8 yöntem × 5 adım var. V1.3'ün 200 satırı yeniden üretildi. `k_i_j` sıfırdan başlayan sırayla gerçek i → tahmin j sayısı. `diger_ses` karşı ses odasına giden yüzde. `bos_harita`, `duzelen` ve `bozulan` örnek sayılarıdır. Son ikisi tepeye göre orta kesitte hesaplanır. Boş alanlar uygulanmayan ölçümlerdir.
