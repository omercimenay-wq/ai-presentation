# V1.10 · Güçlü yankının hangi satırda olduğu önemli mi?

21 Aralık 2026 · 05.27 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_10.py) · [Cihaz](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_10.csv) · [Farklar](farklar.csv) · [Özet](ozet.csv) · [Aktarım](aktarim.csv)

**Koşuda evet.** Harita kontrolünde aynı dört değeri küçükten büyüğe dizince WISDM kaynağını seçme oranı telefonda %67,68'den %16,22'ye, saatte %67,75'ten %23,02'ye indi. Önceki üç etkinlikte bu büyüklükte bir kayıp görülmedi. V1.5'in yankı profili sabit kaldı.

## Ölçüm öncesi plan

[V1.9](../v1.9/) frekansları ortalayınca 46,98 ve 40,09 puan kaybetti. [Zaman boyunca ortalama](../v1.9/yan-deneyler/ortalama-ekseni/) aynı kayba yol açmadı. Bir tokadın yankısı aynı şiddette olsa da güçlü olduğu frekans farklı olabilir.

Yalnız tam harita kontrolünde, her 4×4 bölgenin her sütununda dört değeri sıraladık. Örneğin (0, 1, 0, 0) ve (0, 0, 1, 0) artık aynı (0, 0, 0, 1) dizisini veriyor. Toplam, saçılım ve enerji korunuyor. Her odanın referans, kalibrasyon ve testine aynı işlemi uyguladık. Yeniden normalizasyon yok.

V1.9'un ölçütü, altı oda açıkken askı öncesi doğru WISDM seçiminin iki cihazda da ortalamada ve en az dörder tohumda düşmesiydi. Ana grup V1.8'in koşu pencereleri. Ek sınamalar kararı değiştirmiyor.

## Gözlenen sonuçlar

Yüzdeler beş tohumun eşit ağırlıklı ortalaması. Her hücre telefon / saat sırasındadır. WISDM sütunu yalnız koşu grubuna, diğerleri tüm odalara ait. Kabul, askıya alınmayanlarda doğruluk.

| Yöntem | WISDM | Altı oda | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| **V1.10 sıralı** | **16,22 / 23,02** | 56,72 / 57,81 | 54,56 / 56,18 | 9,45 / 9,21 | 58,03 / 59,17 |
| V1.9 ortalama | 20,70 / 27,66 | 55,49 / 56,58 | 53,54 / 55,11 | 9,45 / 10,28 | 57,50 / 58,70 |
| V1.5 bölgesel | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| V1.7 oda içi ölçek | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |

**Her iki cihazda 5/5 düşüş.** Tam harita eksi sıralı harita için eşleşmiş yüzde puan farkları ve örnek standart sapması aşağıda.

| Koşu | 101 | 102 | 103 | 104 | 105 | Ortalama ± ss |
|---|---:|---:|---:|---:|---:|---:|
| Telefon | 46,25 | 42,86 | 55,00 | 50,68 | 62,50 | 51,46 ± 7,68 |
| Saat | 46,25 | 39,68 | 45,00 | 45,21 | 47,50 | 44,73 ± 2,99 |

- Telefonda kaybedilen 195 doğru kararın 153'ü HAR'a, 42'si çevre sesine gitti. Düzelme yok. Saatte 172 kaybın 73'ü HAR'a, 99'u çevre sesine gitti. Üç karar düzeldi. Ters yönde HAR → WISDM 85/400'den 108/400'e çıktı.
- İlk üç odanın başarısı altı oda açılınca tam haritada %93,50 → %69,92, sıralıda %92,17 → %70,17 oldu. Görüntü çiftindeki karşılıklı hata 125/800 → 123/800, ses çiftinde 253/800 → 265/800. Diğer beş odanın testleri iki cihazda aynı olduğundan bir kez sayıldı.
- WISDM henüz yokken tam haritada telefon / saat koşularının %95,93 / %89,25'i HAR'a gitti. Askı %4,52 / %8,32 kaldı. Marj eşiği yeni kaynağı güvenilir biçimde yakalayamadı.

## Sonuç ne kadar genelleniyor?

