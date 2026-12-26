# V1.12 · Sadece yankının enerji merkezini değiştirsek ne olur?

21 Aralık 2026 · 11.38 İstanbul · [Plan](plan.md) · [Kod](FPR_deney_v1_12.py) · [Özet](ozet.csv) · [Cihaz](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_12.csv) · [Geçiş](farklar.csv) · [Katkı](katki.csv) · [Aktarım](aktarim.csv)

**Yalnız P7'yi değiştirmek saatteki artışın yönünü tekrarladı.** Koşu kaynağını bulma başarısı V1.5'e göre saatte 11,63 puan arttı, telefonda 4,31 puan düştü. Saatli sınamada diğer beş odanın kaybı, 43 ek doğrunun 38'ini götürdü. Genel kullanım için V1.5'i koruyoruz.

## Ölçüm öncesi plan

[V1.11'de](../v1.11/) tüm yoklamalardan önce sıralama, saatten gelen WISDM koşularında doğruluğu %55,02'den %68,78'e çıkardı. En çok değişen tepki P7'ydi. [Ölçekler sabitken](../v1.11/yan-deneyler/sabit-olcek/) artış sürdü. Güçlü yankının hangi frekansta toplandığı cihaza duyarlı olabilir.

V1.5'in 28 tepkisinden yalnız dört bölgenin P7'sini değiştirdik. Bir tokadın yankısını gösteren haritada her 4×4 bölgenin sütunlarını ayrı ayrı sıralayıp düşey enerji merkezini ölçtük. Örneğin (0,1,0,0) ve (0,0,1,0) artık aynı (0,0,0,1) dizisini verir. P7 böylece enerjinin satırlar arasında ne kadar eşitsiz dağıldığını ölçer. Basınç ve yayılım dahil diğer 24 değer özgün haritadan gelir.

Ana ölçüt, altı oda açıkken askı öncesi WISDM seçimiydi. V1.12'nin ana saat grubunda V1.5'i ortalamada ve en az dört tohumda geçmesini şart koştuk.

## Gözlenen sonuçlar

Beş tohumun eşit ağırlıklı yüzdeleri, **telefon / saat**. İlk sütun yalnız WISDM koşusunu, diğerleri altı odayı kapsar. Kabul, askıya alınmayanlardaki doğruluktur.

| Yöntem | WISDM | Genel doğruluk | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| V1.7 | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |
| V1.5 | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| V1.11 | 29,26 / 68,78 | 59,51 / 65,73 | 58,45 / 64,87 | 9,05 / 9,58 | 60,70 / 67,17 |
| **V1.12** | **26,23 / 66,66** | 59,38 / 65,77 | 58,43 / 64,99 | 10,15 / 10,64 | 61,23 / 68,35 |

- **Saat.** V1.12 eksi V1.5 farkları 101–105 sırasıyla +6,25, +9,52, +15,00, +27,40 ve 0 puan. Ortalama ± örnek standart sapması +11,63 ± 10,35. Kişileri eşit ağırlıklandırınca +6,90 puan. 34 kişinin 16'sı kazandı, 9'u kaybetti, 9'u eşit kaldı. V1.12, V1.11'in düzelttiği 74 hatanın 56'sını düzeltti ama V1.11'in 2,12 puan gerisinde kaldı.
- **Telefon ve tekrar.** Telefonda fark −4,31 ± 6,52 puan. Önceki dört çekilişte kullanılmayan 303'er pencerede telefon −9,87 ± 9,11, saat +11,71 ± 11,33 puan. Eski etkinliklerde saat farkı sıfırdı.
- **Karışmalar.** Saatte 376 örneğin HAR'a giden sayısı 155 → 111, telefonda 251 → 266. Ters yönde HAR'dan WISDM'e hata 116 → 140. Fashion-MNIST'ten Kuzushiji'ye 39 → 57, ESC-10'dan konuşmaya 140 → 148, konuşmadan ESC-10'a 90 → 88 (her kaynakta 400 karar).
- **Eski odalar.** İlk üç oda üçten altı adaya geçince V1.12'de %92,08 → %68,58, V1.5'te %92,33 → %71,67. Saatli genel doğruluk farkı +0,19 ± 2,32 puan. V1.6'nın 300 ek örneğinde V1.5 %64, V1.11 %60,33, V1.12 %61. ESC-10 dışı 50 sesin üç yöntemde de 13'ü çevre odasına gitti.

## Yorum ve V1.13

P7'nin iki hareket odası arasındaki uzaklık farkına katkısı saatte WISDM yönüne, telefonda HAR yönüne kaydı. Eski konum bilgisi saatte yanıltıcı olabilir. Yeni ölçümün ayrıca işe yarayıp yaramadığı açık.

**V1.13'te** yalnız dört P7'yi kaldırıp kalan 24 tepkiyle aynı kararı ver. V1.12, P7'siz kontrolü ana saat grubunda ortalamada ve en az dört tohumda geçerse enerji eşitsizliğinin ek katkısı desteklenecek. Telefon ve ters yöndeki HAR hatalarını da izle.

## Tekrar ve sınırlar

[V1.3](../v1.3/veri.py) sırası Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10, WISDM. Biçim ön işlemede biliniyor. Görüntülerde alan ortalaması, seslerde 8 kHz'de [V1.5 kesiti](../v1.5/) (128 ms), ivmede 20 Hz'de iki saniye kullanıldı. Girdi dolgusu yok. Her harita kendi tepesine bölündü. Görüntü bölmeleri, konuşmacılar, ses kayıt grupları ve hareket kişileri her tohumda ayrıldı. Saat ve koşu yalnız testte. Cihazlar kişi ve adet bakımından eşleştirildi, zamanları farklı olabilir. Eski testler tekrar kullanıldı. Ek pencerelerde de kişiler ve koleksiyon örtüşüyor. Yeni bir veri tabanına genelleme gösterilmedi.

Model eğitimi ve kararda görev etiketi yok. Ölçülen kaynak seçimi. Oda başına 240 referanstan merkez ve ortak eksen ölçeği, 80 ayrı kalibrasyon girdisinden göreli marjın 10. yüzdeliği hesaplandı. V1.12'de 16 dörtlü sıralama, altı 28 boyutlu uzaklık ve oda başına 224 bayt var. İki ortak diziyle altı odada 1.792 bayt, sayaç ve geçici diziler hariç.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıklarıyla](../v1.3/) çalıştırın. İki CPU koşusunda (119 ve 109 saniye) altı CSV aynı çıktı. Yedi test geçti ve V1.11'deki 945 ortak satır doğrulandı. Önbellek hazırsa ilk komuta `--offline` ekleyin.

```bash
d=experiments/fpr/v1.12
python -B "$d/FPR_deney_v1_12.py" --data data_fpr --out tekrar_v1_12
for f in "$d"/*.csv; do cmp "$f" "tekrar_v1_12/$(basename "$f")"; done
python -B "$d/test_v1_12.py" -v
```

`kosu` ana grup, `v12_kosu` yeni pencereler, `yalniz_p7` V1.12. `k_i_j` gerçek i için seçilen j, `gecis_i_j` V1.5'ten V1.12'ye WISDM karar geçişidir.
