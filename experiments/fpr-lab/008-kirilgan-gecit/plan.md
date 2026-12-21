# 008 · Ölçüm öncesi plan

21 Aralık 2026 · 12.02 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/b72dcd2c91b83cb49fa7bcb14bd519f0d51c5670)

[007](../007-baglanti-dalgalanmasi/results.csv) seslerde tutarlı fayda göstermedi. Bu kez görüntülere geçiyoruz. Altı oda açıkken 007 ortak, eski 800 görüntünün 729'unu doğru yönlendirdi. Bu yüksek çıta nedeniyle ana ölçümü ayrı görüntülerde yapacağız.

**Öngörü.** İnce bir yazı çizgisinde birbirine komşu kesitler tek noktadan kopabilir. Geniş kumaş yüzeyinde yedek geçitler olabilir. Kuzushiji'de ortalama komşu hasar çarpımının parlak yollarda Fashion'dan büyük olmasını bekliyoruz. Bunu 6 parlak tepkinin eşit ortalamasında kontrol edeceğiz. Kaynak seçimi için iki kutbu da sabit tutacağız.

**Sabit müdahale.** Her 8×8 haritada iki eksende, x ve 1−x için 4, 6, 8 katmanlı tüm kayan pencereler. Her adımda düz veya bir hücre çapraz ilerle. Yol gücü en zayıf hücresi, geçiş gücü en güçlü yolun değeri. Bir katmanda tek hücre kapatmanın yol açabildiği en büyük geçiş kaybını bul. Her kapatmadan sonra haritayı geri yükle. Ardışık katmanların kayıplarını çarp, komşu çiftler ve pencereler içinde ortala. Bu 12 tepkiyi 001'in 28 sayısına ekle.

**Kontrol.** Aynı kayıpları her pencere içinde tüm olası sıralamalarda okuyup komşu çarpımının kesin beklentisini al. Yalnız sıra bilgisi silinir. İki profili tek başına da ölç. Ayrıca ortalama kayıp ve kapatma öncesi geçiş gücü eklenmiş 40 sayıyı, 007'nin ortak ve bağımsız yöntemlerini, 006 hizalı, 001, bölgesel, ham harita ve 32 sabit rastgele izdüşüm ortalamasını aynı koşullarda çalıştır.

**Ana ölçüt.** Beş bölmedeki eski tüm görüntü indislerini ve aynı 8×8 haritaları dışla. Her iki resmî test havuzundan tohum başına sınıf başına 20, toplam 2.000 tekrarsız görüntü seç (üreteç 81000 + 10 × tohum + oda). Altı oda açıkken askı öncesi kaynak doğruluğunu ölç. Komşu 40, sırasız 40'ı eşit ağırlıklı ortalamada ve en az dört tohumda kesin geçerse komşuluk desteklenir. Aksi halde desteklenmez. Yöntemi ileri taşımak için ayrıca yeni görüntülerde 007 ortak, geçiş ve ortalama kaybı ortalamada geçmeli ve eski altı oda doğruluğu 007 ortaktan düşük olmamalı. Parlak yol yorumunu ayrı değerlendir. Sonuçtan ayar seçme yok.

**Sabitler.** 007 ile aynı hazırlık, 101–105, 240/80/80, oda sırası, merkez uzaklığı ve askı. Eski ilk üç oda, makro F1, karışmalar, eşleşmiş karar değişimleri, tohumlar arası örnek standart sapması ve bellek raporlanacak. Tek CPU iş parçacığı, yalnız referansta bir ısınma ve beş süre ölçümü. Küçük haritalarda açıkça kapatarak ve tüm sıralamaları sayarak doğrula. Model eğitimi ve testte görev etiketi yok.
