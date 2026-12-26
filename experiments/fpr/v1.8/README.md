# V1.8 · Saatteki kayıp koşuda da görülüyor mu?

20 Aralık 2026 · 23.28 İstanbul (UTC+3) · [Ön plan](plan.md) · [Kod](FPR_deney_v1_8.py) · [Cihazlar](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_8.csv) · [Farklar](farklar.csv) · [Özet](ozet.csv)

**Koşuda V1.7'nin cihaz farkı doğrulanmadı.** V1.5 ile telefonun hareket odalarına gitme oranı %97,48, saatin %96,43 oldu. Saat beş bölmenin üçünde geride kaldı. Asıl hata iki hareket kaynağını ayırmakta ortaya çıktı. Telefondaki koşuların %66,94'ü diğer hareket odası HAR'a gitti.

## Ölçüm öncesi

[V1.7'de](../v1.7/) V1.5'in hareket oranı telefonda %92, saatte %78 idi. [Etkinlik ayrımında](../v1.7/yan-deneyler/hareket-turu/) 56 net kaybın 44'ü yürüyüşte oluştu. Bilek salınımının yankıyı ses odalarına yaklaştırabileceğini düşündük. Aynı tokadı, basınç ve yayılım işlemlerini koruduk. Yalnız WISDM cihaz sınamasındaki etkinliği yürüyüş, oturma ve ayakta durma karışımından daha önce kullanılmamış koşuya geçirdik.

V1.7'nin ölçek değişikliği önceki altı oda doğruluğunu 0,98 puan düşürdüğünden ana kural V1.5 olarak kaldı. **Destek için** altı aday açıkken telefon eksi saat hareket oranının hem ortalamada hem en az dört tohumda pozitif olmasını istedik. HAR veya WISDM seçilirse tür doğru, yalnız WISDM seçilirse kaynak doğru sayıldı. Koşu etiketi karara girmedi.

## Ölçüm sonrası

Yüzdeler beş tohumun eşit ağırlıklı ortalaması. Farklar yuvarlamadan önce hesaplandı. ± tohumlar arası örnek standart sapması. Temel ölçüler askıdan önceki tüm kararları kapsıyor.

| V1.5 | Cihaz başına koşu sayısı | Telefon hareket % | Saat hareket % | Fark, puan |
|---|---:|---:|---:|---:|
| 101 | 80 | 98,75 | 91,25 | +7,50 |
| 102 | 63 | 100,00 | 98,41 | +1,59 |
| 103 | 80 | 91,25 | 95,00 | −3,75 |
| 104 | 73 | 98,63 | 100,00 | −1,37 |
| 105 | 80 | 98,75 | 97,50 | +1,25 |
| Ortalama | 75,2 | 97,48 | 96,43 | **+1,04 ± 4,21** |

V1.7'nin 14,00 ± 7,97 puanlık farkını önceki etkinliklerle sınırlıyoruz. Koşuda 34 kişiye eşit ağırlık verince fark +1,79 puan. Sekiz kişide telefon, üçünde saat önde, 23'ünde oranlar eşit. Bu sonuç cihazların eşdeğerliğini kanıtlamıyor.

### Hareketi bulmak doğru kaynağı seçmeye yetti mi?

Her hücrede telefon / saat sırası var. İlk iki sütun yalnız koşu örneklerini gösterir. Son ikisinde aynı beş eski test odasına altıncı oda olarak ilgili cihazın koşu örneklerini ekledik.

| Kural | Hareket % | WISDM % | Altı oda doğruluğu % | Makro F1 % |
|---|---:|---:|---:|---:|
| **V1.5 bölgesel** | **97,48 / 96,43** | **30,54 / 55,02** | **61,71 / 65,58** | **60,79 / 64,79** |
| Doğrudan harita | 98,66 / 96,34 | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 |
| Küresel 7 | 89,47 / 78,04 | 15,44 / 19,31 | 58,01 / 58,64 | 56,01 / 56,79 |
| Ölçeksiz V1.5 | 96,05 / 95,34 | 49,45 / 19,09 | 55,82 / 51,03 | 55,16 / 50,17 |
| V1.6 | 94,36 / 94,23 | 39,26 / 70,86 | 61,75 / 66,68 | 61,52 / 66,26 |
| V1.7 | 96,98 / 93,43 | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 |

V1.5'in 376 telefon kararından 115'i WISDM, 251'i HAR, 10'u çevre sesiydi. Saatte sırasıyla 207, 155 ve 14. WISDM seçiminde saat eksi telefon **+24,49 ± 25,43 puan**. 104'te yön tersine döndü. Telefonda harita kontrolü WISDM'i beş bölmede de V1.5'ten daha iyi seçti (+37,14 ± 18,78 puan). Saatte de beşinde önde (+12,72 ± 8,37). Kontrollerden yeni yöntem seçmedik.

V1.5'te koşu askısı %17,19 / %18,31. Kabul edilen koşularda WISDM doğruluğu %27,71 / %54,23. Askı kaynak karışmasını gidermedi. Altı oda doğruluğu telefonda %61,71 ± 2,61, saatte %65,58 ± 2,42. İlk üç odanın başarısı üçten altı adaya geçince her iki koşulda %92,33'ten %71,67'ye indi. Yalnız son odanın test kayıtlarını değiştirmek diğer beş odanın hiçbir karar sayısını değiştirmedi.

## Sınırlar ve tekrar

[WISDM](https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset) arşivinde B koşudur. V1.7 test kişilerinin pencere sayısını iki cihazda eşleştirdik. 102 ve 104'te yeterli ortak koşu kaydı bulunmadığı için sırasıyla 17 ve 7 pencere eksildi. Bu bölmelerde 8 ve 9 kişi, diğerlerinde 10 kişi var. Dolayısıyla etkinlikler arasında kişi bileşimi tam sabit kalmadı. Eşleşme aynı anı garanti etmiyor. Cihaz, konum ve hareket biçimi ayrılamıyor.

Koşu hiçbir özete veya eşiğe girmedi. Her cihazda koşu pencereleri bir kez kullanıldı. Bölme içinde test kişileri referans ve kalibrasyondan ayrı. Tohumlar arasında kişiler örtüşüyor. Diğer beş kaynağın testleri tekrar kullanıldı. Yeni etkinlik aynı koleksiyondan geldi. Ölçüm görev seçimine ait. Bir etkinlik sınıflandırıcısının başarısı ya da ağırlık unutması ölçülmedi.

[V1.3](../v1.3/) sırasıyla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM (0–5). Ön işleme biçimi biliyor. İvme büyüklüğünden 20 Hz'de iki saniye, seslerden V1.5'in koşullu 128 ms kesiti alındı. Dolgu yok. 8×8 haritalar kendi tepesine bölündü. V1.5 her odada 240 referanstan dört bölgenin yedişer tepkisini ortalar. Ortak standart sapmayla ölçeklenmiş en yakın merkezi seçer. Her odanın ayrı 80 kalibrasyon örneği üzerinden göreli mesafe farkının 10. yüzdeliği askı eşiğidir.

Model eğitilmedi. V1.5 için oda başına 224 bayt, iki ortak diziyle altı odada 1.792 bayt ve karar başına altı adet 28 boyutlu uzaklık gerekir. Sayaç ve geçici diziler hariç. Yeni kalıcı bellek yok. Önbellekli iki CPU çalıştırması 83 ve 90 saniye sürdü. Dört CSV bayt bayt aynı çıktı.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Hazır arşivler için ilk Python komutuna `--offline` eklenebilir.

```bash
d=experiments/fpr/v1.8
python -B "$d/FPR_deney_v1_8.py" --data data_fpr --out tekrar
for f in FPR_sonuclar_v1_8.csv cihaz.csv farklar.csv ozet.csv; do cmp "tekrar/$f" "$d/$f"; done
python -B "$d/test_v1_8.py" -v
```

CSV'de `grup=v7` eski etkinlikleri, `yontem=v7` oda içi ölçeklemeyi gösterir. `k_i_j` gerçek i için seçilen j sayısıdır. `farklar.csv` telefon eksi saattir. Kod eski cihaz ölçümlerini ve özgün telefon grubunu V1.7 tablolarıyla denetler.

## V1.9 için tek kontrol

Telefon koşularında harita %67,68, V1.5 %30,54 kaynak doğruluğu verdi. Bölge içindeki frekans konumu bu farkın bir kısmını açıklayabilir. V1.9'da yalnız harita kontrolünde, her 4×4 bölgenin her sütunundaki dört hücreyi kendi ortalamalarıyla değiştir. Diğer koşullar ve V1.5 sabit kalsın. Bu işlem zaman sırasını ve bölge toplamını korur. Koşuda WISDM doğruluğu her iki cihazda ortalamada ve en az dörder tohumda düşerse satır ayrıntısının haritaya yardım ettiği görüşü desteklenir. Bu, V1.5 kaybının tamamını açıklamayacaktır.
