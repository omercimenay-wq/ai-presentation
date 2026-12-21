# 005 · Ölçümden önceki plan

21 Aralık 2026 · 03.05 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/7e1c02b9499f70149b348f105fd650398f9a7197)

[004](../004-yanki-kaymasi/) altı odada %64,92, harekette %55,63 buldu. Her girdide üç basınç sınırının her biri için asıl harita ve 42 maskeli harita işleniyor. Pahalı kısım aynı yerel baskı desenlerinin defalarca hesaplanması olabilir.

**Öngörü.** Bir yatay ve bir düşey yayılım adımı, bir çıktı noktasında en çok 3×3 bölgeyi görür. Bu yüzden her eksen için altı kodlu maske ve ortak maskesiz haritadan bütün tekli ve ikili yankıları satır veya sütun seçerek kurabilmeliyiz. 001011 dizisinin altı fazı her konumda sıfırdan farklı, en çok iki şeridi kapalı tüm üçlüleri kapsar. Üç basınç sınırında 129 yerine 39 çift sıralı yayılım yeterli olmalı. Profil çıkarma süresinin de düşmesini bekliyoruz.

**Tek değişken** şerit yanıtlarının elde ediliş biçimi. Yatay ve düşey darbelerin iki sırası, basınç sınırları, şerit aralıkları, 28+12 bileşen, oda özetleri, karar, askı ve 004'ün tüm bölmeleri aynı kalacak. 101–105 tohumlarında altı kaynağın her birinden 240 referans, 80 kalibrasyon, 80 test ve tohum başına 60 ek hareket penceresi. Bunlar 004'te görüldü. Yeni testle genelleme iddiası yok. Hiçbir model eğitilmeyecek.

- **Birincil ölçüt.** Tüm haritalarda her tekli ve ikili yankının ve 40 sayının doğrudan hesaba göre en büyük mutlak farkı en fazla 10⁻¹² olsun. 2–6 oda adımlarında ve ek harekette tek bir oda veya askı kararı bile değişirse tam koruma başarısız. Gerçek yayılım sayısı ayrıca sayılacak.
- **Mekanizma kontrolü.** Aynı altı fiziksel maskeyle okuma fazını bir kaydırmak eşdeğerliği bozmalı. Üçte birini kapatan üç maske ve bunların tersleri, aynı yerel üçlüleri başka sırayla sunduğundan tam eşdeğer kalmalı. Dolayısıyla 001011'e özgü bir üstünlük beklemiyoruz. Sınır deneyi olarak 505 tohumlu 64 bağımsız düzgün [0,1) haritada her eksendeki adımı iki kez uygularsak 3 şeritlik okuma en az bir yerde 10⁻¹² sınırını aşmalı.
- **Karşılaştırma.** Doğrudan 004, 003 güç, 001 sıralı, V3 bölgesel, harita ve 32 sabit rastgele izdüşümün ortalaması. Doğruluk, makro F1, karışma, askı, kabul başarısı, ilk üç oda kaybı, tohumlar arası örnek standart sapması ve bellek raporlanacak.
- **Süre ayrı bir iddia.** Tek iş parçacığı, her tohumda kaynak başına ilk 40 referanstan oluşan 240'lık paket ve tek girdi (sırayla ilk beş kaynağın ilk referansı). Aynı ortak hesap ve aynı son okumayla doğrudan ve kodlu tam profiller. Birer ısınma ardından sıra değiştirerek beşer tekrar, medyan süre. Her iki boyutta ayrı ayrı en az dört tohumda hızlanma olursa pratik hız iddiasını destekleyeceğiz. Ayar seçimi yok.

Tamlık bozulursa kodlamayı bırak. Tamlık korunup süre düşmezse veri taşıma yükünü araştır. İkisi de sağlanırsa yeni soru, daha geniş yayılımda gereken yerel desen sayısının maliyete değip değmeyeceği.
