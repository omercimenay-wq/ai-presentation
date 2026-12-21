# V13 · Ölçüm öncesi plan

21 Aralık 2026 · 14.25 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/225e5886300dc5d1f26172a2556f6ad6003cd26c)

[V12](../v12/) koşuda saati %55,02'den %66,66'ya çıkardı, telefonu %30,54'ten %26,23'e indirdi. Saatte 43 ek doğruya karşılık ilk beş odada 38 doğru kayboldu. V5'te P7 enerjinin düşey konumunu, V12'de sütun içindeki eşitsizliğini ölçüyor. Kazanç, yanıltıcı konum bilgisinin silinmesinden veya yeni ölçümden gelebilir.

**Tek değişiklik.** Dört P7'yi bütün kaynaklarda, bütün aşamalarda kaldır. V5 ve V12'nin aynı olan 24 tepkisini koru. Eski P7'yi çıkarmanın payı V13 eksi V5, eşitsizlik bilgisini eklemenin payı V12 eksi V13. Bu farkların toplamı V12 eksi V5 olmalı. Aynı örneklerde karar geçişlerini ve HAR ile WISDM arasındaki kareli uzaklık farkını da denetle.

**Öngörü ve karar.** Yeni ölçümün saat koşusunda ek yarar sağlamasını bekliyoruz. [Önceki karar](../v12/#yorum-ve-v13) uyarınca ana sınama V8 koşusunda altı oda açıkken askı öncesi WISDM doğruluğu. V12 eksi V13 farkı eşit ağırlıklı tohum ortalamasında ve en az dört tohumda kesin pozitif olmalı. Değilse ek katkı desteklenmez. Eşitlik galibiyet sayılmaz. Telefonda daha zayıf sonuç bekliyoruz. Ters yöndeki HAR hataları, diğer odalar ve aktarım kötüleşirse yerel artışı genel iyileşme sayma.

**Sabitler.** V12'nin on yöntemi, 101–105, oda sırası, ön işleme, kişiler, cihaz başına eşleştirilmiş sayılar, 240 referans ve ayrı 80 kalibrasyon / oda korunacak. Karar ortak eksen ölçeğiyle en yakın merkez, askı göreli marjın 10. yüzdeliği. Testten karar veya ayar seçimi ve model eğitimi yok. Cihaz ve kişi karara girmez. Genel doğruluk, makro F1, askı, kabul, ilk üç oda, karışmalar, V6 aktarımı, kişi ağırlıklı fark, örnek standart sapması ve bellek raporlanacak.

**İkincil tekrar.** V12'nin beş koşu çekilişinde tüm tohumlarda kullanılan pencere indislerini dışla. V8 seçicisi, tohum + 50000 ve ana koşu kotasıyla her kişide iki cihazın kalan ortak sayısını al. Yeni pencereler aynı koleksiyondan ve kişiler örtüşüyor. Bu sınama ana kararı değiştirmeyecek.
