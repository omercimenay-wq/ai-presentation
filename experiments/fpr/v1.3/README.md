# V1.3 · Altı farklı veri kaynağı aynı anda yarışırsa

20 Aralık 2026 · 14.25 İstanbul · [Deney](FPR_deney_v1_3.py) · [Veri hazırlığı](veri.py) · [Sonuçlar](FPR_sonuclar_v1_3.csv) · [Sürüm dizini](../)

**Bulgu.** Bölgesel yankı profili, görüntü, ses ve hareket ayrımında %88,50'ye ulaştı. Altı odadan doğru olanı seçme başarısı %63,42 oldu. En büyük sorun çevre sesleriydi. Aynı yankı bazen konuşmaya, bazen harekete benziyordu.

### V1.2'den ne değişti?

[V1.2](../v1.2/) rakam çiftlerini ve yapay çizgileri ayrı deneylerde ölçmüştü. Farklı kaynakların aynı sistemde birbirini ne kadar karıştırdığını bilmiyorduk. V1.3 yeni bir darbe eklemedi. V1.2'nin yedi sabit yoklamasını ve dört bölgesini aynen kullandı. Değişen şey görev dizisi. V1.2'deki %67,37 ile buradaki %63,42 farklı problemleri ölçüyor.

**Önceden belirlenen soru.** Ortak bir haritayı doğrudan karşılaştırmak yerine her bölgenin basınç, vurma, bastırma, bükme, yayılım, bağlantı ve denge tepkisini ayrı okumak doğru odayı seçmeye yardım ediyor mu? Örneğin kaynağı bilinmeyen bir çevre sesi geldiğinde konuşma odasıyla da yarışıyor.

### Deney düzeni

Her kaynak tek oda. Her tohumda ve her odada sınıf dengesi gözetilerek 240 eğitim, 80 kalibrasyon, 80 test örneği seçildi. Beş tohum 101–105. Her tekrarda son aşama 480 test örneği içeriyor. Beklenen eşit rastgele seçim başarısı %16,67.

