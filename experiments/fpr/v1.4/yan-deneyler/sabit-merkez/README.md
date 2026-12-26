# Sabit merkezlerle ses kesitinin etkisi

20 Aralık 2026 · 17.21 İstanbul · [V1.4 ana deneyi](../../) · [Kod](deney.py) · [Sonuçlar](sonuclar.csv)

## Önceki gözlem ve plan

V1.4'te hem referansları hem gelen sesi ortadan alınca 400 çevre kaydında 22 net doğru kaybettik. 34 orta kesitte harita tamamen boştu. Kaybın tamamı bu örneklerde mi, yoksa dolu kesitler de etkileniyor mu?

V1.4'ün orta kesit merkezleri ve uzaklık ölçekleri sabit kalacak. Yalnız **gelen** iki ses kaynağındaki 128 ms'yi orta yerine tepe yapacağız. Altı oda yarışacak. Askı öncesi sonucu ölçtüğümüzden eşiğe ihtiyaç yok. Bu, referans ve gelen ses kuralını geçici olarak ayıran bir teşhis. Yeni bir yönlendirme kuralı önermiyoruz.

Beklenti, tepeden dinleyince çevre doğruluğunun artması. Beş katın en az dördünde ve ortalamada artış tutarlı destek sayılacak. Orta haritası dolu örneklerde de net kazanım varsa girdi tarafındaki farkı yalnızca boşlukla açıklayamayız. Boşluk bilgisi yalnızca sonuçları gruplamak için kullanılacak. Konuşmayı ve doğrudan haritayı da kontrol edeceğiz.

## Sonuç

Beklenti tersine döndü. **Boş orta haritaların 34'ü de çevre odasına gitti.** Aynı sıfır haritası aynı bölmedeki tüm kayıtlar için aynı tepkiyi verir. Bu örnekler, V1.4'teki 85 doğru çevre kararının %40'ını oluşturdu. Testteki konuşma kayıtlarının hiçbirinde böyle bir harita yoktu. Boşluk bu veri düzeninde bir kaynak ipucu olabilir. Bu başarı ses içeriğinin tanındığını göstermez.

| V1.4 merkezleri sabit | Örnek | Orta doğru | Tepe doğru | Düzelen | Bozulan |
|---|---:|---:|---:|---:|---:|
| FPR · çevre, orta harita boş | 34 | 34 | 9 | 0 | 25 |
| FPR · çevre, orta harita dolu | 366 | 51 | 49 | 38 | 40 |
| FPR · konuşma | 400 | 293 | 294 | 37 | 36 |
| Harita · çevre | 400 | 74 | 71 | 55 | 58 |
| Harita · konuşma | 400 | 308 | 281 | 31 | 58 |

FPR'de çevre doğruluğu %21,25'ten %14,50'ye indi. Tepe eksi orta farkı −6,75 ± 4,64 puan (beş katın örnek standart sapması). Her katta geriledi. Net 27 kaybın 25'i orta haritası boş gruptaydı. Konuşma farkı +0,25 ± 13,59 puandı. Harita kontrolü boş orta kesitlerde 0/34 doğru verdi.

**Ana sonuçla ilişkisi.** Aynı tepe girdileri V1.3'ün tepe referanslarında 107, V1.4'ün orta referanslarında 58 doğru verdi. Sonra girdiyi de ortaya alınca 85'e çıktı. Böylece V1.3 → V1.4 net farkı seçilen sırada −49 + 27 = −22 olarak ayrılıyor. Farklı kesit kurallarının uyuşmaması ara sonucu etkileyebilir. Bu ayrım nedenlerin bağımsız büyüklüğünü vermez. V1.5'te referans ve gelen ses birlikte değişeceğinden bu deney V1.5'in sonucunu öngörmeye yetmez. Başarıyı boş ve dolu gruplarda ayrıca raporlamak yararlı olur.

## Tekrar

[V1.4](../../) ortamında, aynı 101–105 bölmeleri ve veri arşivleriyle depo kökünden çalıştırın. Arşivler yoksa `--offline` seçeneğini kaldırın.

```bash
python -B experiments/fpr/v1.4/yan-deneyler/sabit-merkez/deney.py --data data_fpr --offline
```

Tüm ölçümler aynı testlerin yeniden kullanıldığı tanı amaçlı karşılaştırmalardır. Her iki yöntemin orta kesit karışma tabloları V1.4 ile karşılaştırıldı. Diğer dört kaynağın kararları değişmedi. Model eğitilmedi. Kalıcı yönlendirme belleği V1.4 ile aynı. İki kesit ayrı ayrı değerlendirildi, tahminleri birleştirilmedi.
