# 24 eksik pencere sonucu açıklayabilir mi?

20 Aralık 2026 · 23.31 İstanbul · [V1.8](../../) · [Kod](deney.py) · [Sınırlar](sonuclar.csv)

## Ölçüm öncesi

[V1.8'in cihaz tablosunda](../../cihaz.csv) V1.5'in telefon eksi saat hareket oranı eski etkinliklerde 14,00 puan, koşuda 1,04 puan. Koşuda ortak sayıya inerken 102'de 17, 104'te 7 pencere eksildi. Eski etkinliklerde de yalnız bu sayılar kadar pencere çıkarırsak fark o kadar küçülebilir mi?

V1.7 kararlarını sabit tutup yalnız tutulan pencere sayısını değiştiriyoruz. Hangi pencerelerin çıkacağını bilmiyoruz. Bu yüzden çıkarılabilecek **her alt küme** için geçerli bir alt sınır hesaplayacağız. Beklentimiz, en düşük olası ortalamanın bile koşu farkını aşması. Koşu farkı bu aralığa girerse sayım tek başına açıklamayı dışlayamaz. Bu işlem yönlendirmeyi veya V1.8 kararını değiştirmiyor.

## Sonuç

**Yalnızca 24 pencerenin eksilmesi yeterli değil.** Eski kararlar için beş tohumun eşit ağırlıklı ortalaması en az **7,78**, en çok **18,60** puan olabilirdi. Koşudaki **1,04** puan alt sınırın 6,74 puan altında. Eski fark en olumsuz seçimde bile en az dört tohumda pozitif kalırdı. Koşuda üçünde pozitifti.

Örneğin 104'te telefonda 71, saatte 59 hareket kararı var. Telefonda yedi doğruyu, saatte yedi yanlışı çıkarmaya izin versek bile fark en az (64−59)/73, yani +6,85 puan kalır. Koşuda −1,37 puan gördük. 103'te pencere sayısı hiç değişmediği halde fark +26,25'ten −3,75 puana geçti.

Hesapta bir cihazda h hareket kararı varsa ve n pencereden k tanesi tutulursa kalan isabet sayısı en az `max(0, h−(n−k))`, en çok `min(h,k)` olur. En küçük fark için telefonun alt sınırından saatin üst sınırını çıkardık. Cihazların farklı kişileri kaybetmesine bile izin verdik. Kişi eşleşmesi bu aralığı ancak daraltabilir.

Bu aralık yalnızca V1.7'deki sabit kararların eksilmesi için matematiksel sınırları gösterir. Aynı kişiden farklı anlar seçilmesini, etkinliğin ve cihazın etkilerini ayıramaz. Yeni model veya ayar yok. Beş tohumun toplu sayımları yeterli.

Depo kökünden Python 3 ile çalıştırın. Ek paket ve ham veri gerekmez.

```bash
python -B experiments/fpr/v1.8/yan-deneyler/eksik-pencere/deney.py
```