| Sınama | Telefon farkı | Saat farkı |
|---|---:|---:|
| V1.9 ek koşu | +47,63 ± 3,07 | +46,16 ± 7,31 |
| İlk kez kullanılan koşu pencereleri | +46,29 ± 6,79 | +49,24 ± 7,63 |
| V1.7 yürüyüş, oturma ve ayakta durma | −1,25 ± 2,50 | +0,25 ± 3,69 |

Yeni koşu grubunda V1.8 ve V1.9'da seçilen tüm koşu indisleri dışlandı. Cihaz başına 376 yeni pencere var. Ana gruptaki 34 kişiye eşit ağırlık verince kayıp 48,02 / 47,39 puan. Kişiler tohumlar arasında örtüşüyor, yeni pencereler aynı kişilerden geliyor. Telefon ve saat kişi sayımları eşleşiyor, aynı anı göstermeyebilir. Cihaz ve takıldığı yerin etkileri ayrılamıyor.

[V1.6'nın](../v1.6/) tekrar kullanılan 300 ek örneğinde altı oda başarısı tam haritada %59,67, sıralıda %61,33, V1.5'te %64,00. ESC-10 dışındaki seslerden 50 kaydın sırasıyla 11, 14 ve 13'ü çevre sesine gitti. Bunlar aynı koleksiyondan. Yeni bir veri tabanına aktarım gösterilmedi.

## Yorum ve V1.11 kararı

Koşu haritalarında sayıları saklamak yetmedi. Sıralama frekans konumunu ve ardışık sütunlarda aynı frekansı takip etme olanağını birlikte bozuyor. Kayıp bu iki etkiden birine tek başına bağlanamaz. V1.5'in basınç ve yayılım tepkilerinin bu bilgiyi kullanıp kullanmadığı da hâlâ açık.

**V1.11'de** aynı sıralamayı yalnız V1.5'in yedi yoklamasından önce uygula. Bölge sayısı, 28 tepki, ölçek, uzaklık ve bölmeler sabit kalsın. Koşuda özgün V1.5'in WISDM doğruluğu sıralı V1.5'i her iki cihazda ortalamada ve en az dörder tohumda geçerse sıra katkısı yankı profilinde de desteklenecek. V1.10 sıralamasını varsayılan yapmıyoruz.

## Düzen ve tekrar

[V1.3](../v1.3/veri.py) oda sırası Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10, WISDM (0–5). Ön işleme biçimi biliyor. Görüntüde alan ortalaması, seste 8 kHz'de V1.5'in koşullu 128 ms kesiti, ivmede 20 Hz'de iki saniye. Dolgu yok. Her 8×8 harita kendi tepesine bölündü. Bölme içinde resmî görüntü testleri, konuşmacılar, ses kayıt grupları ve hareket kişileri referanstan ayrı.

Oda başına 240 referansın ortalamasına uzaklıkla seçim yapıldı. Haritalarda ölçeklemesiz Öklid uzaklığı, V1.5'te ortak standart sapma kullanıldı. Askı eşiği ayrı 80'er kalibrasyon örneğinde ilk iki uzaklığın göreli farkının 10. yüzdeliği. Koşu ve saat verileri yalnız sınamada. Hiçbir model eğitilmedi. Kararda görev etiketi kullanılmadı. Ölçülen, girdinin kaynağını bulma başarısı. Görev içi sınıflandırma ölçülmedi.

V1.10 girdi başına 16 dörtlü sıralama ve altı adet 64 boyutlu uzaklık gerektiriyor. Oda başına 512 bayt, iki ortak diziyle altı odada 4.096 bayt. V1.5'te 1.792 bayt. Sayaç ve geçici diziler hariç. İki CPU çalıştırması 55 ve 54 saniye sürdü. Beş CSV bayt bayt aynı çıktı. V1.9'un 420 ortak satırı doğrulandı.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Önbellek hazırsa ilk komuta `--offline` eklenebilir.

```bash
d=experiments/fpr/v1.10
python -B "$d/FPR_deney_v1_10.py" --data data_fpr --out tekrar_v1_10
for f in "$d"/*.csv; do cmp "$f" "tekrar_v1_10/$(basename "$f")"; done
python -B "$d/test_v1_10.py" -v
```

CSV'de `kosu` ana grup, `satir_sira64` V1.10. `k_i_j` gerçek i için seçilen j, `gecis_i_j` tam haritada i iken sıralıda j seçilen WISDM sayısıdır.
