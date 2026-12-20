# 003 · Ölçümden önceki plan

20 Aralık 2026, 21.06 İstanbul (UTC+3). [002](../002-ters-denge/) sonunda dalın başı `6fc0f97`. Bu yerel planı sonuçları çıkarmadan önce yazıyoruz. Plan ve sonuçlar tek commit ile yayımlanacak.

**Soru.** [001](../001-darbe-sirasi/) profilinde ilk üç odanın doğruluğu %93,00 idi. Aynı ölçeği koruyarak üç rakip eklemek bunu %68,00'e düşürdü. İki yakın şeridi aynı anda susturunca tek tek susturmaların açıklayamadığı yankı, özellikle aynı türden rakipleri ayırır mı? Komşu şeritlerdeki yapı, sınırlı yayılım sırasında iki basıncın birbirini ne kadar değiştirdiğine yansıyabilir.

**Sabit müdahale.** 001'in üç basınç sınırında iki darbe sırasının fark haritasını al. Maske öncesine göre değişimi, iki paralel şerit ayrı ayrı sıfırlandığında topla (T), birlikte sıfırlandığında doğrudan ölç (B). Harita üzerinde B−T hesapla. Her iki eksende, indisleri 1 veya 2 farklı bütün çiftleri kullan. Kareler toplamını çift sayısına böl, kökünü al ve maskesiz girişin normuna böl. 2 eksen × 2 aralık × 3 sınır = 12 sayı. İndis farkı 3'te iki şeridi birlikte gören hücre yok. Bu uzaklıkta B−T'nin en büyük mutlak değeri 1e−12'yi aşarsa deneyi geçersiz say. Bu kontrolü imzaya katma.

**Kontroller.** 001'in aynı 28 bileşenine 12 sayı ekle. Aday B−T, ana kontrol yalnızca işareti değiştiren B+T. İkisi de aynı dört haritayı kullanır. Ayrıca yalnız T, yalnız B eklemelerini ve değişmemiş 001'i karşılaştır. Tek başına B−T, V3 bölgesel 28, ham harita 64 ve 32 sabit rastgele 40 boyutlu izdüşümün ortalama puanı da raporlansın.

**Karar kuralı.** Her altı oda açıkken, askıdan önce, B−T eklenince doğruluğun 001, B+T, B ve T seçeneklerinin her birini hem ortalamada hem beş bölmenin en az dördünde geçmesini bekliyoruz. Ayrıca aynı türdeki öteki odayı seçme sayısının bütün testlere oranı ortalamada 001'e göre azalmalı. Biri bile sağlanmazsa mekanizmayı ileri taşımayacağız. Eşitlik kazanç sayılmaz.

**Yan ölçümler.** Makro F1, askı, kabul doğruluğu, karışma matrisi, ilk üç odanın kaybı ve maliyet. İlk üç odanın ölçeğini sabitleyip o sırada doğru seçilenlerin kaçının yeni rakibe, bunların kaçının kendi türündeki rakibe gittiğini say. Bu sayım karar kuralına girmeyecek.

**Düzen.** V3'ün altı kaynağı, sırası, 8×8 dönüşümleri ve 101–105 bölmeleri sabit. Oda başına 240 referans, 80 kalibrasyon, 80 test. Referans ortalaması ve ortak eksen sapmaları, harita kontrolünde doğrudan mesafe. Askı sınırı yalnız kalibrasyon marjlarının 10. yüzdeliği. Model, testte oda bilgisi ve ayar taraması yok. Önceki testler tekrar kullanıldığından çalışma keşif amaçlı.
