# V1.13 · Enerji bilgisini silmek yeterli mi?

21 Aralık 2026 · 14.29 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_13.py) · [Özet](ozet.csv) · [Farklar](farklar.csv) · [Cihaz](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_13.csv) · [Aktarım](aktarim.csv)

**Saat koşusunda V1.12 de P7'siz V1.13 de 376 örneğin 250'sini doğru odaya gönderdi.** Eski P7'yi kaldırmak V1.5'e göre 43 ek doğru getirdi. Yeni P7'yi eklemek dokuz hatayı düzeltti, dokuz doğruyu bozdu. Ek katkı ölçütü karşılanmadı.

## Ölçüm öncesi plan

[V1.12](../v1.12/) saatte V1.5'i 11,63 puan geçerken telefonda 4,31 puan geriledi. Bir tokadın yankısında V1.5 güçlü enerjinin hangi yükseklikte olduğunu, V1.12 ise satırlar arasında ne kadar eşitsiz dağıldığını ölçüyordu. Saatte yanıltıcı konum bilgisini kaldırmak tek başına yeterli olabilir.

Dört bölgedeki P7'yi çıkardık. Basınç ve yayılım dahil diğer 24 tepki V1.5 ve V1.12'dekiyle aynı kaldı. Altı oda açıkken ana koşu grubunda doğru WISDM seçimini askıdan önce ölçtük. Yeni P7'yi yararlı saymak için V1.12'nin V1.13'ü saat ortalamasında ve en az dört tohumda geçmesini şart koştuk.

## Gözlenen sonuçlar

Yüzdeler beş tohumun eşit ağırlıklı ortalaması, **telefon / saat** sırasıyla. İlk sütun WISDM koşusu, diğerleri altı oda. Kabul sütunu askıya alınmayanların doğruluğu. Ölçülen görev kaynağını bulma başarısıdır.

| Yöntem | WISDM | Genel doğruluk | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| V1.5 | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| V1.6 | 39,26 / 70,86 | 61,75 / 66,68 | 61,52 / 66,26 | 9,77 / 9,77 | 63,61 / 69,13 |
| V1.7 | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |
| V1.11 | 29,26 / 68,78 | 59,51 / 65,73 | 58,45 / 64,87 | 9,05 / 9,58 | 60,70 / 67,17 |
| V1.12 | 26,23 / 66,66 | 59,38 / 65,77 | 58,43 / 64,99 | 10,15 / 10,64 | 61,23 / 68,35 |
| **V1.13** | **26,44 / 66,73** | **59,81 / 66,16** | **58,96 / 65,46** | **10,44 / 10,68** | **61,99 / 68,94** |

| Saatte fark (puan) | 101 | 102 | 103 | 104 | 105 | Ortalama ± örnek ss |
|---|---:|---:|---:|---:|---:|---:|
| Eski P7'yi çıkar, V1.13 − V1.5 | +3,75 | +9,52 | +12,50 | +31,51 | +1,25 | +11,71 ± 11,94 |
| Yeni P7'yi ekle, V1.12 − V1.13 | +2,50 | 0 | +2,50 | −4,11 | −1,25 | −0,07 ± 2,78 |

- **Saat.** V1.12'nin V1.5'e göre düzelttiği 60 hatanın 51'i yalnız silmeyle düzeldi. Tohumların örnek sayıları farklı olduğu için eşit toplam doğru, eşit ortalama vermiyor. Kişiler eşit ağırlıkta V1.12 − V1.13 farkı −0,47 puan. 34 kişiden 6'sı kazandı, 7'si kaybetti, 21'i eşit kaldı.
- **Telefon.** Silme −4,10 ± 5,33, ekleme −0,21 ± 1,49 puan. V1.5'in P7'si kareli HAR uzaklığından kareli WISDM uzaklığını çıkarınca saatte −0,406, telefonda +0,160 katkı veriyor. Bu, aynı ölçümün saatte HAR'ı, telefonda WISDM'i kayırmasıyla uyumlu.
- **Karşılık gelen kayıp.** V1.5 → V1.13 geçişinde saatten HAR'a hata 155 → 112, telefondan HAR'a 251 → 267. HAR'dan WISDM'e 116 → 137, Fashion'dan Kuzushiji'ye 39 → 42, ESC-10'dan konuşmaya 140 → 143, konuşmadan ESC-10'a 90 → 87. İlk beş odada net 29 doğru kayboldu. Genel fark saatte +0,58 ± 1,67, telefonda −1,90 ± 1,81 puan. İlk üç odanın V1.13 doğruluğu üçten altı adaya geçince %91,42 → %69,50.
- **Ek sınama.** Önceki beş çekilişte yer almayan cihaz başına 264 koşu penceresinde V1.12 − V1.13 saatte +0,88 ± 1,65 (3/5), telefonda +0,43 ± 0,95 puan. V1.6'nın tekrar kullanılan 300 ek örneğinde V1.5 %64, V1.12 %61, V1.13 %63. Üç yöntem de ESC-10 dışındaki 50 sesin 13'ünü çevre odasına gönderdi.

