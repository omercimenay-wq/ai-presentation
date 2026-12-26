# V1.14 · Yankının yüksekliğini sabitlersek iki sensör daha az karışır mı?

21 Aralık 2026 · 17.25 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_14.py) · [Özet](ozet.csv) · [Farklar](farklar.csv) · [Cihaz](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_14.csv) · [Sabitler](sabit.csv) · [Aktarım](aktarim.csv)

**İki hedef yalnız 104 numaralı tohumda birlikte tuttu.** Saatte V1.5'e göre 49 ek doğru elde ettik, ilk beş odada 61 doğru kaybettik. V1.14'ü benimsemiyoruz. Burada ölçülen, girdinin kaynağını seçme başarısı. Koşuyu ya da başka bir etkinliği sınıflandırmıyoruz.

## Ölçüm öncesi plan

[V1.13](../v1.13/) her bölgedeki düşey enerji merkezini (P7) çıkarınca saat koşusunda WISDM → HAR hatası 155'ten 112'ye düştü. Ters hata 116'dan 137'ye çıktı. Girdiye göre değişen konum saatte yanıltıcı olabilir. Odaların kendilerine özgü ortalama konumlarını korumak ters hatayı azaltabilir mi?

Bir tokadın yankısını dört bölgede dinlediğimizi düşün. V1.14'te yalnızca yankının yüksekliğini gösteren dört ibreyi o ana kadar görülen referansların ortak ortalamasında tutuyoruz. V1.5'in oda merkezleri, ölçekleri, basınç ve yayılım dahil diğer 24 tepkisi aynı. Kural kalibrasyonda da geçerli.

Altı oda açıkken askı öncesinde **saatte doğru WISDM seçimi V1.5'i geçmeli ve HAR → WISDM hatası V1.13'ün altına inmeli**. İkisi hem ortalamada hem aynı en az dört tohumda gerçekleşmeli. [Ölçümden önce yazılan ayrıntılar](plan.md).

## Gözlenen sonuçlar

Ana koşu grubunda yüzdeler **telefon / saat** sırasıyla, beş tohum eşit ağırlıklı. İlk sütun WISDM, diğerleri altı odanın tümü. Son sütun askıya alınmayanlarda doğruluk.

| Yöntem | WISDM | Genel doğruluk | Makro F1 | Askı | Kabulde doğruluk |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| V1.5 | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| V1.6 | 39,26 / 70,86 | 61,75 / 66,68 | 61,52 / 66,26 | 10,28 / 9,77 | 63,61 / 69,13 |
| V1.7 | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |
| V1.13 | 26,44 / 66,73 | 59,81 / 66,16 | 58,96 / 65,46 | 10,44 / 10,68 | 61,99 / 68,94 |
| **V1.14** | **27,28 / 68,32** | **58,58 / 65,06** | **58,30 / 64,75** | **9,80 / 10,00** | **60,70 / 67,93** |

| İyileşme (yüzde puan) | 101 | 102 | 103 | 104 | 105 | Ortalama ± örnek ss |
|---|---:|---:|---:|---:|---:|---:|
| Saatte V1.14 − V1.5 | +5,00 | +12,70 | +17,50 | +28,77 | +2,50 | +13,29 ± 10,52 |
| HAR → WISDM hatasında V1.13 − V1.14 | 0 | −3,75 | −1,25 | +2,50 | −1,25 | −0,75 ± 2,27 |

