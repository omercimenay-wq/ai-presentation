# V1.11 · Sıralama, yedi yoklamanın okuduğu yankıyı nasıl değiştiriyor?

21 Aralık 2026 · 08.29 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_11.py) · [Özet](ozet.csv) · [Cihaz](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_11.csv) · [Geçişler](farklar.csv) · [Yoklamalar](yoklamalar.csv) · [Aktarım](aktarim.csv)

**Özgün sıranın iki cihazda da avantaj sağlayacağı öngörüsü tutmadı.** Sıralama, koşuda doğru kaynağı bulma oranını saatte 13,75 puan artırdı. Telefonun sonucu tohuma göre değişti. Saatteki kazanım altı odanın toplamında 0,15 puana indi.

## Ölçüm öncesi plan

[V1.10'da](../v1.10/) haritanın frekans satırlarını bölge içinde sıralamak, WISDM doğruluğunu telefonda 51,46 ve saatte 44,73 puan düşürdü. Bir tokadın yankısı aynı şiddette kalırken hangi frekansta yükseldiğini kaybedebiliriz. V1.5'in de bu bilgiyi kullandığını düşündük.

Tek değişiklik, V1.5'in yedi yoklamasından önce her 4×4 bölgedeki her sütunu küçükten büyüğe sıralamak. Örneğin (0,1,0,0) ve (0,0,1,0) aynı (0,0,0,1) oluyor. Tüm odalarda ve bölümlerde işlem aynı. Özgün V1.5, ana koşu grubunda altı oda açıkken askı öncesi WISDM seçiminde iki cihazda da ortalamada ve en az dörder tohumda öne geçmeliydi.

## Gözlenen sonuçlar

Yüzdeler 101–105 tohumlarının eşit ağırlıklı ortalaması, **telefon / saat** sırasıyla. İlk sütun WISDM koşusunu, diğerleri altı odayı kapsıyor. Kabul sütunu askıya alınmayanların doğruluğu.

| Yöntem | WISDM | Doğruluk | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| V1.10 sıralı harita | 16,22 / 23,02 | 56,72 / 57,81 | 54,56 / 56,18 | 9,45 / 9,21 | 58,03 / 59,17 |
| V1.7 | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |
| V1.5 | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| **V1.11 sıralı V1.5** | **29,26 / 68,78** | 59,51 / 65,73 | 58,45 / 64,87 | 9,05 / 9,58 | 60,70 / 67,17 |

- **Özgün eksi sıralı** fark telefonda +1,28 ± 4,92 puan (2/5 pozitif), saatte −13,75 ± 12,46 (0/5). ± tohumlar arası örnek standart sapması. 34 kişiye eşit ağırlık verince −0,09 / −9,88. Saatte 21 kişi kazandı, 7 kişi kaybetti, 6 kişi eşit kaldı.
- **Karışma.** 376 saat penceresinde 70 karar HAR'dan WISDM'e, 19'u tersine döndü. İki hareket odasından birini bulma oranı %96,43 → %96,37. WISDM eklenmeden önce aynı örneklerin %94,21 / %94,23'ü HAR'a gidiyordu (özgün / sıralı).
- **Bedeli.** İlk üç odanın doğruluğu üçten altı odaya geçince V1.5'te %92,33 → %71,67, sıralıda %91,92 → %68,58. İlk beş odada toplam 47 doğru seçim kaybedildi. Fashion-MNIST'ten Kuzushiji'ye hata 39 → 73, ESC-10'dan konuşmaya 140 → 151 (her biri 400 sınama). Saatte kazanılan net 51 karar böylece toplamda 4'e indi.
- **Tekrar.** Eski üç koşu çekilişinin tüm pencerelerini dışladık. Kalan 353'er pencerede fark +2,38 / −13,29 puan. Eski etkinliklerde +3,25 / −1,50. [V1.6](../v1.6/) aktarımındaki 300 örnekte doğruluk %64,00 → %60,33. ESC-10 dışından 50 sesin her iki yöntemde de 13'ü çevre odasına gitti.

## Yorum ve V1.12 kararı

Basınç, tepe bastırma ve medyan sapması değişmedi. Komşuluk, yayılım ve bağlantı değişti. En büyük ortalama mutlak değişim, enerjinin hangi satırda toplandığını ölçen P7'deydi. Saatte P7'nin HAR ve WISDM kareli uzaklık farkına katkısı −0,406'dan +0,072'ye çıktı. Pozitif yön WISDM'i destekliyor. Telefonda +0,160'tan −0,072'ye indi. Bu iki oda arasındaki hesap, tek başına neden göstermiyor.

**Sıralamayı varsayılan yapmıyoruz.** V1.12'de özgün V1.5'in yalnız dört P7 değerini sıralı haritadan hesapla. Diğer 24 tepki ve kurallar aynı kalsın. Saatte WISDM doğruluğu özgün V1.5'e göre ortalamada ve en az dört tohumda artarsa P7'nin tek başına yönü üretebildiği desteklenir. Telefon ve ilk üç odanın kaybını ayrıca bildir.

## Düzen ve tekrar

[V1.3](../v1.3/veri.py) sırası Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10, WISDM. Ön işleme biçimi biliyor. Görüntüde alan ortalaması, seste 8 kHz'de [V1.5](../v1.5/) kesiti (128 ms), ivmede 20 Hz'de iki saniye. Girdi dolgusu yok. Her 8×8 harita kendi tepesine bölündü. Resmî görüntü bölmeleri, konuşmacılar, kayıt grupları ve hareket kişileri her bölmede ayrıldı. Koşu ve saat sadece testte. Cihazlar kişi ve sayı bakımından eşleşti, kayıt anı farklı olabilir. Eski testler tekrar kullanıldı. Yeni pencereler aynı koleksiyon ve kişilerden. Tohumlar bağımsız örneklemler sayılmaz.

Model eğitilmedi. Etiketsiz girdinin kaynağı seçildi. Görev içi sınıflandırma ölçülmedi. Oda başına 240 referanstan merkez, V1.5 için ortak eksen ölçekleri, 80 ayrı kalibrasyon örneğinden ilk iki uzaklığın göreli farkının 10. yüzdeliği hesaplandı. Testten ayar seçilmedi. V1.11 ek olarak 16 dörtlü sıralıyor. Altı adet 28 boyutlu uzaklık, oda başına 224 bayt ve iki ortak diziyle toplam 1.792 bayt (sayaç ve geçici diziler hariç).

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarını](../v1.3/) kullanın. Arşivler hazırsa ilk komuta `--offline` ekleyin. İki CPU koşusu 77 ve 95 saniye sürdü. Altı CSV birebir eşleşti. V1.10'un 680 ortak satırı doğrulandı.

```bash
d=experiments/fpr/v1.11
python -B "$d/FPR_deney_v1_11.py" --data data_fpr --out tekrar_v1_11
for f in "$d"/*.csv; do cmp "$f" "tekrar_v1_11/$(basename "$f")"; done
python -B "$d/test_v1_11.py" -v
```

CSV'de `kosu` ana grup, `v11_kosu` ek tekrar, `v5_sirali` yeni yöntem. `k_i_j` gerçek i için seçim j, `gecis_i_j` ise aynı WISDM örneğinde V1.5 seçimi i ve sıralı seçim j.
