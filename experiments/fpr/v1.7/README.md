# V1.7 · Hangi yankıya daha çok ağırlık vermeli?

20 Aralık 2026 · 20.22 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_7.py) · [Sonuçlar](FPR_sonuclar_v1_7.csv) · [Farklar](farklar.csv) · [Cihaz sınaması](cihaz.csv)

**Karar.** V1.5'i koruyoruz. V1.7 ses çiftinde beş bölmede de küçük bir kazanç sağladı. Hareket çiftinde dört bölmede geriledi. Altı oda doğruluğu ve makro F1 beş bölmenin tamamında düştü.

## Ölçüm öncesindeki plan

[V1.6](../v1.6/) bölgesel farkları öne çıkarınca ses ayrımı 1,69 puan arttı, hareket ayrımı 3,81 puan düştü. Ölçekleme kapatılınca V1.5 ve V1.6 uzaklıkları aynı kaldı. Bu yüzden V1.5'e döndük ve yalnızca ölçeğin hesabını değiştirdik.

Bir tokatta metalin yankısı sürekli güçlü, ahşabınki sürekli zayıf olsun. İkisini aynı havuzda ölçersek yankı çok değişken görünür. Oysa her malzeme kendi içinde tutarlı olabilir. V1.5 her tepkinin uzaklığa katkısını tüm referansların ortak standart sapmasıyla ölçekler. V1.7 her örneğin **kendi oda ortalamasından** sapmasını alır. Karelerini tüm odalarda toplar, görülen örnek sayısına böler ve karekök alır. Her tepki için çıkan tek ölçek bütün adaylara uygulanır.

[Önceden belirlenen koşullar](plan.md) ses ve hareket çiftlerinde ayrı ayrı ortalama artış, iki çiftin ortalamasında en az dört tohumda kazanç ve altı odada makro F1 kaybı olmamasıydı. V1.5'in koşullu ses kesiti, dört bölge, basınç ve yayılım dahil yedi yoklama, merkezler ve karar kuralı sabit kaldı.

## Ölçümden sonra

V1.5'in özgün ve ek gruplarını her tohumda eşit ağırlıkla ortaladık. Sonuçlar yüzde, ± beş tohumun örnek standart sapması. **Ses ve hareket sütunları yalnız iki adaylı tanı ölçümüdür.** Asıl kararda altı oda açıktır ve tür bilgisi verilmez.

| Yöntem | Ses | Hareket | Çift ort. | Altı oda | Makro F1 |
|---|---:|---:|---:|---:|---:|
| Doğrudan harita 64 | 67,25 | 65,44 | 66,34 | 59,21 ± 1,64 | 57,15 |
| Küresel 7 | 65,13 | 60,56 | 62,84 | 61,77 ± 2,72 | 60,70 |
| Ölçeksiz 28 | 64,19 | 54,31 | 59,25 | 52,79 ± 2,50 | 51,70 |
| V1.6 | 67,13 | 58,69 | 62,91 | 62,50 ± 2,14 | 62,32 |
| **V1.5** | **65,44** | **62,50** | **63,97** | **64,44 ± 2,40** | **63,77** |
| **V1.7** | **66,19** | **60,88** | **63,53** | **63,46 ± 1,62** | **62,79** |

V1.7 eksi V1.5, seste +0,75 ± 0,28 ve harekette −1,63 ± 2,34 puan. Çift ortalaması 101–105 sırasıyla −1,56 / −1,25 / −0,31 / −0,31 / +1,25 puan değişti. Ortalama −0,44 ± 1,10 puan. Altı oda doğruluğu −0,98 ± 0,86 puan değişti. Farklar yuvarlamadan önce hesaplandı.

Altı aday açıkken konuşma %68,75'ten %70,75'e çıktı. WISDM %47,75'ten %43,25'e indi. WISDM'in HAR'a gidişi %44,88 → %46,63, çevre sesine gidişi %6,75 → %9,38 oldu. Oda içinde tutarlı bir tepki, benzer iki hareket kaynağını ayırmaya yetmeyebilir. Hangi tepkinin kayba neden olduğunu henüz ayırmadık.

İlk üç odanın doğruluğu üçten altı adaya geçince V1.5'te 19,58, V1.7'de 20,58 puan düştü. İki yöntemde de askı %10,69. Kabul edilenlerde doğruluk %66,88 → %66,06. Ana ölçüler askı öncesi. V1.6'nın tekrar kullanılan 300 örneğinde de V1.5 %64,00, V1.7 %63,33 oldu. Bu çalışma oda seçimini ölçüyor. Nihai sınıf tanıma ve bir ağın unutması ölçülmedi.

