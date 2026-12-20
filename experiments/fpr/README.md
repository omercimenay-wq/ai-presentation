# FPR · Kırılma profiliyle görev tanıma

Bir nesneye vurunca çıkan ses, nasıl dağıldığı veya hangi tarafının daha fazla titreştiği bize ne anlatır? Bu çalışmada girdiyi sabit işlemlerle yokluyor, tepkileri ayrı tutuyor ve en yakın ortalama tepkiyi veren odayı seçiyoruz. Karar sırasında gerçek görev etiketi verilmez. Ek bir yönlendirici eğitilmez.

**Son tamamlanan deney [V3 · Altı bağımsız kaynak](v3/).** Bölgesel profil veri türünü %88,50, doğru kaynağı %63,42 oranında seçti. Çevre seslerinin yalnızca %26,75'i doğru odaya gitti. Bir sonraki soru, en yüksek enerjili ses kesitini seçmenin bu hataya katkısı.

| Sürüm | Neyi değiştirdik? | Ne öğrendik? |
|---|---|---|
| [V1 kod](FPR_deney.py) · [ölçümler](FPR_sonuclar.csv) | Dört yoklama ve dört bölge | Split Digits'te tek ortalama %22,78, dört tepki %25,74, bölgesel profil %41,74. |
| [V2](v2/) | Yayılım, bağlantı, düşey enerji merkezi ve karma kalibrasyon | Bölgesel profil aynı rakamlarda %67,37'ye çıktı. Gürültüde daha az askı, daha yüksek doğruluk getirmedi. |
| [V3](v3/) | Görüntü, ses ve hareketten altı kaynağı sırayla ekledik | Altı kaynakta bölgesel profil ortak harita merkezini ortalama 4,29 puan geçti. Benzer kaynaklar karıştı. |

V1 ve V2'de rakam çiftleri, V3'te farklı veri kaynakları birer odadır. V2 ile V3'ün yüzdeleri doğrudan çıkarılamaz. Her sürümün kendi karşılaştırmaları ilgili klasördedir. Projenin [günlük deneyleri](../../daily/) ayrı bir dizidir.
