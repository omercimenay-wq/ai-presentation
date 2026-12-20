# 004 · Ölçüm öncesi plan

21 Aralık 2026 · 00.04 İstanbul · Başlangıç [003](../003-cift-susturma/), dal başı `8d6373a`. Bu plan yerelde ölçümden önce yazıldı. Tek commit içinde sonuçla birlikte yayımlanacak.

**Dayanak.** 003'te toplam etkileşim gücü eklendiğinde altı oda doğruluğu %64,08'den %63,25'e indi. Aynı türdeki 23 ek hatanın 13'ü HAR ile WISDM arasındaydı. Toplam güç, etkileşimin tepki alanının neresinde yoğunlaştığını kaybediyor. Benzer hareket kaynaklarında çift müdahalenin belirli frekanslara veya zamanlara daha çok yüklenmesi ayırt edici olabilir.

**Tek değişiklik.** 001'in 28 sayısı ile 003'ün şerit maskeleri ve yayılımı sabit. T, ayrı iki susturmanın yankı değişimlerinin toplamı. B, birlikte susturmanın değişimi. Her eksen, aralık ve basınçta, her şerit çiftini orta noktasına yerleştir. B−T'nin kareler toplamıyla ağırlıklandırılmış konum merkezi E, T'ninki S olsun. Konumları harita merkezine göre şerit biriminde ölç. Alanın toplam enerjisi giriş enerjisinin 1e−24 katını aşmıyorsa merkezi sıfır kabul et. Yeni 12 sayı E−S. İki eksen, 1 ve 2 indis farkı, 001'in üç sınırı. Test girdisinin oda veya tür etiketi yok.

**Karşılaştırma.** Ortak 28'e ek olarak E+S, E tek başına, S tek başına, E−S için konumları karıştırma ve 003'ün toplam gücü. Karıştırmada her aralık için aynı permütasyonu iki alana, iki eksene ve tüm basınçlara uygula. 32 sabit çekilişin puan ortalamasını kullan. Ayrıca 001, V3 bölgesel 28, ham harita, 32 sabit rastgele 40 izdüşümü ve yalnız kayma 12.

**Öngörü.** Altı aday açıkken HAR ve WISDM testlerinde doğru kaynak oranı E−S ile 003, E+S ve karışık konumun her birini ortalamada ve en az dört bölmede geçmeli. 003'e göre bu iki oda arasındaki karşılıklı hata oranı ortalamada azalmalı. Yalnız başka türlere kaçmak başarı sayılmaz. Bu koşullardan biri eksikse mekanizmayı desteklenmemiş say. Sürdürmek için ayrıca genel altı oda doğruluğu 001'den düşük olmamalı ve aşağıdaki ek hareket testinde 003'e göre ortalama fark pozitif olmalı. Diğer kontrollerden kazanan seçme.

**Düzen.** V3 sıra ve bölmeleri, 101–105, 240 referans, 80 kalibrasyon, 80 test / oda. Yalnız referanslardan merkez ve ortak eksen saçılımı. Harita için doğrudan Öklid uzaklığı. Askı yalnız kalibrasyon marjının 10. yüzdeliği, ana sonuçlar askıdan önce. Aynı testlerin tekrar kullanılması sınırlama. Makro F1, ilk üç oda kaybı, tohum farkları ve hata yönleri raporlanacak.

**Ek sınama.** Her bölmenin hareket test kişilerinden, bu dalın beş özgün bölmesinde hiçbir rolde kullanılmamış 10 pencere / etkinlik / kaynak seç. HAR'da eski ve ek pencerelerin doğrudan komşularını da çıkar. Aday yetersizse her iki kaynakta o etkinliğin ortak sayısıyla yetin ve bildir. Merkezler ve eşikler değişmez. Yeni kişiler veya yeni bir koleksiyon iddiası yok. Model eğitimi, tarama ve teste göre kural seçimi yok.
