# FPR · Kırılma profiliyle görev tanıma

Bir nesneye vurunca çıkan ses, nasıl dağıldığı veya hangi tarafının daha fazla titreştiği bize ne anlatır? Bu çalışmada girdiyi sabit işlemlerle yokluyor, tepkileri ayrı tutuyor ve en yakın ortalama tepkiyi veren odayı seçiyoruz. Karar sırasında gerçek görev etiketi verilmez. Ek bir yönlendirici eğitilmez.

**Son tamamlanan deney [V7 · Oda içi saçılım](v7/).** Altı oda doğruluğu %64,44'ten %63,46'ya indi. V5 korunuyor. Telefon ve saat arasındaki hareket tanıma farkı V8'de koşu kayıtlarıyla tekrar sınanacak.

| Sürüm | Neyi değiştirdik? | Ne öğrendik? |
|---|---|---|
| [V1 kod](FPR_deney.py) · [ölçümler](FPR_sonuclar.csv) | Dört yoklama ve dört bölge | Split Digits'te tek ortalama %22,78, dört tepki %25,74, bölgesel profil %41,74. |
| [V2](v2/) | Yayılım, bağlantı, düşey enerji merkezi ve karma kalibrasyon | Bölgesel profil aynı rakamlarda %67,37'ye çıktı. Gürültüde daha az askı, daha yüksek doğruluk getirmedi. |
| [V3](v3/) | Görüntü, ses ve hareketten altı kaynağı sırayla ekledik | Altı kaynakta bölgesel profil ortak harita merkezini ortalama 4,29 puan geçti. Benzer kaynaklar karıştı. |
| [V4](v4/) | İki ses kaynağında en enerjik kesitle orta kesiti karşılaştırdık | ESC-10 %26,75 → %21,25. Konuşma %66,75 → %73,25. |
| [V5](v5/) | Boş orta haritada en enerjik kesite döndük. Altı kaynağı 2.400 ek örnekle de sınadık. | Çevre sesinde V3'e göre fark eski grupta +2,50, ek grupta −2,50 puan. |
| [V6](v6/) | Her yoklamanın dört bölgesini ortak düzey ve üç farkla ifade ettik | Çift ortalaması %63,97 → %62,91. Yeni 300 örnekte altı oda doğruluğu %64 → %60. |
| [V7](v7/) | V5'in tepki ölçeğini her odanın kendi içindeki saçılımdan hesapladık | Ses +0,75, hareket −1,63 puan. V5'in hareket türü başarısı telefonda %92, saatte %78. |

V1 ve V2'de rakam çiftleri, V3–V7'de farklı veri kaynakları birer odadır. V2 ile V3'ün yüzdeleri doğrudan çıkarılamaz. Her sürümün kendi karşılaştırmaları ilgili klasördedir. Projenin [günlük deneyleri](../../daily/) ayrı bir dizidir.