## İlk kez sınanan cihaz

[WISDM](https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset) için her bölmede testteki 10 kişinin yürüme, oturma ve ayakta durma sayılarını eşleştirdik. 400 telefon kararını 400 ayrı saat penceresiyle karşılaştırdık. Saat kayıtları hiçbir referans veya kalibrasyonda yok. İki hareket odasından birini seçmek doğru tür, yalnız WISDM'i seçmek doğru kaynak sayıldı.

| Yöntem | Telefon → WISDM | Saat → WISDM | Telefon → hareket | Saat → hareket |
|---|---:|---:|---:|---:|
| Harita | 32,75 | 24,50 | 66,25 | 55,00 |
| V1.5 | 48,25 | 41,00 | 92,00 | 78,00 |
| V1.7 | 43,00 | 34,50 | 88,75 | 73,00 |

V1.5'in hareket türündeki kaybı 14,00 ± 7,97 puan. Beş tohumda da düşüş var. Çevre sesi seçimi telefonda 29/400, saatte 74/400 oldu. Eşleştirme kişi ve etkinlik düzeyinde. Aynı anı garanti etmiyor. Cihaz, vücuttaki konum ve hareket biçiminin etkilerini ayıramıyoruz. Saat, WISDM koleksiyonundan yeni bir cihaz sınamasıdır. Yeni bir veri koleksiyonuna genelleme göstermez.

## V1.8 kararı

V1.5'in sabit özetleriyle bu 14 puanlık kaybı **daha önce kullanılmamış koşu kayıtlarında** sınayacağız. Tek değişken sınama etkinliği olacak. Aynı test kişilerinden eşit sayıda telefon ve saat örneği seçilecek. Hareket türü doğruluğu saatte ortalamada ve en az dört bölmede düşerse cihaz farkı için ek destek sayacağız. Aksi durumda bulguyu yürüyüş, oturma ve ayakta durma koşullarıyla sınırlayacağız. Koşu hiçbir oda özetine eklenmeyecek.

## Tekrar ve sınırlar

[V1.3 veri kaynakları](../v1.3/) ve [V1.6 ayrımları](../v1.6/veriler.py) kullanıldı. 101–105 tohumları, oda başına 240 referans ve 80 ayrı kalibrasyon. Askı eşiği kalibrasyondaki göreli uzaklık farkının 10. yüzdeliğidir. Model eğitilmedi. Ön işleme veri biçimini biliyor. Sesler 8 kHz'de 128 ms, ivmeler 20 Hz'de iki saniye. Dolgu eklenmedi. Her 8×8 harita kendi tepesine bölündü. Bölme içinde kişiler veya ses kayıt grupları ayrıldı. Bölmeler arasında örtüşme ve eski testlerin tekrarı var. Sonuçlar keşif amaçlı.

V1.7 oda başına 224 bayt ve ortak kare toplamı için 224 bayt kullanır. Altı odada 1.568 bayt, V1.5'te 1.792 bayt. Sayaçlar ve geçici çalışma dizileri hariç. Her kararda altı adet 28 boyutlu uzaklık hesaplandı.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıkları](../v1.3/) ile çalıştırın. Arşivler hazırsa ilk komuta `--offline` eklenebilir.

```bash
python -B experiments/fpr/v1.7/FPR_deney_v1_7.py --data data_fpr --out tekrar
for f in FPR_sonuclar_v1_7.csv cihaz.csv farklar.csv; do cmp "tekrar/$f" "experiments/fpr/v1.7/$f"; done
python -B experiments/fpr/v1.7/test_v1_7.py -v
```

CSV'de `yeni`, V1.6'nın 300 örnekli grubunun eski adıdır. `k_i_j` gerçek i odasından j'ye giden sayıdır. Sıra Fashion, FSDD, HAR, KMNIST, ESC ve WISDM (0–5). `eklenmeden_HAR` özgün WISDM testinin altıncı oda açılmadan önce HAR'a giden yüzdesidir.

**Yakın çalışma.** [Tibshirani, Hastie, Narasimhan ve Chu, PNAS, 2002](https://doi.org/10.1073/pnas.082099299) grup içi saçılımla standartlaştırılmış merkezler kullanır. V1.7 bu bilinen ölçekleme fikrini sabit yankılarda sınar. Merkez küçültme, özellik seçme veya ayar arama uygulanmaz.