| Adım | Kaynak | Ayrım ve dönüşüm |
|---:|---|---|
| 1 | [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) | Resmî eğitim ve test, kıyafetler. 28×28 görüntü alan ortalamasıyla 8×8'e iner. |
| 2 | [FSDD](https://github.com/Jakobovski/free-spoken-digit-dataset) | Sesli rakamlar. Dört konuşmacı eğitim, birer konuşmacı kalibrasyon ve test için ayrılır. |
| 3 | [UCI HAR](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) | Resmî kişi ayrımı. Eğitimden beş kişi kalibrasyona. Telefonun toplam ivmesi. |
| 4 | [Kuzushiji-MNIST](https://codh.rois.ac.jp/kmnist/index.html.en) | Japon karakterleri. Fashion ile aynı boyut ve dönüşüm, resmî test. |
| 5 | [ESC-10](https://github.com/karolpiczak/ESC-50) | ESC-50'nin on çevre sesi sınıfı. Resmî beş gruptan üçü eğitim, biri kalibrasyon, biri test. Aynı özgün kayıttan kesitler ayrılmaz. |
| 6 | [WISDM](https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset) | Telefon ivmesi. Katılımcılar 31/10/10 ayrılır. Aynı kişi aynı tekrarda tek bölümde kalır. |

İki seste de 8 kHz'de en enerjik 128 ms alınır. İki hareket kaynağında da yürüme, oturma ve ayakta durma seçilir. Üç eksenli ivmenin büyüklüğü, iki saniye ve 20 Hz'e getirilir. Ses ve hareket için sekiz zaman noktasında sekiz frekans bandı ölçülür. Her 8×8 haritadaki değerler o haritanın en yüksek değerine bölünür. Tamamen boş harita sıfır kalır.

Veri hazırlığı ölçüm biçimini biliyor. Oda seçiciye sadece 8×8 değerler veriliyor. Kayıt süresi, kişi kimliği, dosya adı ve görev etiketi verilmiyor. Dönüşümün kendisi kaynak hakkında ipucu taşıyabilir. Bu yüzden deney, tamamen biçime kör genellemeyi kanıtlamıyor.

Her adımda yeni odanın ortalaması ve o ana kadar görülen eğitim verisinin eksen toplamları ile kare toplamları güncellenir. Önceki odaların merkezleri yeniden öğrenilmez. Harita ve sıralı harita doğrudan Öklid uzaklığını, diğer yöntemler görülen eğitim verisinin eksen sapmalarıyla ölçeklenmiş uzaklığı kullanır. En yakın iki mesafenin farkı toplamlarına bölünür. Görülen odaların ayrı kalibrasyon örneklerinde en düşük %10'luk marj askı eşiğini belirler. Ana doğruluk ve makro-F1, askıya alma öncesinde tüm örneklerle hesaplanır.

### Sonuçlar

Değerler yüzde cinsinden beş tohumun ortalaması ± örnek standart sapmasıdır. Tür sütununda, örneğin çevre sesini konuşma odasına vermek doğru tür ama yanlış oda sayılır.

| Ölçüm | Oda doğruluğu | Makro-F1 | Tür | Askı | Kabul doğruluğu |
|---|---:|---:|---:|---:|---:|
| Ortak harita, 64 | 59,12 ± 2,26 | 56,57 | 80,92 | 8,83 | 60,74 |
| Sıralı harita, 64 | 49,04 ± 4,35 | 48,28 | 74,21 | 9,29 | 50,23 |
| Küresel, 4 | 59,71 ± 3,98 | 58,84 | 85,00 | 11,08 | 63,08 |
| Küresel, 7 | 61,92 ± 5,35 | 60,84 | 85,67 | 9,54 | 64,14 |
| Bölgesel, 16 | 59,88 ± 4,53 | 59,42 | 87,88 | 10,75 | 62,20 |
| **Bölgesel, 28** | **63,42 ± 3,87** | **62,60** | **88,50** | **11,00** | **65,82** |
| Konumları karıştırılmış, 28 | 58,48 ± 3,75 | 57,52 | 85,51 | 10,15 | 60,55 |
| Rastgele projeksiyon, 28 | 54,54 ± 2,29 | 52,23 | 77,29 | 10,12 | 56,40 |

**Nerede işe yaradı?** 28 bileşenli bölgesel profil, ortak harita merkezine göre +4,29 ± 2,90 puan kazandı. Farklar tohum sırasıyla −0,42, +3,96, +5,00, +5,62 ve +7,29 puandı. Konumlar eğitim ve testte aynı sabit sırayla karıştırılınca 4,94 puan kaybedildi. Bu kontrol, yankının nereden geldiğinin yararlı olduğuyla uyumlu. Rastgele 28 boyutlu izdüşümden fark +8,88 puandı.

**Nerede yanıldı?** Altı seçenek açıkken oda başına başarı Fashion %79,75, FSDD %66,75, HAR %68,25, KMNIST %93,75, ESC-10 %26,75 ve WISDM %45,25 oldu. Çevre seslerinin %37,25'i konuşmaya, %21,25'i HAR'a gitti. Aynı türün iki odası arasındaki ayrımı ayrıca inceledik. Yalnız bu tanıda gerçek türle seçenekleri ikiye kısıtlayınca görüntü %92,12, ses %64,62, hareket %62,12 çıktı. Ses çiftinde doğrudan harita %71,88'e ulaştı.

**Yeni odaların etkisi.** İlk üç odanın aynı test örneklerinde başarı üçüncü adımda %91,92, altıncıda %71,58 oldu. Yuvarlama öncesi düşüş 20,33 puan. Yeni adaylar ve güncellenen uzaklık ölçekleri birlikte değişti. Bu düşüşü ağ ağırlıklarının unutması olarak yorumlayamayız. Uzmanların nihai sınıflandırması ölçülmedi.

**Kaynak aktarımı.** WISDM eklenmeden önce örneklerinin %88'i tek hareket odası HAR'a gitti. WISDM eklenince %45'i hâlâ HAR'a, %45,25'i WISDM'e gitti. İlk sonuç, hareketin genel türünü tanıma ile cihaz kaynağını ayırma arasındaki farkı gösteriyor. Doğru aktiviteyi tanıma ölçülmedi.

**Maliyet ve sınır.** Altı oda için bölgesel yöntemin 64 bit merkezleri 1.344 bayt, iki eksen toplamı 448 bayt tutar. Karar başına altı adet 28 boyutlu uzaklık ve dört bölgede yedi yoklama hesaplanır. Harita üretimi, geçici diziler ve çevrimdışı kalibrasyon bu bellek hesabına dahil değildir. Hız üstünlüğü iddiası yok. Kaynaklar arasında farklı kayıt koşulları, tek görev sırası, küçük alt kümeler ve tekrarlar arası örnek örtüşmesi var. Rakam, ses ve hareket sınıflarını kendi içinde tahmin eden bir model eğitilmedi.

### V1.4 için sınanacak tek değişiklik

En güçlü darbeyi seçmek, uzun bir çevre kaydında yalnızca ani bir sesi yakalıyor olabilir. V1.4'te iki ses kaynağında da aynı 128 ms'yi kaydın ortasından al. Diğer dört kaynak, ayrımlar ve yedi işlem sabit kalsın. Önce V1.3'ü aynı örneklerle yeniden ölç. Birincil ölçüt altı oda açıkken ESC-10 doğruluğu. Konuşma başarısını, ses çiftini, genel makro-F1'i ve harita kontrolünü de bildir. Çevre sesi kazancı konuşmadan kayıp pahasına gelirse bunu açıkça yaz. Bu fikir daha önce incelenen sonuçlara dayandığından bağımsız doğrulama gerektirir.

### Tekrarlama

Depo kökünde Python 3.12 ile çalıştırın. İlk çalıştırma yaklaşık 1,1 GB kamu arşivi indirir. Önbellek varsayılan olarak kullanıcı ana dizininde tutulur. Kaynak dosyalarının bütünlüğü [özetlerle](sha256.txt) denetlenir. GitHub ses arşivlerinde kök dizin değişebildiği için sıralı üye adları ve içerik özetleri kullanılır. Ham veri ve kişisel kayıtlar depoya eklenmez.

```bash
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 threadpoolctl==3.6.0
python -B experiments/fpr/v1.3/FPR_deney_v1_3.py
python -B experiments/fpr/v1.3/test_v1_3.py -v
```

Önbellek için `--data DIZIN`, ağsız tekrar için `--offline`, ayrı çıktı için `--output DOSYA`, bütün çekilişler için `--draws DOSYA` kullanılabilir. Sonuçların 200 satırı 5 tohum × 8 yöntem × 5 adımı içerir. Her tohumda karışık konum kontrolünde 5, rastgele projeksiyonda 32 ayrı ölçüm ortalanır. Oy birleştirme yapılmaz. `k_i_j` altıncı adımda gerçek i odasından seçilen j odasına ortalama örnek sayısıdır. İndeksler 0–5 arasıdır. Boş hücre o adımda uygulanmayan ölçümü gösterir.
