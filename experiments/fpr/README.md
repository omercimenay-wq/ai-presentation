# FPR · Kırılma profiliyle görev tanıma

Bir nesneye vurunca çıkan ses, nasıl dağıldığı veya hangi tarafının daha fazla titreştiği bize ne anlatır? Bu çalışmada girdiyi sabit işlemlerle yokluyor, tepkileri ayrı tutuyor ve en yakın ortalama tepkiyi veren odayı seçiyoruz. Karar sırasında gerçek görev etiketi verilmez. Ek bir yönlendirici eğitilmez.

**Son tamamlanan deney [V4 · Ses kesitinin yeri](v4/).** Ortadaki 128 ms genel doğruluğu artırdı, çevre seslerinde 5,50 puan kaybettirdi. V3'ün tepe kuralı korunuyor. V5'te 34 boş haritanın etkisini sınayacağız.

| Sürüm | Neyi değiştirdik? | Ne öğrendik? |
|---|---|---|
| [V1 kod](FPR_deney.py) · [ölçümler](FPR_sonuclar.csv) | Dört yoklama ve dört bölge | Split Digits'te tek ortalama %22,78, dört tepki %25,74, bölgesel profil %41,74. |
| [V2](v2/) | Yayılım, bağlantı, düşey enerji merkezi ve karma kalibrasyon | Bölgesel profil aynı rakamlarda %67,37'ye çıktı. Gürültüde daha az askı, daha yüksek doğruluk getirmedi. |
| [V3](v3/) | Görüntü, ses ve hareketten altı kaynağı sırayla ekledik | Altı kaynakta bölgesel profil ortak harita merkezini ortalama 4,29 puan geçti. Benzer kaynaklar karıştı. |
| [V4](v4/) | İki ses kaynağında en enerjik kesitle orta kesiti karşılaştırdık | ESC-10 %26,75 → %21,25. Konuşma %66,75 → %73,25. |

V1 ve V2'de rakam çiftleri, V3 ve V4'te farklı veri kaynakları birer odadır. V2 ile V3'ün yüzdeleri doğrudan çıkarılamaz. Her sürümün kendi karşılaştırmaları ilgili klasördedir. Projenin [günlük deneyleri](../../daily/) ayrı bir dizidir.
