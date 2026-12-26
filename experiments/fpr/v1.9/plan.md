# V1.9 · Ölçüm öncesi plan

21 Aralık 2026 · 02.19 İstanbul (UTC+3) · [V1.8](../v1.8/) · Dal başı `1ecb516`

**Bulgu ve beklenti.** V1.8'de altı oda açıkken koşunun WISDM'e gidişi telefonda doğrudan harita ile %67,68, V1.5 ile %30,54 idi. Saatte %67,75 ve %55,02 idi. Harita her iki cihazda beş bölmede de öndeydi. Aynı bölge içinde enerjinin hangi frekans satırına düştüğü kaynak ayrımına yardım ediyor olabilir.

**Tek müdahale.** Yalnız doğrudan harita kontrolünde, tepe normalizasyonundan sonra, dört 4×4 bölgenin her sütununu kendi dört hücresinin ortalamasıyla doldur. Tüm odaların referans, kalibrasyon ve test girdilerinde aynı işlem. Tekrar normalizasyon yok. Her sütunun bölgesel toplamı ve zaman sırası sabit. Harita 64 boyutlu, ölçeklemesiz Öklid uzaklığı ve en yakın oda ortalaması aynı. İşlem hem konumu hem sütun içi değişkenliği siliyor. Böylece konumun tek başına nedensel etkisi ayrışmayabilir.

**Karar.** V1.8'in koşu pencerelerinde askı öncesi doğru WISDM seçimi birincil ölçüt. Tam harita eksi ortalamalı harita her cihazda ayrı ayrı beş tohumun eşit ortalamasında pozitif ve en az dört tohumda kesin pozitif olmalı. Bir koşul bile eksikse iki cihaz için ortak açıklama desteklenmez. Kazanan yöntem seçilmeyecek. V1.5 değişmeyecek.

**Sabitler.** 101–105, V1.8 kişi ve pencere eşleşmeleri, oda sırası, 240 referans ve 80 ayrı kalibrasyon / oda, 8×8 dönüşümler ve V1.5 ses kesiti aynı. Yalnız kalibrasyon marjlarının 10. yüzdeliği ile askı. Altı V1.8 kuralı yeniden hesaplanacak. Eğitim, tarama ve testten kural seçimi yok.

**İkincil denetimler.** Doğru karardan yanlışa ve tersine geçişler, HAR ile iki yönde karışma, diğer odalardan yanlış WISDM seçimi, altı oda doğruluğu, makro F1, askı ve kabul, ilk üç oda etkisi, tohumlar arası örnek sapması. V1.7'nin önceki etkinliklerini de koru. Ek sınamada beş V1.8 bölmesinde seçilmiş tüm koşu pencerelerini iki cihazda da dışla. Aynı test kişileri için V1.8 koşu kotalarını V1.8'in seçim fonksiyonuyla (tohum + 10000) tekrarsız doldur. Yetersizse iki cihazda kişi başına ortak sayıyı kullan. Bu grup ana ölçütü değiştirmeyecek. Pencere yeniliği, kişi veya koleksiyon yeniliği sağlamaz.
