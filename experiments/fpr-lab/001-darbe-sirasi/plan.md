# 001 · Ölçüm öncesi plan

**Soru.** Aynı iki yöndeki darbenin sırasını değiştirince ortaya çıkan tepki farkı, tek tek yönlere verilen tepkilerin farkına göre daha iyi oda seçtirir mi?

**Öngörü.** Komşular arasındaki aktarımın bir üst sınırı varsa, yatay darbe bazı komşuların düşey darbeye tepkisini değiştirebilir. Ters sırada aynı sınırlar farklı yerlerde devreye girebilir. Bunun bıraktığı yerel farkların kaynakları ayıracağını öngörüyorum.

**Ana ölçüt.** V3'teki sıra, altı gerçek veri kaynağı ve 101–105 bölmeleri kullanılacak. Altıncı adımda, askı öncesi oda doğruluğu ölçülecek. Sıra farkı eklenmiş 28 bileşenli profil hem aynı boyutlu bağımsız yön kontrolünü hem de 16 bileşenli ortak tepkiyi ortalamada ve her birine karşı en az dört bölmede geçerse öngörü desteklenecek. Bu bir keşif ölçütüdür. İstatistiksel anlamlılık eşiği değildir.

**Sabit seçimler.** Girdi V3'ün 8×8 haritası. Yatay ve düşey birer adım, komşu farkının dörtte biri kadar aktarım, aktarımdan önce 1/16, 1/8 ve 1/4 sınırları. Dört bölge, ortak ölçek olarak girişin Öklid normu. Özetler ardışık olarak güncellenecek. Parametre taraması ve ek eğitim yapılmayacak.

**Kontroller.** Sınır aktif değilken iki sıra sayısal hassasiyet içinde aynı sonucu vermeli. Tek başına sıra farkını, ortak tepkiyi, aynı bütçeyle tekil yön farkını, ortak harita merkezini, V3 bölgesel profilini ve 32 sabit rastgele izdüşümün sonuçlarını da kaydet. Tür, makro-F1, askı, eski odalardaki değişim ve karışma matrisi ikincil ölçütlerdir.
