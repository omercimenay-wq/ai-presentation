# V1.12 · Ölçüm öncesi plan

21 Aralık 2026 · 11.33 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/d0d969ed94b0fb4dce18e248090dd2825abd9ebd)

[V1.11](../v1.11/) sıralaması koşuda WISDM seçimini saatte %55,02'den %68,78'e çıkardı. Telefon %30,54'ten %29,26'ya indi. HAR ve WISDM kareli uzaklık farkına P7'nin katkısı saatte −0,406 → +0,072, telefonda +0,160 → −0,072 oldu. [Ölçek sabitken](../v1.11/yan-deneyler/sabit-olcek/) saatte %70,60 görüldü. Tam sıralama ilk beş odada 47 doğru kaybettirdi. Kazanç ile kaybı aynı yoklamanın üretip üretmediği açık.

**Neden ve tek değişiklik.** Güçlü frekansın yeri cihaza duyarlı olabilir. Her 4×4 bölgede her sütunu kendi içinde küçükten büyüğe dizince P7 artık yüksekliğin hangi satırda olduğunu değil, sütun enerjisinin satırlara ne kadar eşitsiz dağıldığını ölçer. V1.5'in yalnız dört P7 değerini bu yolla hesapla. Kalan 24 değeri özgün haritadan al. Bu değişikliği bütün odalara, referanslara, kalibrasyona ve testlere aynen uygula.

**Öngörü.** [V1.11'in kararı](../v1.11/#yorum-ve-v12-kararı) uyarınca altı oda açıkken ana koşu grubunda, askı öncesi saat WISDM doğruluğunda V1.12 eksi V1.5 farkı hem ortalamada hem en az dört tohumda pozitif olmalı. Eşitlik artış sayılmaz. Aksi durumda P7'nin tek başına aynı yönde etki yarattığı desteklenmeyecek. Bu sınama V1.11'e üstünlük veya P7'nin zorunluluğunu göstermez. Telefonda daha zayıf etki bekliyoruz. Hiçbir sonuçtan ayar seçilmeyecek.

**Sabitler ve kontroller.** V1.11'in dokuz yöntemi, V1.3 oda sırası ve 101–105 bölmeleri korunacak. V1.5 gibi 240 referans / oda ile merkez ve ortak standart sapma, ayrı 80 kalibrasyon / oda ile göreli marjın 10. yüzdeliği. Kişi, etkinlik, cihaz ve test etiketleri karara girmeyecek. Model eğitimi yok. İlk üç oda, altı oda doğruluğu, makro F1, askı ve kabul, kaynak karışmaları, V1.11 ile ortak düzeltmeler, kişi ağırlıklı fark, maliyet ve V1.6 ek aktarımı raporlanacak. Farklara eşit tohum ağırlığı ve örnek standart sapması kullanılacak.

**Tekrar.** Ana takım V1.8 koşusu. Dört eski çekilişin bütün tohumlardaki indislerini dışladıktan sonra aynı seçiciyle tohum + 40000 ve ana koşu kotalarını kullan. Her kişide iki cihazın kalan ortak sayısıyla sınırla. Ayrı pencereler kullanılan bu tekrar aynı kişi ve koleksiyona bağlı. Ana ölçüt değişmeyecek. Telefon, ilk üç oda ve aktarımda gerileme varsa yöntemi otomatik olarak benimseme.
