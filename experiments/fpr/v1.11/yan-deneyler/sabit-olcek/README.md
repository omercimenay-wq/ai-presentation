# Saatteki artış, ölçekler sabitken de görülüyor mu?

21 Aralık 2026 · 08.31 İstanbul · [Ana deney](../../) · [Kod](deney.py) · [Ölçümler](sonuclar.csv)

## Ölçüm öncesi plan

[V1.11'de](../../) sıralama saat koşusunda WISDM seçimini 13,75 puan artırdı. Sıralama yankıların yanı sıra her tepkinin referans saçılımını da değiştiriyor. Dar bir aralığa sıkışan tepkiyi kendi küçük standart sapmasına böldüğümüzde küçük farklar büyüyebilir.

**Tek değişiklik.** Sıralı V1.5'in 28 tepkisi ve altı sıralı oda merkezi aynen kalsın. Yalnızca uzaklıktaki 28 böleni, özgün V1.5'in aynı referanslarından gelen standart sapmalara sabitle. P7 dahil her tepki yerinde kalıyor. Her girdiye aynı kural uygulanacak.

Öngörü, saat kazanımının yeniden ölçeklemeye gerek kalmadan da görüleceği. Ana koşuda askı öncesi doğru WISDM oranında sabit ölçekli sıralı profil özgün V1.5'i ortalamada ve en az dört tohumda geçerse destek var. Diğer durumda bu öngörüyü desteklemeyeceğiz. Aynı pencerelerde normal sıralı V1.5 ile farkı ve telefondaki sonucu da raporlayacağız. Testten ayar seçimi yok.

## Gözlenen sonuçlar

**Evet.** Eski ölçekleri koruduğumuzda saat başarısı beş tohumda da özgün V1.5'i geçti. Yüzdeler 101–105 tohumlarının eşit ağırlıklı ortalaması. Farklar yüzde puan ± tohumlar arası örnek standart sapması.

| Cihaz | V1.5 | Sıralı | Sabit ölçekli sıralı | Sabit − V1.5 | Sabit − sıralı |
|---|---:|---:|---:|---:|---:|
| Telefon | 30,54 | 29,26 | 30,46 | −0,08 ± 6,74 | +1,20 ± 2,72 |
| Saat | 55,02 | 68,78 | 70,60 | +15,57 ± 12,31 | +1,82 ± 2,08 |

Ölçeği sabitlemek 376 saat kararının 27'sini değiştirdi. HAR'a giden sayı 104'ten 97'ye indi. WISDM sayısı 258'den 265'e çıktı. Ana kazanımın görülmesi için ölçeği yeniden hesaplamak gerekmiyor. Sabit ölçeğin sıralıya karşı farkı üç tohumda pozitif, ikisinde sıfır. P7'nin payını ayırmak için ana V1.12 planı geçerli.

Yalnız koşu örneklerinin altı aday arasındaki oda seçimi ölçüldü. Test pencereleri V1.11 ile ortak. Başka odalardaki kaybı veya yeni kişilere aktarımı bu sonuçtan çıkaramayız. Varsayılan yöntem değişmedi.

## Tekrar

[V1.11 ortamında](../../) depo kökünden çalıştırın. Yerel arşivlerle `--offline` eklenebilir.

```bash
python -B experiments/fpr/v1.11/yan-deneyler/sabit-olcek/deney.py --data data_fpr
```

Her odanın 240 referansı için iki profil hesaplanır. Sabit ölçekte karara yalnız altı sıralı merkez ve özgün ölçeğin iki ortak dizisi girer (1.792 bayt). Kalibrasyon ve askı kullanılmadı. Cihaz karar kuralına girmedi. İki kontrolün her oda ve tohumdaki sayıları ana deneyle doğrulandı. CSV'de `degisen` iki sıralı yöntemin farklı karar sayısıdır.
