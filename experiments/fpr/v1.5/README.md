# V1.5 · Boş yankı yerine sesin tepesini dinlemek

20 Aralık 2026 · 18.12 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_5.py) · [Özgün sınama](FPR_sonuclar_v1_5.csv) · [Ek sınama](ek_sinama.csv) · [Boş ve dolu gruplar](gruplar.csv)

**Kısa sonuç.** V1.5, V1.4'ün çevre sesi sorununu kısmen düzeltti. Yeni örneklerde verinin türünü %89,38, altı kaynaktan hangisine ait olduğunu %64,54 doğrulukla seçti. İki benzer ses veya hareket kaynağı arasında hâlâ zorlanıyor.

## Ölçüm öncesindeki plan

[V1.4'te](../v1.4/) 85 doğru çevre kararının 34'ü tamamen boş orta haritalardan geldi. Odayı tarif eden ortalamaya çok sayıda boş yankı katınca gerçek sesler o ortalamadan uzaklaşabilir.

**Tek değişiklik.** Her iki ses kaynağında ortadaki 128 ms'nin 8×8 haritası bütünüyle sıfırsa aynı kaydın en enerjik 128 ms'sini al. Tek bir sıfır dışı bileşen varsa ortayı koru. Kural referans, kalibrasyon ve test için aynı. Dört bölgede basınç, yayılım ve diğer beş yoklamayı değiştirmedik. Görüntü ve hareket girdileri de sabit.

Öngörü, altı oda açıkken ESC-10 doğruluğunda V1.4'ü ortalamada ve en az dört bölmede geçmek, çevreden konuşmaya gidişi azaltmaktı. Aynı kuralları ayrıca önceki deneylerde seçilmemiş örneklerle sınamayı planladık. [Plan ve örnekleme ayrıntıları](plan.md) ölçümden önce yazıldı.

## Ölçülen sonuçlar

Yüzdeler 101–105 tohumlarının ortalaması. ± işareti beş bölmenin örnek standart sapmasıdır. Doğruluk ve makro F1 askıdan önce hesaplandı.

| Sınama ve ses kesiti | Altı oda | Makro F1 | Çevre doğru | Çevre → konuşma | Konuşma doğru | Konuşma → çevre |
|---|---:|---:|---:|---:|---:|---:|
| Özgün · V1.3 tepe | 63,42 ± 3,87 | 62,60 | 26,75 | 37,25 | 66,75 | 23,75 |
| Özgün · V1.4 orta | 64,96 ± 1,62 | 63,65 | 21,25 | 42,00 | 73,25 | 15,75 |
| **Özgün · V1.5 koşullu** | **64,33 ± 1,83** | **63,86** | **29,25** | **35,00** | **67,00** | **22,50** |
| Ek · V1.3 tepe | 64,50 ± 3,68 | 63,62 | 28,00 | 38,00 | 66,50 | 25,25 |
| Ek · V1.4 orta | 65,08 ± 3,62 | 63,85 | 22,75 | 41,50 | 76,00 | 16,50 |
| **Ek · V1.5 koşullu** | **64,54 ± 3,38** | **63,67** | **25,50** | **38,00** | **70,50** | **22,50** |

**Birincil hedef karşılandı.** V1.5 eksi V1.4 çevre doğruluğu farkları 0 / +11,25 / +11,25 / +8,75 / +8,75 puan. Ortalama +8,00 ± 4,64 puan. Çevreden konuşmaya gidiş 7 puan azaldı. Buna karşılık konuşma doğruluğu 6,25 puan düştü. Ek sınamada çevre kazancı +2,75 ± 2,71 puana indi. V1.3 ile karşılaştırınca çevre farkı özgün sınamada +2,50, ek sınamada −2,50 puan oldu.

**Asıl değişiklik nerede?** Özgün 34 boş orta kesitte V1.4'ün 34 doğrusu V1.5'te 10'a indi. Dolu 366 kayıtta ise 51'den 107'ye çıktı. Bu 366 girdinin kesiti aynen kaldı. Başarının artması, oda ortalamaları ve ortak uzaklık ölçeklerindeki değişimin kararı etkilediğini gösteriyor. Bu ikisinin etkisini ayrı ölçmedik. Ek sınamada da 37 boş kayıtta 37 → 11, dolu 363 kayıtta 54 → 91 doğru gördük.

## Benzer kaynakları gerçekten ayırıyor mu?

Ek sınamadaki her yöntem aynı koşullu haritaları görüyor. İlk iki sütun altı adaylı kararın sonuçları. Son üç sütun yalnızca teşhis için doğru türün iki adayıyla sınırlandırılmış sonuçlar. Ana karara gerçek tür veya görev etiketi verilmedi.

| Yöntem | Doğru kaynak | Doğru tür | İki görüntü | İki ses | İki hareket |
|---|---:|---:|---:|---:|---:|
| V1.5 bölgesel 28 | 64,54 | 89,38 | 92,63 | 65,38 | 62,38 |
| Doğrudan harita 64 | 60,13 | 83,38 | 85,75 | 68,50 | 66,50 |
| Küresel 7 | 62,88 | 87,17 | 92,13 | 65,50 | 62,63 |
| Rastgele 28, 32 çekiliş ortalaması | 56,64 | 80,54 | 82,63 | 68,59 | 62,67 |

Haritaya göre altı odada +4,42 ± 3,39 puan kazanıyoruz. Ancak yalnızca ses çiftinde −3,13 ± 6,92 ve hareket çiftinde −4,13 ± 4,85 puan gerideyiz. Farklar bölmelere göre değişiyor. Altı seçenek açıkken WISDM örneklerinin %46'sı HAR'a gitti. V1.5'in askı oranı özgün ve ek gruplarda %11,13 ve %10,25, kabul doğruluğu %66,81 ve %66,94. İlk üç odada üçten altı adaya geçiş kaybı sırasıyla 20,67 ve 18,50 puan. Burada yalnız kaynak seçimini ölçtük. Nihai sınıf başarısı ya da ağırlık unutması hakkında çıkarım yapamayız.

## Veri ve genelleme sınırı

[V1.3 kaynakları ve dönüşümleri](../v1.3/) aynı sırada kullanıldı. Her bölmede Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM için 240 referans, 80 kalibrasyon, 80 özgün test ve 80 ek test örneği var. Beş bölmede toplam 2.400 ek örnek seçildi.

Ek grupta eski beş bölmenin hiçbirinde kullanılmamış indeksler alındı. HAR'da önceki pencerelerin komşuları da dışarıda. Görüntülerde resmî test, konuşma ve harekette ilgili bölmenin test kişi grupları korundu. Çevre odası [ESC-50](https://github.com/karolpiczak/ESC-50) içindeki diğer 40 sınıftan 400 farklı özgün kayıtla sınandı. ESC-10 ile ortak kayıtlar çıkarıldı. Üç sınıf-kat çiftinde ikinci özgün kayıt bulunmadığından eksikler aynı sınıfın diğer katlarından tamamlandı. Bu yeni sınıfların tümü yalnızca testte kullanıldı.

Özgün test önceki sürümlerde tekrar kullanıldı. Ek test yeni içerik sağlıyor, ancak aynı veri koleksiyonlarından geliyor. Konuşmacılar, cihazlar ve kayıt ortamları önceki testlerle örtüşebilir. Ön işleme veri biçimini biliyor. Beş bölmenin referansları da örtüşüyor. Tamamen yeni bir cihaz veya veri türüne genelleme henüz gösterilmedi.

## Karar ve V1.6

V1.5'in çevre avantajı yeni içerikte V1.3'e karşı tersine döndü. V1.3'ü genel karşılaştırma noktası olarak koruyoruz. V1.6'da V1.5 kesitini sabit tutup tek değişiklikle aynı tür ayrımını sınayacağız. Her yoklamanın dört bölgedeki tepkisini dört ayrı konum yerine ortak düzey, sağ-sol, üst-alt ve çapraz fark olarak okuyacağız. Bu sabit, dik ve birim uzunluklu dönüşümden sonra aynı eksen ölçekleme kuralını kullanacağız. Boyut yine 28. Ölçekleme kapalıyken iki gösterimin uzaklıklarının aynı olması matematiksel kontrolümüz.

Ana ölçüt ses ve hareket çiftlerindeki doğrulukların eşit ağırlıklı ortalaması. V1.5'e karşı en az dört bölmede artış, her iki çiftte ortalama iyileşme ve altı odada makro F1 kaybı olmaması aranacak. Yeni sınama bulunamazsa tekrar kullanılan gruplar keşif olarak işaretlenecek.

## Tekrar ve maliyet

Hiçbir model eğitilmedi. Referanslardan oda ortalamaları ve eksen saçılımları hesaplandı. Askı eşiği yalnızca görülen odaların kalibrasyon marjlarının 10. yüzdeliği. İki testte aynı eşikler kullanıldı. Altı oda için merkez ve iki toplam dizisi 1.792 bayt, yeni oda başına 224 bayt. Sayaçlar, geçici diziler ve çevrimdışı kalibrasyon hariç. Karar altı adet 28 bileşenli uzaklık gerektiriyor. Karşılaştırma kodu iki kesiti de hesaplar. Tek başına V1.5'te ikinci kesit yalnızca boş orta haritalarda gerekir.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Yaklaşık 1,1 GB arşiv önbellekteyse ilk komuta `--offline` ekleyin.

```bash
python -B experiments/fpr/v1.5/FPR_deney_v1_5.py --data data_fpr --out tekrar
for f in FPR_sonuclar_v1_5.csv ek_sinama.csv gruplar.csv; do cmp "tekrar/$f" "experiments/fpr/v1.5/$f"; done
python -B experiments/fpr/v1.5/test_v1_5.py -v
```

İki sonuç dosyasında ayrı ayrı 300 satır var. Her tohum, kesit, yöntem ve adım ayrı. `k_i_j` gerçek i odasından j'ye giden örnek sayısıdır (0–5). Ek sınamada 4 numaralı oda yine çevredir. `gruplar.csv` içindeki ESC40 etiketi yalnızca ek gruptaki 40 sınıfı belirtir. Boş referans ve kalibrasyon sayıları grup satırlarında tekrar eder, toplanmaz.
