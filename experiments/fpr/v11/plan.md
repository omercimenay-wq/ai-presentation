# V11 · Ölçüm öncesi plan

21 Aralık 2026 · 08.24 İstanbul · [V10](../v10/) · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/000a0722998bda3427fa62d9b33de441301bfd68)

**Bulgu.** V10'da her bölgesel sütunun dört değerini sıralamak koşuda WISDM'i seçme oranını tam haritaya göre telefonda 51,46 ve saatte 44,73 puan düşürdü. [Satırı bütün tutmak](../v10/yan-deneyler/satir-butunlugu/) kaybı kurtarmadı. V5 aynı koşuda %30,54 ve %55,02 verdi. V5'in yedi yoklamasından bazıları frekans konumunu ve komşuluğu kullanıyorsa özgün düzen burada da avantaj sağlayabilir.

**Tek müdahale.** V5'e girmeden hemen önce, tüm odaların her 4×4 bölgesinde her sütunu bağımsız olarak küçükten büyüğe sırala. V10'un aynı sabit sıralamasını referans, kalibrasyon ve testte kullan. Tekrar normalizasyon yok. Dört bölge, yedi yoklama, 28 sayı, ölçekleme ve uzaklık kuralı değişmiyor. Her yöntem kendi dönüşümünden sonra 240 referans / oda ile merkez ve ortak standart sapma, ayrı 80 kalibrasyon / oda ile göreli marjın 10. yüzdeliğini hesaplar. Test, koşu ve saat verileri bu özetlere girmez.

**Ana karar.** Altı oda açıkken özgün koşu grubunda askı öncesi doğru WISDM yüzdesi. V10'un koyduğu ölçüte göre özgün V5 eksi sıralı V5 farkı telefonda ve saatte ayrı ayrı hem eşit ağırlıklı beş tohumun ortalamasında hem en az dörder tohumda pozitif olmalı. Eşitlik kazanım sayılmayacak. Herhangi bir koşul eksikse ortak sıra avantajı desteklenmeyecek. Sonuca göre kural seçilmeyecek.

**Sabitler ve tekrar.** V10'un 101–105 bölmeleri, ön işleme, altı oda sırası ve sekiz kontrolü aynı. V7 eski hareketleri, V8 ana koşusu, V9 ve V10 ek koşuları ile V6 aktarım testi korunacak. Yeni koşu örnekleri için önce üç eski seçimi bütün tohumlarda yineleyip kullanılan tüm indisleri dışla. V8 seçicisi, tohum + 30000, aynı test kişileri ve ana koşu kotaları. Yetersizse kişi başına iki cihazda ortak kalan sayıyı al. Bu, yeni pencerelerde tekrardır. Kişiler ve koleksiyon değişmiyor.

**İkincil ölçümler.** Kişi başına eşit ağırlıklı fark, karışmalar, makro F1, askı ve kabul, ilk üç oda, WISDM eklenmeden önceki seçim ve bellek. Tanı için kararlar verildikten sonra HAR'a uzaklığın karesinden WISDM'e uzaklığın karesini çıkar. Yedi yoklamanın her biri için bu farkın dört bölgedeki payını topla. Pozitif değer WISDM yönünü gösterir. Sıkıştırma, tepe bastırma ve medyan sapması yalnız değerlerle belirlendiğinden sabit kalmalı. Komşuluk, yayılım, bağlantı ve düşey merkez değişebilir. Bu döküm karar kuralını etkilemez. Eğitim, parametre taraması ve testten ayar seçimi yok.
