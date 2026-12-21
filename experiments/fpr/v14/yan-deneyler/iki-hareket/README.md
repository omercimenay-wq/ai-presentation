# İki hareket odası baş başa

21 Aralık 2026 · 17.28 İstanbul · [V14](../../) · [Kod](deney.py) · [Ölçümler](sonuclar.csv)

## Ölçüm öncesi soru

[V14](../../) saat koşusunda V13'e göre altı ek doğru verdi (250 → 256). Buna karşın HAR'a giden hata 112 → 113 oldu. Sabitler iki hareket kaynağını birbirinden ayırmak yerine ses ve görüntü odalarını geriye itiyor olabilir.

Yalnız yarışan oda sayısını değiştir. Altı odanın referansları, ölçekleri, P7 sabitleri, 101–105 bölmeleri ve uzaklıkları aynı kalsın. Her sorgu için aynı iki adaydan, HAR ve WISDM'den, yakını seç. Askı öncesinde WISDM saat doğruluğu ve iki kaynağın eşit ağırlıklı doğruluk ortalaması V13'e göre birlikte artarsa (ortalamada ve aynı en az dört tohumda) doğrudan ayrımın iyileştiğine destek var. Aksi halde altı odadaki kazancı doğrudan ayrıma bağlama. Telefon, V5 ve tam harita ek kontroller.

## Sonuç

**İki adayla ölçüt 0/5 tohumda karşılandı.** Altı adayda V13'ten V14'e geçince saatte ESC-10'a giden yedi WISDM örneği düzeldi. HAR'a giden bir örnek düzeldi, iki doğru HAR'a kaydı. Böylece toplamda altı doğru kazandık. Yalnız iki hareket odası yarışınca 376 saat penceresinde 264 → 263, 400 HAR sınamasında 259 → 258 doğru kaldı.

İki adayda yüzde doğruluklar, tohumlara eşit ağırlık verildi. Dengeli doğruluk, ilgili cihazın WISDM doğruluğu ile HAR doğruluğunun ortalaması. Aynı HAR grubu iki cihazda da kullanıldı.

| Yöntem | WISDM saat | WISDM telefon | HAR | Dengeli saat | Dengeli telefon |
|---|---:|---:|---:|---:|---:|
| Tam harita | 71,41 | 69,02 | 67,25 | 69,33 | 68,14 |
| V5 | 58,59 | 32,81 | 70,00 | 64,30 | 51,41 |
| V13 | 70,30 | 28,46 | 64,75 | 67,52 | 46,61 |
| V14 | 70,07 | 28,78 | 64,50 | 67,28 | 46,64 |

V14 − V13 farkı saatte WISDM için −0,23 ± 1,56 puan, dengeli doğrulukta −0,24 ± 0,47 puan. Dengeli fark 101–105 sırasıyla 0, −1,08, 0, −0,12 ve 0 puan. Telefonda dengeli fark +0,03 ± 0,83 puan. ± değerleri tohumlar arası örnek standart sapması.

Saatteki altı ek doğru, ses odasının daha az seçilmesiyle açıklanıyor. Hareket kaynaklarını ayırmada ek yarar görmedik. Bu küçük farklar genel bir bozulmayı da kanıtlamaz. İki aday yalnız bir mekanizma kontrolü. Gerçek kullanımda adayları önceden daraltabileceğimizi varsaymıyoruz. Aynı kişilerin ve aynı kayıtların yeniden kullanıldığı bu sınama [ana kararı](../../) değiştirmiyor.

## Tekrar

Depo kökünde V14 ortamıyla çalıştırın. Önbellek hazırsa `--offline` ekleyin.

```bash
python -B experiments/fpr/v14/yan-deneyler/iki-hareket/deney.py --data data_fpr
```

CPU'da yaklaşık 99 saniye. Model eğitimi, kalibrasyon, testten ayar seçimi ve çıkarımda görev etiketi yok. Bellek V14 ile aynı. Kod dört yöntemin altı adaylı karışma sayılarını iki kaynak için ana CSV ile doğruluyor. `p7_yok` V13, `sabit_p7` V14. `odadan_i` ve `odaya_i` WISDM sorgularında i odasından WISDM'e ve tersine V13 → V14 karar değişimlerini sayıyor. HAR 2, ESC-10 4.
