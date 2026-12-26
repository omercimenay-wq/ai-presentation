# V1.6 · Ölçümden önce

20 Aralık 2026 · 18.17 İstanbul

**Dayanak.** V1.5 ek grubunda veri türü %89,38, doğru oda %64,54. Yalnız aynı türdeki iki adayı karşılaştırınca ses %65,38 ve hareket %62,38. İki değer de doğrudan haritadan düşük. Dört bölge birlikte yükselip alçalıyorsa ayrı ayrı ölçekleme ortak değişimi fazla ağırlıklandırabilir.

**Tek değişiklik.** V1.5'in koşullu kesiti, altı oda, aynı sıra, 101–105 tohumları, bölmeler, 240 referans, 80 kalibrasyon, yedi sabit yoklama ve mesafe kuralı sabit. Her yoklamanın dört bölgesini ortak düzey, sağ-sol, üst-alt ve çapraz fark veren 4×4 ortonormal Haar matrisiyle dönüştür. Sonra V1.5 gibi, görülen referansların her eksendeki standart sapmasıyla ölçekle. Boyut 28 kalacak. Model veya ayar öğrenme yok.

**V1.5'te belirlenen karar.** Ana ölçüt ses ve hareket çiftlerindeki iki adaylı doğrulukların eşit ağırlıklı ortalaması. Her tohumda önce V1.5'in eşit büyüklükteki özgün ve ek gruplarını eşit ağırlıkla birleştir. V1.5'e göre bu ortalama en az dört tohumda artmalı, ses ve hareket ayrı ayrı ortalamada yükselmeli ve altı odada makro F1 düşmemeli. Biri bile sağlanmazsa V1.6'yı benimseme. İki adaya kısıtlama yalnızca tanı içindir. Gerçek yönlendirmede altı oda da açık olacak. İki grubu ayrıca raporla.

**Kontroller.** Ölçekleme kapalıyken V1.5 ve V1.6 uzaklıkları 1e-10 mutlak hata içinde aynı olmalı. Aynı boyutta önceden sabit 32 rastgele dik dönüşümün ortalamasıyla yön seçiminin katkısını, ayrıca doğrudan harita ve küresel FPR ile kaynak seçimini karşılaştır. Hiçbir çekilişi seçme.

**Yeni kontrol grubu.** Eski ve ek testler yeniden kullanılıyor. Eski indeksler, ek indeksler ve HAR komşuları hariç, sınıf ve kişi ayrımları korunduğunda HAR'da 74 çakışmayan aday kaldı. Ölçümden önce grup başına 10 örnek × 6 oda × 5 bölme belirledik. Her iki görüntü ve konuşma kaynağında sınıf başına bir, harekette 4/3/3, çevrede daha önce kullanılmayan özgün kayıtlardan 10 ayrı sınıf. Yeni grup yalnızca ek kontrol. Aynı kaynak ve bazı aynı kişiler olduğu için bağımsız veri kümesi iddiası yok.
