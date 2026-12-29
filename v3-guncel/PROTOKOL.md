# Adil yarış protokolü
Yazıldığı an: sonuçlar görülmeden önce (29 Aralık 2026, gece). Sonradan yapılan her değişiklik en alta, nedeniyle eklenir.

## Veri (Sunum 1'de söz verilen üç set)
- Permuted MNIST: 10 görev, her görevde 10 rakam. Görev 1 özgün sıra, diğerleri sabit rastgele piksel sırası. 28×28.
- Split CIFAR-10: 5 görev × 2 sınıf. 32×32 renkli.
- Split CIFAR-100: 10 görev × 10 sınıf (ek olarak aynı tahminler 20 görev × 5 sınıf diye de sayılır).
- Eğitim verisinin %90'ı eğitim, %10'u doğrulama. Resmî test kümesine yalnızca seçilen ayarla bakılır.
- 3 tohum: permütasyonlar, sınıfların görevlere dağılımı (tohum 0 standart sıra) ve rastgele dönüşümler değişir.

## Yöntemler
Bizim: önceden seçilmiş altı araç + sınıf ortalaması + ortak kovaryans. Araç kodu ve listesi DEĞİŞMEZ. Renkli görüntüde her kanala ayrı uygulanır.
Eğitimsiz rakipler (sade sürümler): NCM, SLDA (piksel), RanDumb tarzı (RFF+LDA), RanPAC/ACIL tarzı (ReLU+ridge), FeCAM tarzı, görev alt uzayı.
Öğrenen kontrolcü: (a) eski veri yok, (b) bizim küçük sürümle eşit baytta eski görüntü saklayan, (c) bütün veriyi saklayan (kıyas çizgisi).

## İki lig
- Küçük lig: 304 özellik (gri) / 912 özellik (renkli). Bizim araçlar 8×8'e küçültülmüş görüntüye bakar (sunumdaki sürümün aynısı).
  RanDumb ve RanPAC tarzı aynı özellik sayısını alır, 8×8 ya da tam görüntüden hangisi doğrulamada iyiyse onu kullanır (rakibin lehine).
- Büyük lig: görüntü küçültülmez. Bizim araçların doğal boyu 3.224 / 12.576 özellik. Rastgele yöntemlere aynı boy verilir. RanDumb tarzı ayrıca daha büyük boyda denenir.

## Ayar hakkı
- Ön işlem herkese açık üç seçenek: yok / kontrast eşitleme / ortaya çekme + kontrast eşitleme. Doğrulamada seçilir.
- Büzme (shrinkage) için herkese aynı 5 değer. RanDumb'a ek olarak 4 çekirdek genişliği. Bizim için ek ayar yok.

## Ölçü
Ana ölçü: test görüntülerinin yüzde kaçı doğru göreve gitti (görev ortalaması). Ek: uzmanlarla birlikte son doğruluk, unutma, saklanan bayt.
Yan testler: gürültü, parlaklık, 2 piksel kayma, az veri (sınıf başına 20 görüntü).

## Önceden yazılmış tahmin
Permuted MNIST'te avantajımız kaybolur: araçlar komşu piksellere bakar, permütasyon komşuluğu bozar.
CIFAR'da ham piksele bakan herkes düşük kalır; araçlar rastgele dönüşümü az farkla geçebilir.
Neden testi: CIFAR'ın bütün görüntülerine TEK sabit piksel karıştırması uygulanır. Avantaj komşuluktan geliyorsa bizimki düşmeli, RanDumb değişmemeli.

## Olumsuz sonuçlar da raporlanır.

---
# Ek: sonradan yapılan değişiklikler ve nedenleri (29 Aralık 2026, 01.35–04.30)

