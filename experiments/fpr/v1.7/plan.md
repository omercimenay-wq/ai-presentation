# V1.7 · Önceden belirlenen sınama

20 Aralık 2026 · 20.20 İstanbul

**Dayanak.** V1.6'da bölge farkları ses çiftini 1,69 puan iyileştirdi ama hareket çiftini 3,81 puan geriletti. İki çift ortalaması V1.5'te %63,97 iken V1.6'da %62,91 oldu. Ölçekleme kapanınca uzaklıklar 1,78 × 10⁻¹⁵ içinde aynıydı. V1.6 dönüşümünü taşımıyoruz. V1.5'te toplam saçılım odayı ayıran merkez farkını da içerdiği için yararlı bir eksenin katkısını bastırıyor olabilir.

**Tek değişiklik.** V1.5'in aynı 28 tepkisi ve merkezleriyle, her eksende her referansın kendi oda ortalamasına göre kareli sapmalarını topla. Görülen örnek sayısına bölüp karekök al. Bütün odalar için aynı ölçeği kullan. V1.5'teki gibi sapma 1e-12 veya altındaysa bölen 1. Özetler her adımda yalnız o ana kadar görülen referanslardan gelecek.

**Sabitler.** 101–105 tohumları, altı kaynak ve sırası, V1.5 koşullu 128 ms kesiti, 8×8 harita, 240 referans, 80 ayrı kalibrasyon, V1.6'nın üç sınama grubu, en yakın oda ortalaması ve askı kuralı aynı. V1.5 ana kontrol. V1.6, ölçeklemesiz V1.5, doğrudan harita ve küresel yedi tepki de aynı örneklerle yeniden ölçülecek. Eğitim veya ayar taraması yok.

**Öngörü ve karar.** Ses ve hareket kaynaklarını kendi türleri içinde ayırma doğruluklarının ikisi de artmalı. V1.6'daki gibi özgün ve ek gruplara tohum başına eşit ağırlık ver. İki çiftin eşit ortalaması V1.5'e karşı en az dört tohumda yükselmeli, altı odada ortalama makro F1 düşmemeli. Herhangi bir koşul sağlanmazsa V1.7'yi benimseme. Çift ölçümleri yalnız tanıdır, ana karar altı aday arasında verilir.

**İkincil kontroller.** V1.6'nın 300 örneğini artık tekrar kullanılan küçük kontrol say. Yeni cihaz sınaması için yalnız WISDM'in daha önce kullanılmayan saat ivmeölçerini aç. Her bölmede özgün WISDM telefon testindeki kişi ve hareket sayılarını eşleştir. Saat kaydı yetersizse iki tarafta da o kişi ve hareket için ortak sayı kadar örnek al. Saat örneğini ikinci kez seçme. Telefonla aynı hazırlığı kullan, saatten özet veya eşik çıkarma. Altı aday içinde WISDM'e ve iki hareket odasından herhangi birine gidişi ayrı raporla. Eşleşme aynı zaman anını gerektirmez. Bu yeni cihaz kontrolü, birincil kararı değiştirmez.