- **Saat ve telefon.** Saatte 376 pencerede V1.5, V1.13 ve V1.14 sırasıyla 207, 250 ve 256 doğru verdi. V1.13'e göre yalnız +1,59 ± 2,88 puan. Kişiler eşit ağırlıkta V1.14 − V1.5 farkı +9,17 puan (15 kişide artış, 17 eşit, 2 düşüş). Telefonda 115 → 102 doğru, −3,26 ± 5,61 puan. Tohumların pencere sayıları farklı.
- **Ters hata.** Aynı 400 HAR sınamasını cihazlar ve tekrarlar için bir kez saydık. V1.13'ün 137 yanlış WISDM seçiminin 135'i kaldı. İkisi düzeldi, üç doğru ve iki ESC-10 seçimi WISDM'e kaydı. Sonuç 140 yanlış WISDM seçimi. HAR'daki toplam doğru 256 → 257.
- **Neden?** V1.14'ün kareli uzaklığı V1.13'ünkine oda başına bir sabit ekliyor. Bunu sayısal olarak doğruladık. Ortalama ek HAR'da 0,0237, WISDM'de 0,0183. Aradaki +0,0054 ± 0,0269 fark iki odayı pek ayırmıyor. Konuşmada ek 2,613, çevre sesinde 0,863. Bu fark konuşmayı daha uzağa itiyor. V1.13 → V1.14 geçişinde konuşmadan çevreye hata 87 → 121, ters yönde 143 → 119. İki görüntü arasındaki toplam hata 68 → 67.
- **Eski odalar.** Aday sayısı üçten altıya çıkınca ilk üç odada V1.14 %89,67 → %65,42, V1.13 %91,42 → %69,50. Altı oda genelinde V1.14 − V1.5 saatte −0,52 ± 2,00, telefonda −3,13 ± 1,73 puan.
- **Ek sınama.** Önceki altı çekilişte kullanılmayan 193'er koşu penceresinde V1.14 − V1.5 saatte +10,25 ± 5,58, telefonda −0,19 ± 6,71 puan. Saatte V1.13'e fark yalnız +0,36 ± 2,49 puan. V1.6'nın yeniden kullanılan 300 ek örneğinde V1.5 %64, V1.13 %63, V1.14 %62. ESC-10 dışı 50 sesten sırasıyla 13, 13 ve 15'i çevre odasına gitti.

## Karar ve V1.15

Saat kazancının çoğu P7'yi tamamen çıkarınca da görülüyor. **V1.5 karşılaştırma temeli olarak kalsın.** V1.14'te iki ses arasındaki toplam hata 230'dan 240'a çıktı. V1.15'te tek değişiklikle P7'nin girdiye göre değişen kısmını ayıralım. V1.5 kareli uzaklıklarından her odanın V1.14 sabitini çıkaralım. Karekök öncesinde hepsine o aşamadaki en büyük sabiti eklemek sıralamayı korur, askı marjını etkileyebilir. Kalibrasyona da aynısını uygulayalım. Askıdan önce iki ses arasındaki toplam hata V1.13'ten, konuşma → çevre hatası V1.14'ten düşükse ve ikisi ortalamada ve aynı en az dört tohumda tutarsa destek var. İki cihazı ve genel doğruluğu ayrıca izleyelim.

## Tekrar ve sınırlar

[V1.3 verileri](../v1.3/veri.py) sırasıyla Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM. Biçim ön işlemede biliniyor. Görüntüde alan ortalaması, seste 8 kHz ve [V1.5'in 128 ms kesiti](../v1.5/), ivmede 20 Hz ve iki saniye. Dolgusuz 8×8 harita kendi tepesine bölünüyor. Her tohumda resmî görüntü bölmesi, konuşmacı, kayıt grubu veya kişi ayrımı korundu. Koşu ve saat yalnız testte. Cihazlarda kişi ve sayılar eş, zamanlar eşleşmeyebilir. Ana test tekrar kullanıldı. Ek 26 kişinin önceki gruplarla örtüşmesi ve aynı arşiv, bağımsız genelleme yorumunu sınırlar. Beş tohumun saçılımı güven aralığı değildir.

Model eğitimi yok. Her odadan 240 referansla merkez ve ortak eksen ölçeği hesaplanıyor. En yakın merkez görev etiketsiz seçiliyor. Ayrı 80'er girdide en yakın iki uzaklığın göreli farkının 10. yüzdeliği askı eşiğini veriyor. Test ayar seçimine girmiyor. Altı adet 28 boyutlu uzaklık, oda başına 224 bayt ve iki ortak diziyle toplam 1.792 bayt (V1.13'te 1.536). Sayaç ve geçici diziler hariç.

CPU'da tüm deney yaklaşık 190 saniye sürdü. 11 kontrolde V1.13 ile ortak 1.595 satır doğrulandı. Altı test geçti. Depo kökünde [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. Önbellek hazırsa ilk Python komutuna `--offline` ekleyin.

```bash
set -e
d=experiments/fpr/v1.14
python -B "$d/FPR_deney_v1_14.py" --data data_fpr --out tekrar_v1_14
for f in "$d"/*.csv; do cmp "$f" "tekrar_v1_14/$(basename "$f")"; done
python -B "$d/test_v1_14.py" -v
```

`kosu` ana grup, `v14_kosu` ek çekiliş. `p7_yok` V1.13, `sabit_p7` V1.14. `k_i_j` gerçek i için seçilen j. [Farklarda](farklar.csv) geçişler V1.5'ten V1.14'e, `v13_` önekiyle V1.13'ten V1.14'e. [Sabitlerde](sabit.csv) HAR geçişleri V1.13'ten V1.14'e.