## Karar ve V1.14

V1.12'nin yeni ölçümüne gerek kalmadan saat kazancı tekrarlanıyor. Bu, iki profilin eşdeğer olduğunu kanıtlamıyor. Telefon ve eski odalar zarar gördüğü için V1.5'i karşılaştırma temeli olarak koruyoruz.

**V1.14'te** 43 azalan WISDM → HAR hatasına karşılık 21 artan ters hatayı incele. V1.5 merkezleri sabitken yalnız sorgunun dört P7 değerini tüm referansların ortak P7 ortalamasıyla değiştir. Aynı kuralı kalibrasyonda da kullan. Böylece P7'nin her odaya sabit uzaklık katkısı kalır, girdiye göre değişen etkisi kalkar. Saatte V1.5'e göre WISDM kazanımı ve V1.13'e göre HAR → WISDM hata azalması hem ortalamada hem en az dört tohumda birlikte görülürse bu ayrım yararlı. Telefonda ve genel doğrulukta bedelini de ölç.

## Tekrar ve sınırlar

[V1.3](../v1.3/veri.py) sırası Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10, WISDM. Biçim ön işlemede biliniyor. Görüntüde alan ortalaması, seste 8 kHz ve [V1.5'in 128 ms kesiti](../v1.5/), ivmede 20 Hz ve iki saniye. Dolgu yok. 8×8 harita kendi tepesine bölünüyor. Kişi, konuşmacı, kayıt grubu veya resmî görüntü bölmesi her tohumda ayrıldı. Cihazlar aynı kişi ve sayıda, aynı anda olmayabilir. Koşu ve saat yalnız sınamada. Ana test tekrar kullanıldı. Ek pencereler aynı koleksiyondan ve kişiler örtüşüyor. Bağımsız cihaz veya kişi genellemesi belirsiz.

Model eğitimi yok. V1.13 her odada 240 referanstan merkez ve ortak eksen ölçeği alıyor. Ayrı 80 kalibrasyon girdisiyle göreli marjın 10. yüzdeliğini hesaplıyor. Karar görev etiketsiz. Altı adet 24 boyutlu uzaklık, oda başına 192 bayt. İki ortak diziyle 1.536 bayt (V1.12'de 1.792). Sayaç ve geçici diziler hariç. Kod ortak V1.5 hesabından dört değeri atıyor, hızlanma iddiası yok.

İki CPU koşusunda (128 ve 101 saniye) beş CSV birebir eşleşti. V1.12'nin 1.250 ortak satırı doğrulandı ve altı test geçti. Depo kökünde [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Önbellek hazırsa ilk komuta `--offline` ekleyin.

```bash
d=experiments/fpr/v1.13
python -B "$d/FPR_deney_v1_13.py" --data data_fpr --out tekrar_v1_13
for f in "$d"/*.csv; do cmp "$f" "tekrar_v1_13/$(basename "$f")"; done
python -B "$d/test_v1_13.py" -v
```

`kosu` ana grup, `v13_kosu` ek tekrar, `yalniz_p7` V1.12, `p7_yok` V1.13. `k_i_j` gerçek i için seçilen j, `gecis_i_j` V1.13'ten V1.12'ye karar geçişi. [Farklarda](farklar.csv) silme V1.13 − V1.5, ekleme ve genel ölçütler V1.12 − V1.13.
