# 19 Aralık 2026 · ReLU'nun sıfırladığı değerler işe yarıyor mu?

**Hipotez.** Bir nöronun sıfırın ne kadar altında kaldığı, girdinin hangi göreve ait olduğunu ayırt etmeye yardımcı olabilir.

Bir nöron iki görüntü için −0,1 ve −4 üretsin. ReLU bunların ikisini de sıfıra dönüştürür. İki kanallı ölçümde ilk görüntü [0 | 0,1], ikinci görüntü [0 | 4] olarak temsil edilir. İlk kanal pozitif kısmı, ikinci kanal negatif kısmın büyüklüğünü taşır.

## Deney

Split Digits'te beş ayrı rakam çifti ve beş rastgele tohum kullanıldı. Her tekrarda bütün karşılaştırmalar aynı eğitim örneklerini ve aynı uzmanları kullandı. Yönlendirme için ilk uzmanın dondurulmuş gizli katmanında her rakama bir merkez ayrıldı. En yakın merkezin ait olduğu uzman, son rakam kararını verdi. Uzmanların olağan eğitimine ek bir eğitim yapılmadı.

Yalnızca yönlendirme için kullanılan ölçüm değişti. Negatifleri ayrı kanalda tutmanın etkisini anlamak amacıyla işaretli değerleri ReLU öncesinde doğrudan okumayı da denedik. Ham piksel kontrolü gizli katmanı atladı.

```bash
python daily/2026-12-19/deney.py
```

Komutu depo kökünde çalıştırın. Yeni sonuçlar `runs/2026-12-19/results.csv` altına yazılır. [Kaydedilen ölçümler](results.csv) ve [deney kodu](deney.py) bu klasördedir.

## Bulgular

Tablo, tohumlar arasındaki ortalama ± örnek standart sapmayı yüzde cinsinden verir. Bellek sütunu yalnızca 10 merkezin 64 bit kayan nokta değerlerini sayar.

| Ölçüm | Görev doğruluğu | Rakam doğruluğu | Merkez belleği |
|---|---:|---:|---:|
| ReLU | 87,11 ± 1,71 | 86,89 ± 1,62 | 7.680 bayt |
| Pozitif ve negatif iki kanal | 89,26 ± 1,37 | 89,00 ± 1,30 | 15.360 bayt |
| ReLU öncesi işaretli değer | 89,22 ± 1,39 | 88,96 ± 1,30 | 7.680 bayt |
| Ham piksel | 91,07 ± 1,20 | 90,85 ± 1,26 | 5.120 bayt |

**Yorum.** İki kanallı ölçüm, ReLU'ya göre beş tohumun tamamında daha başarılı oldu. Görev doğruluğu ortalama 2,15 yüzde puan arttı. Ancak iki kanalın doğrudan işaretli değerlere göre farkı yalnızca 0,04 puandı. Bu küçük fark iki kat merkez belleğini haklı çıkaracak güçlü bir kanıt sunmuyor. Ham piksel kontrolü iki kanaldan 1,81 puan önde kaldı.

Bu gözlem, negatif değerlerde görev ayrımına yardımcı bilgi bulunmasıyla uyumlu. Fakat dönüşüm, örnekler arasındaki uzaklıkları da değiştiriyor. Sonuçları yalnızca bilgi kaybıyla açıklayamayız. Tek katman, tek veri kümesi ve daha önce kullanılan test bölmeleri üzerinde çalıştık. Bir sonraki sınama, ilk uzmanın hangi rakamlarla eğitildiğini değiştirerek bu kazancın devam edip etmediğini ölçebilir.

## Yakın çalışma

Shang ve arkadaşları, [Understanding and Improving Convolutional Neural Networks via Concatenated Rectified Linear Units](https://proceedings.mlr.press/v48/shang16.html), ICML 2016. Pozitif ve negatif bileşenlerin ayrılması CReLU'dan bilinir. Bu deneyde aynı işlem, eğitilmiş uzmanların sınıflandırma katmanları korunarak yalnızca görev seçimi sırasında uygulanır.
