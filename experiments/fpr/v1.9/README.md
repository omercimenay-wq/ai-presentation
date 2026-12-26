# V1.9 · Frekans satırlarını birleştirince ne kayboluyor?

21 Aralık 2026 · 02.22 İstanbul · [Ön plan](plan.md) · [Kod](FPR_deney_v1_9.py) · [Cihazlar](cihaz.csv) · [Altı oda](FPR_sonuclar_v1_9.csv) · [Farklar](farklar.csv)

**Koşunun WISDM'den geldiğini bulmak için bölge içindeki satır ayrıntısı önemliydi.** Doğrudan haritada satırları ortalayınca kaynak doğruluğu telefonda %67,68'den %20,70'e, saatte %67,75'ten %27,66'ya düştü. V1.5'in yankı profilini değiştirmedik.

## Ölçüm öncesi

[V1.8](../v1.8/) telefon koşularında tam haritayla %67,68, V1.5'le %30,54 doğruluk verdi. Aynı tokadın yankısı farklı frekanslarda güçlü olabilir. Bir bölgedeki toplamı tutup hangi satırın güçlü olduğunu silersek tam haritanın avantajı azalabilir.

Yalnız harita kontrolünde, 8×8 girdinin dört 4×4 bölgesindeki her sütunu ayrı ayrı ortaladık. Örneğin 0, 0, 1, 0 yerine dört kez 0,25 yazdık. Zaman sırası ve bölgesel sütun toplamları korundu. Tüm odaların referans, kalibrasyon ve test haritalarında aynı işlemi yaptık. Yeniden normalizasyon yok.

V1.8'de belirlenen destek ölçütü, altı oda açıkken WISDM doğruluğunun **iki cihazda ayrı ayrı** ortalamada ve en az dört bölmede düşmesiydi. Ana ölçüm askı öncesi V1.8 koşu pencerelerinde yapıldı.

## Gözlenen sonuç

Hücrelerde telefon / saat yüzdeleri var. WISDM sütunu yalnız koşu pencerelerinde doğru kaynağı, diğer sütunlar altı kaynağın tümündeki sonuçları gösterir. Her tohum eşit ağırlıklı. Kabul, askıya alınmayan örneklerdeki doğruluk.

| Kural | WISDM | Altı oda | Makro F1 | Askı | Kabul |
|---|---:|---:|---:|---:|---:|
| Tam harita | 67,68 / 67,75 | 64,15 / 64,16 | 62,35 / 62,40 | 8,74 / 8,15 | 65,91 / 66,25 |
| Satır ortalaması | 20,70 / 27,66 | 55,49 / 56,58 | 53,54 / 55,11 | 9,45 / 10,28 | 57,50 / 58,70 |
| V1.5 bölgesel | 30,54 / 55,02 | 61,71 / 65,58 | 60,79 / 64,79 | 10,13 / 10,26 | 63,98 / 67,97 |
| V1.7 oda içi ölçek | 34,37 / 63,95 | 62,08 / 66,75 | 61,34 / 66,05 | 10,36 / 10,24 | 64,38 / 69,38 |

Her iki cihazda **5/5** düşüş görüldü. Tam harita eksi ortalanmış harita farkları yüzde puan, ± beş tohumun örnek standart sapması.

| Koşu | 101 | 102 | 103 | 104 | 105 | Ortalama ± ss |
|---|---:|---:|---:|---:|---:|---:|
| Telefon | 38,75 | 42,86 | 53,75 | 52,05 | 47,50 | 46,98 ± 6,26 |
| Saat | 40,00 | 36,51 | 42,50 | 45,21 | 36,25 | 40,09 ± 3,86 |

- Telefonda 376 kararın 177'si doğruyken yanlış oldu, hiçbiri düzelmedi. Kaybedilen 177 kararın 137'si HAR'a geçti. Saatte 153 karar kaybedildi, ikisi düzeldi. Saatin çevre sesine yönlendirilme sayısı 13'ten 101'e çıktı.
- Ters yönde 400 HAR testinden yanlışlıkla WISDM'e gidenler 85'ten 111'e çıktı. İlk üç odanın üçten altı adaya geçişi tam haritada %93,50 → %69,92, ortalanmış haritada %89,00 → %68,42 oldu. Daha küçük gerilemenin başlangıç seviyesi de düşük.
- **Ek sınama.** V1.8'in beş bölmesinde seçilmiş tüm koşu pencerelerini dışladık. Aynı kişi kotalarıyla 376 telefon ve 376 saat penceresi daha seçtik. Kayıp sırasıyla 43,84 ± 7,72 ve 41,50 ± 10,79 puandı. Her iki cihazda yine 5/5. V1.7'nin eski yürüyüş, oturma ve ayakta durma karışımında kayıp yalnız 7,00 ve 8,50 puan.

