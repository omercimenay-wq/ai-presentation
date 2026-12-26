# V1.14 · Ölçüm öncesi plan

21 Aralık 2026 · 17.19 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/8593ded4d7c09e16a0dd4835397569007bee7fa1)

[V1.13](../v1.13/) dört düşey enerji merkezini (P7) çıkarınca V1.5'e göre saat koşusunda WISDM → HAR hatası 155'ten 112'ye indi. HAR → WISDM ise 116'dan 137'ye çıktı. Telefon doğruluğu 4,10 puan düştü. V1.5'te P7'nin kareli HAR uzaklığı eksi kareli WISDM uzaklığına katkısı saat koşusunda −0,406, telefonda +0,160 idi. Bu değişken katkıyı kaldırırken her odanın ortak ortalamaya uzaklığından gelen sabit payı korumak iki hatayı birlikte azaltabilir.

**Tek müdahale.** V1.5'in referans merkezleri ve ortak ölçekleri kalsın. Yalnız sorgunun dört P7 değerine, o ana kadar görülen tüm referansların ilgili dört ortalamasını yaz. Üç, beş ve altı oda aşamalarında sadece o aşamanın verisi geçerli. Aynı kural kalibrasyonda ve bütün testlerde. V1.14'ün her kareli uzaklığı, V1.13'ün 24 tepkiyle bulduğu kareli uzaklığa oda başına tek bir sabit eklemeye eşit olmalı. Bu özdeşliği denetle.

**Karar.** [V1.13'teki kararı](../v1.13/#karar-ve-v14) izleyerek altı oda açıkken V1.8 ana saat koşusunda, askı öncesi WISDM doğruluğu V1.5'ten yüksek ve HAR → WISDM hata oranı V1.13'ten düşük olmalı. İki koşul eşit tohum ortalamasında ve aynı en az dört tohumda birlikte sağlanırsa destek var. Eşitlik yetmez. HAR örnekleri cihaz ve tekrarlar arasında aynı, yalnız bir kez say. HAR'dan başka yanlış odalara kaymayı ayrıca izle. Telefon veya genel doğruluk gerilerse otomatik benimseme yok.

**Sabitler.** V1.13'ün 11 kontrolü, V1.3 oda sırası, 101–105, V1.5 ön işlemesi, 240 referans ve ayrı 80 kalibrasyon girdisi / oda, göreli marjın 10. yüzdeliği. Model eğitimi ve testten ayar seçimi yok. Görev, kişi ve cihaz karar kuralına girmez. Tohum başına geçişler, ortalama ve örnek standart sapması, eşit kişi ağırlığı, ilk üç oda, genel doğruluk, makro F1, askı, kabul, zor çiftler, V1.6 ek aktarımı ve bellek ölçülecek.

**İkincil tekrar.** V1.8 seçicisiyle V1.13'e kadar altı koşu çekilişinin tüm indislerini dışla. Tohum + 60000 ve ana koşu kotalarıyla her kişinin iki cihazda kalan ortak sayısını kullan. Aynı kişiler ve koleksiyon nedeniyle bağımsız genelleme kanıtı sayma. Ters yöndeki HAR ölçümü bu grupta tekrarlanmış olacak.