1. **İkinci lig eklendi: hazır model.** Neden: RanDumb makalesinin ham piksel sayılarını tekrar edebildik, yani rakip kodları doğru çalışıyordu. Düşük kalmalarının nedeni, asıl ortamları olan hazır bir ağın üzerinde hiç yarıştırılmamış olmalarıydı. Ağ: ViT-B/16, ImageNet-21K, ilk yayımlanan ağırlıklar (timm sürümü, sha256 e5005f0a…). Ağ donuk, 224×224'e bicubic büyütme, görüntü değerleri [-1, 1].
2. **İkinci ligde veri.** CIFAR-100: 45.000 eğitim, 5.000 doğrulama, 10.000 test. CIFAR-10: süre yetmediği için rastgele 20.000 eğitim görüntüsü (18 bin civarı eğitim, 2 bin civarı doğrulama) ve bütün test. Bozulmuş görüntü testleri yalnız CIFAR-100'de, 2.500 test görüntüsüyle.
3. **İkinci ligde ayarlar.** Büzme: LDA için 1e-4…1, ridge için 1e-6…1e-1. RanDumb çekirdek genişliği 6 değer, FeCAM büzmesi 5 değer, alt uzay boyu 6 değer. Hepsi doğrulamada seçildi. FeCAM'de en iyi değer ızgaranın kenarında (p=10) çıktı.
4. **Yeni tasarım 1, parça takımı.** Bütün kararlar yalnız CIFAR-10 eğitim/doğrulama bölmesinde verildi (sonuc/t3_secim*.log). CIFAR-100'e hiç değiştirilmeden taşındı. Denenip bırakılanlar: karekök, iki ölçek, 5–8 piksellik parça, gürültü eşiği (yerine pay çıkarma), rastgele süzgeç. Test kümesi yalnız son tasarımla açıldı.
5. **Yeni tasarım 2, iç iz takımı.** Katman ve istatistik seçimi CIFAR-100 doğrulamasında yapıldı (sonuc/secim_iz*.json). İlk hali LDA kararıyla testte ölçüldü (son doğruluk %88,0). Sonra doğrulamada ridge kararının daha iyi olduğu görüldü ve buna geçildi (%89,4). Yani test kümesi bu tasarım için iki kez açıldı. Seçim doğrulama sonucuna göre yapıldı.
6. **Ağlar küçültüldü.** İşlemci yetmediği için uzmanlar ve kontrolcüler tek gizli katmanlı küçük ağlar. CNN denenmedi.
7. **Yarım kalanlar.** Birinci ligde FeCAM ve alt uzay CIFAR'da yalnız temiz testte ölçüldü (`dig_buyuk.py`), bozulmuş testlerde koşturulmadı. Permuted MNIST sonuçları sonradan eklendi (madde 13).
8. **Önceden yazılan tahminlerin sonucu.** Permuted MNIST'te avantaj kaybolur: doğru. Karıştırılınca bizimki düşer: doğru (37,4'ten 30,3'e). Araçlar rastgele dönüşümü az farkla geçebilir: doğru (yaklaşık 5 puan). Gürültü çöküşünü tahmin etmemiştik. Aynı nedenle yeni parça takımı da Permuted MNIST'te geriledi: %97,4, diğerleri %100'e yakın.
9. **Kıyas çizgisi güçlendirildi.** Bütün veriyi saklayan öğrenen kontrolcü ilk koşuda az eğitilmişti ve bizden düşük kalmıştı. Hakkını vermek için girdi, etiket türü doğrulamada seçilerek 12 dönem yeniden eğitildi (`kiyas.py`). Sunumdaki sayı bu güçlü sürümdür.
10. **İkinci ligde gürültü temizleme.** Birinci ligdeki gürültü ölçer buraya da kondu: ölçülen düzey 0,04'ü aşarsa görüntü iki adımlı DCT eşiklemesiyle temizlenip ağa verilir. 13 temizleme seçeneği yalnız doğrulamadan 600 görüntüyle karşılaştırıldı (`temizle.py sec`), testte bir kez ölçüldü. Aynı temizleme bütün rakiplere de verildi. Temiz test kümesinde 10.000 görüntüden 44'ü yanlışlıkla temizlendi, son doğruluk değişmedi (%89,42 ve %89,45).
11. **İkinci hazır ağ.** ResNet-50 (ImageNet-1K, timm a1 ağırlıkları), CIFAR-100, 30.000 eğitim görüntüsü (27.037 eğitim, 2.963 doğrulama), bütün test. Bloklar çok farklı ölçekte olduğu için her özellik ilk görevin görüntülerindeki yayılımına bölündü (`rn_lig.py`).
12. **Denendi, sunuma alınmadı.** Parça takımında da görüntüyü önce temizlemek doğrulamada gürültü sonucunu 61,6'dan 65,8'e çıkardı (küçük boy, CIFAR-10). Büyük boyda koşturulmadı.
13. **Rakiplerin kenarda kalan ayarları genişletildi** (`ek_rakip.py`, 05.30–05.40). FeCAM büzmesi ve alt uzay boyu bazı yerlerde ızgaranın kenarında seçilmişti. 1. ligde CIFAR-10'da seçimler değişmedi (p=3, boy 256). CIFAR-100'de doğrulama FeCAM için p=30'u, alt uzay için 512'yi seçti: testte FeCAM %30,7, alt uzay %20,3. Sunumda ilk koşudaki, rakip için daha iyi olan sayılar duruyor (%31,4 ve %20,7). 2. ligde CIFAR-100 seçimi değişmedi (p=10). CIFAR-10'da doğrulama p=3.000'i seçti, yani FeCAM orada NCM'ye dönüşüyor (görev seçimi %96,3). Permuted MNIST'te ikisi de görevi %100 buldu, FeCAM son doğrulukta birinci oldu: %95,9.
14. **Şans denetimi.** Parça takımının süzgeçleri üç kez baştan üretildi (`t3_lig.py K=178 seed=2` ve `seed=3`). 3.204 özellikte görev seçimi CIFAR-10'da %75,3, %76,0, %75,9, CIFAR-100'de %49,2, %49,1, %49,5.
15. **Süre ölçüldü** (`sure.py`, 2 işlemci çekirdeği, 1.000 görüntü, 7 ölçümün ortancası, kendi kodlarımız). Görüntü başına karar: RanDumb 0,17 ms, RanPAC 0,32 ms, altı araç 0,20 ms, parça takımı 360 özellikle 0,10 ms, 3.204 özellikle 0,98 ms, 12.564 özellikle 4,0 ms. Hazır ağ tek başına 36 ms, iç iz buna ölçülebilir bir ek süre getirmiyor.
16. **Eksik iki koşu tamamlandı.** RanPAC CIFAR-10 büyük boy üçüncü tohum: %54,1. Karıştırma testi CIFAR-10'da da yapıldı: altı araç %63,0'dan %56,4'e indi, RanDumb %58,0.
17. **Rakiplerin karar adımı yazarların kendi koduyla da çalıştırıldı** (`yazar_randumb.py`, `yazar_kod.py`, 05.50–06.06). GitHub depolarındaki işlevler değiştirilmeden, herkese verdiğimiz aynı girdiyle koşturuldu. Sürümler: RanDumb 14a51ee, FeCAM e33f39d, RanPAC cf4b301, LayUP 7e8e152.
    - 2. lig, CIFAR-100, son doğruluk ve görev seçimi (parantezde bizim kod): LayUP 87,4 ve 88,2 (87,3 ve 88,2), RanPAC 85,5 ve 86,5 (86,0 ve 87,0), FeCAM 84,0 ve 85,2 (83,5 ve 84,8), RanDumb 82,5 ve 83,8 (84,4 ve 85,5). RanDumb'ın kodu bellek yüzünden 5.000 özellikle koştu, bizimki 10.000.
    - Ham görüntü, 5.000 özellik, RanDumb: CIFAR-10 49,3 ve 54,9 (50,4 ve 56,2), CIFAR-100 24,7 ve 31,8 (24,0 ve 31,0). Yazarların kodu 50.000, bizimki 45.000 eğitim görüntüsü gördü.
    - 2. lig grafiğinde her rakip için iki sürümden yüksek olan kullanıldı.
    - Sağlama: LayUP'ın kodu hiç değişmeden girdisi bizim iç iz olunca 89,4 ve 90,0. Bu, ayar seçmek için kullanılmadı.
    - Kodda dokunulan yerler: OAS'ta kullanılmayan ters matris hesabı kapatıldı, FeCAM'de aynı matrisin tersi bir kez hesaplandı, LayUP'ta kayıt (wandb) satırı çıkarıldı. RanPAC ve LayUP'ta ilk dokuz görevin toplamı doğrudan alındı, son görev yazar koduyla işlendi (son ağırlık aynıdır).
