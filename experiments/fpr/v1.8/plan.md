# V1.8 · Koşu için ölçüm öncesi plan

20 Aralık 2026 · 23.25 İstanbul · Başlangıç [V1.7](../v1.7/), dal başı `24ec7dc`.

**Dayanak.** V1.7, V1.5'e göre altı oda doğruluğunu 0,98 puan düşürdü. V1.5 korunacak. V1.5 ile WISDM telefon pencerelerinin %92'si, saat pencerelerinin %78'i hareket odalarına gitti. [Etkinlik ayrımında](../v1.7/yan-deneyler/hareket-turu/) net 56 kaybın 44'ü yürüyüşte görüldü. Bilekteki periyodik salınım, zaman ve frekansa yayılan yankıyı ses haritalarına yaklaştırıyor olabilir. Cihaz ve konum ayrı değiştirilemiyor.

**Tek değişiklik.** V1.7'nin cihaz karşılaştırmasında sınama etkinliğini yürüyüş, oturma ve ayakta durma karışımından ilk kez koşuya (WISDM B) geçir. Koşuyu referanslara veya kalibrasyona katma. Önceki etkinlikleri ve V1.7'deki altı yöntemi aynı bölmelerle tekrar ölç. V1.5 birincil. Diğerleri tanı kontrolü, kazanan seçilmeyecek.

**Sabitler.** 101–105, aynı altı oda ve sıra, 240 referans ve ayrı 80 kalibrasyon, oda ortalamaları, yayılım dahil yedi yoklama × dört bölge, V1.5 ortak ölçek ve marjın 10. yüzdeliği. Her iki cihaz için ivme büyüklüğü, kesinti sınırı 150 ms, 20 Hz, 2 saniye, 8×8 harita ve tepe normalizasyonu V1.7 ile aynı. Eğitim yok. Her tohumda V1.7 telefon testinde kişi başına düşen toplam sayıyı her iki cihazda koşu için de kullan. Cihaz başına o kişiden kalan pencere yetersizse iki cihazı ortak sayıya indir ve bildir. Yetersizliği başka kişiden tamamlama. Koşu pencerelerini cihaz içinde tohumlar arasında tekrar seçme. Kişiler tohumlar arasında örtüşebilir. Telefon ve saat aynı kişiden, eşzamanlılık şartı yok. Çekiliş için 81000 + tohum kullan.

**Birincil ölçüt.** Tüm altı oda açıkken, askıdan önce, HAR veya WISDM'e yönlendirilen koşu örneklerinin yüzdesini hesapla. V1.5'te telefon eksi saat farkı beş tohumun eşit ortalamasında pozitif ve en az dördünde kesin pozitifse V1.7'nin cihaz farkını destekler. Aksi durumda önceki sonucu o etkinliklerle sınırla. Eşitlik destek sayılmaz. 14 puanlık büyüklüğün tekrarı şart değil.

**İkincil ölçüler.** Doğru kaynak (yalnız WISDM), ses ve diğer odalara gidiş, askı ve kabul doğruluğu, tohumlar arası örnek sapması ve kişilere eşit ağırlık veren tür farkı. Dengeli altı oda için özgün testte sadece son oda örneklerini ilgili cihaz örnekleriyle değiştirerek doğruluk, makro F1, karışmalar ve ilk üç oda etkisini hesapla. Kişi sayısı veya pencere sayısı değişirse ayrıca belirt. Önceki sınama kümelerinin tekrarı bağımsız kanıt sayılmayacak. Ayar seçimi yapılmayacak.