## Yorum ve V1.10 kararı

Bölge toplamları eşitken farklı frekans desenleri artık aynı haritayı verebiliyor. Ancak ortalama hem frekans sırasını hem de değerlerin kendi aralarındaki farkı siliyor. Bu deney V1.5'in kaybının ne kadarını bu iki etkenin açıkladığını göstermiyor. V1.5 korunuyor.

**V1.10'da** tam harita kontrolünün her 4×4 bölgesinde her sütunun dört değerini küçükten büyüğe sıralayacağız. Böylece aynı değerler ve saçılım kalacak, özgün satır sırası kaybolacak. WISDM doğruluğu tam haritaya göre iki cihazda da ortalamada ve en az dörder tohumda düşerse özgün sıranın katkısı desteklenecek. Aksi halde V1.9 kaybını yalnız sıraya bağlamayacağız.

## Düzen ve tekrar

[V1.3](../v1.3/) ve [V1.8](../v1.8/FPR_deney_v1_8.py) düzeninde Fashion-MNIST, FSDD, UCI HAR, Kuzushiji-MNIST, ESC-10 ve WISDM (0–5). Ön işleme biçimi biliyor. Ses 8 kHz'de 128 ms, ivme 20 Hz'de iki saniye. Dolgu yok. Her harita önce kendi tepesine bölündü. V1.5 basınç ve yayılım dahil aynı yedi yoklamayı dört bölgede uyguluyor.

Her oda için 240 referansın ortalaması ve 80 ayrı kalibrasyon örneği kullanıldı. En yakın merkez seçildi. Askı eşiği kalibrasyondaki en yakın iki mesafenin göreli farkının 10. yüzdeliği. Koşu ve saat kayıtları hiçbir merkez veya eşiğe girmedi. Model eğitilmedi. Görev etiketi karara verilmedi. Ölçüm kaynak seçimine ait, koşu sınıflandırması ölçülmedi.

Telefon ve saat kişi başına eşleşiyor, aynı an garanti edilmiyor. Tohum başına cihazda 80, 63, 80, 73 ve 80 kesit var. Test kişileri ilgili bölmede referans ve kalibrasyondan ayrı. Tohumlar arasında kişiler örtüşüyor. Ek kesitler aynı 34 kişiden. Eski testler tekrar kullanıldı. Yeni kişilere, sensörlere veya koleksiyonlara genelleme belirsiz.

V1.9 ek işlem olarak 16 dörtlü ortalama hesaplar. Harita kontrolleri altı adet 64 boyutlu mesafe, oda başına 512 bayt ve iki ortak diziyle toplam 4.096 bayt kullanır. V1.5'te 1.792 bayt. Geçici diziler ve sayaçlar hariç. Kod altı eski yöntemin iki tablodaki toplam 240 satırını V1.8 ile karşılaştırır. Önbellekli iki CPU çalıştırması 78 ve 81 saniye sürdü. Üç CSV bayt bayt eşleşti.

Depo kökünde Python 3.12 ve [V1.3 bağımlılıkları](../v1.3/) ile çalıştırın. Arşivler varsa ilk Python komutuna `--offline` eklenebilir.

```bash
d=experiments/fpr/v1.9
python -B "$d/FPR_deney_v1_9.py" --data data_fpr --out tekrar_v1_9
for f in FPR_sonuclar_v1_9.csv cihaz.csv farklar.csv; do cmp "tekrar_v1_9/$f" "$d/$f"; done
python -B "$d/test_v1_9.py" -v
```

CSV'de `grup` eski etkinlikleri, koşuyu veya ek koşuyu belirtir. `k_i_j` gerçek i için seçilen j sayısıdır. Farklar tam harita eksi ortalanmış harita, geçiş sayıları tam haritadan ortalanmışa doğrudur.
