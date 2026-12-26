# V1.5 · Ölçüm öncesi plan

20 Aralık 2026 · 18.10 İstanbul

**Dayanak.** V1.4'te çevre doğruluğu %26,75'ten %21,25'e indi, konuşmaya gidiş %37,25'ten %42'ye çıktı. 85 doğru kararın 34'ü tamamen boş orta haritalardandı. V1.4 yan deneyinde bu 34 örneğin hepsi çevre odasına gitti. Boşluk kaynağa özgü bir ipucu sağlıyor olabilir. Aynı zamanda oda merkezini bozup dolu örnekleri uzaklaştırabilir.

**Tek müdahale.** V1.4'ün ortadaki 128 ms haritası tamamen sıfır ise aynı kaydın en enerjik 128 ms haritasına dön. İki ses odasına, referansa, kalibrasyona ve sınamaya aynı kuralı uygula. Yaklaşık sessizlik eşiği yok. V1.3 tepe, V1.4 orta ve V1.5 koşullu kesit arasında başka değişiklik yapma. V1.3'ün altı odası, sırası, 101–105 tohumları, 240/80/80 ayrımı, 8×8 harita, bölgesel 28 tepki, uzaklık ve askı kuralı aynı kalsın. Harita 64, küresel FPR 7 ve 32 sabit rastgele izdüşümün ortalaması kontrol olsun.

**Birincil karar.** V1.4 planını koru. Altı oda açıkken özgün ESC-10 doğruluğunda V1.4'e göre hem ortalamada hem en az dört bölmede yükseliş ve çevre → konuşma payında ortalama düşüş bekleniyor. Aksi halde bu öngörü desteklenmeyecek. Boş ve dolu grupları ayrı raporla. V1.3'ü bırakmak için çevre, konuşma ve makro F1'de V1.3 karşısında da kayıp olmamalı.

**Genelleme kontrolü.** Kuralları değiştirmeden altı odada ikinci bir sınama yap. Her tohum için 80'er ek örnek. Önceki beş bölmenin referans, kalibrasyon ve sınama indekslerini hariç tut. Resmî test havuzlarını ve aynı bölmenin kişi ayrımlarını koru. HAR'da önceki seçimin komşu pencerelerini de çıkar. ESC-10 yerine ESC-50'nin kalan 40 sınıfından kat başına sınıf başına iki ayrı kayıt seç. ESC-10 ile ortak kaynak dosyalarını çıkar. Yeni grubu kalibrasyona veya seçime katma. Aynı tür içerisindeki iki aday ve altı aday birlikteyken başarıyı ayır. Bu ölçüm yeni veri kümelerine aktarım iddiası taşımıyor. Aktarım grubundaki sonuç birincil ölçütün yerini almayacak.

**Ölçüm başlamadan veri kontrolünde yapılan düzeltme.** İlk hazırlıkta 200 sınıf-kat çiftinin üçünde tek özgün kaynak kaydı bulundu (kapı gıcırtısı, havai fişek, çamaşır makinesi). Kod puanlama başlamadan durdu. Aynı kaydı iki kez kullanmamak için önce her katın kendi kaydını ayırıp sadece bu üç eksiği aynı sınıfın diğer katlarındaki kullanılmamış kaynaklardan tamamlıyoruz. Bu 40 sınıfın hiçbir kaydı referans veya kalibrasyona girmiyor. Özgün ESC-10 katları değişmiyor.
