# 007 · Ölçüm öncesi plan

21 Aralık 2026 · 08.59 İstanbul · [Dalın başlangıcı](https://github.com/omercimenay-wq/ai-presentation/commit/eaf59e7ef9c15190787288ac3a2634dd8fea3fd6)

[006](../006-isik-gecisi/) ses kaynağı seçiminde kanallar hizalıyken %52,88, karıştırılınca %53,61 verdi. Tek bir bağlantının nereden geçtiği yerine bağlantı değişince çıkışın ne kadar oynadığı bilgi taşıyabilir. Bir frekans yolu birkaç pencerede güçlü kalıyorsa, aynı kablo değişimi bu pencereleri birlikte etkileyebilir.

**Müdahale.** 006'nın ışık geçiren iki yarısı ve 001'in ilk 28 sayısı sabit. 2, 4 ve 8 katman, iki eksen ve iki geçirgenlik için toplam 12 yeni tepki al. Sekiz orta kanalın tüm eşit olasılıklı bağlantıları altında pencerelerin toplam çıkışının standart sapmasını beklenen toplam çıkışa böl. Beklenti sıfırsa tepki sıfır. Aynı bağlantıyı o ölçümün tüm pencerelerinde kullan. Örnek çekmeden tam hesabı yap.

**Ayırıcı kontrol.** Her pencerenin bağlantısını bağımsız değiştir. Tek pencerenin tüm olası çıkışları ve toplamın ortalaması sabit, yalnız pencereler arası ortak dalgalanma kalkıyor. Sekiz katmanda tek pencere olduğu için iki tepki aynı olmalı. İki yöntemi 12 sayı tek başına da ölç. 006'nın hizalı, karışık ve ortada dağıtılmış çıkışları, 005, 001, bölgesel profil, ham harita ve rastgele izdüşüm de aynı veriyi görecek. Karışık ve rastgelede 006'nın 32 sabit çekilişinin puan ortalaması.

**Ana sınama.** 101–105 için altı oda açıkken, askı öncesinde 007'ye ayrılan yeni 40 konuşma ve 40 çevre kaydının doğru kaynağa giden yüzdesi. Konuşmada beş bölmenin tüm referans, kalibrasyon, test ve 006 ek indislerini dışla. Test konuşmacısının her rakamından dört kayıt al (71200 + tohum). Çevrede ESC-10 ve 006 ek özgün kayıtlarını dışla. Test katında ESC-10 dışı 40 sınıftan birer kayıt al (71300 + tohum). Kayıtları tekrarlama. Bunlar bu keşif dizisinde yeni kayıtlar, yeni kişiler veya yeni bir koleksiyon yok.

**Öngörü ve sınır.** Ortak bağlantılı 40 sayı bağımsız 40 sayıyı yeni seste hem beş tohumun eşit ortalamasında hem en az dört ayrı tohumda geçerse birlikte dalgalanmanın katkısı desteklenecek. Eşitlik kazanım sayılmaz. Aksi durumda bu açıklama desteklenmeyecek. Yöntemi sürdürmek için ayrıca yeni seste hizalı ve karışık 006'yı ortalamada geçmeli, hizalıya göre karşılıklı ses hatası azalmalı ve eski altı oda genel doğruluğu düşmemeli. Ayar seçimi yok.

**Sabitler.** 006'nın kaynak sırası, ön işlemesi, 240 referans, 80 kalibrasyon, 80 sınama / oda, ölçeği, en yakın oda ortalaması ve askı kuralı korunacak. Ana testten ayrı olarak 006'nın eski ses ve hareket örnekleri yeniden ölçülecek. İlk üç odanın değişimini, karışmaları, makro F1, askı, kabul, tohumlar arası örnek standart sapmasını ve maliyeti raporla. Zamanlama yalnız referans girdilerinde tek iş parçacığında bir ısınma ve beş tekrar. Tam hesabı küçük bir örnekte tüm bağlantıları sayarak denetle. Model eğitimi yok.

## Kayıt uygunluğu düzeltmesi · 09.01 İstanbul

İlk çalıştırma, hiçbir profil puanlanmadan çevre kayıtlarını ayırırken durdu. 1. kattaki gıcırdayan kapı (33), 4. kattaki çamaşır makinesi (35) ve 5. kattaki havai fişek (48) sınıflarının her birinde sekiz kesitin hepsi 006'da kullanılmış tek bir özgün kaynağa ait. Bu üç boş kontenjanı katlar arasında döndürüyoruz. 1. katta 33 yerine 48, 4. katta 35 yerine 33, 5. katta 48 yerine 35 kullanılacak. Böylece ilgili katta bir sınıftan iki ayrı kaynağa yer verilecek. Toplamda yine sınıf başına beş farklı kaynak, tohum başına 40 çevre sesi, aynı test katı ve aynı dışlama kuralı korunuyor. Sınıf bileşimi bu üç katta değişiyor. Hipotez, ölçütler ve yöntemler değişmedi.
