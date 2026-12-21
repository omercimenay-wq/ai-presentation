# FPR · Serbest araştırma

Bu dizin `fpr-lab` dalında, [ana FPR serisinden](https://github.com/omercimenay-wq/ai-presentation/tree/main/experiments/fpr) bağımsız ilerliyor. Her numara ayrı bir soruyu temsil ediyor. Olumsuz bulgular da burada kalıyor.

**Ortak hipotez** — Bir girdinin sabit müdahalelere verdiği tepkiler, hangi görevden geldiğine dair bilgi taşıyabilir. Hiçbir model eğitmeden ve testte doğru odayı söylemeden bu bilginin sınırlarını ölçüyoruz. Her deney kendi kontrolünü, çalıştırma komutunu, sayısal sonuçlarını ve yorumunu içeriyor.

| İstanbul tarihi | Deney | Ana bulgu |
|---|---|---|
| 20 Aralık 2026 | [001 · İki darbenin sırası önemli mi?](001-darbe-sirasi/) | Altı kaynakta %64,08. Bağımsız yön kontrolüne göre +5,96 puan. V3 karşısındaki +0,67 puan beş bölmenin ikisinde tersine döndü. |
| 20 Aralık 2026 | [002 · İki denge kuralı ters yönü gösterirse](002-ters-denge/) | Aynı yerde ters tepkiler %57,92, bağımsız eşleştirme %61,00. 001'de ilk üç odanın kaybını ağırlıkla yeni rakipler açıkladı. |
| 20 Aralık 2026 | [003 · İki şeridi birlikte susturunca ne değişiyor?](003-cift-susturma/) | Ek yankıyla doğruluk %64,08'den %63,25'e indi. 001'de ölçek sabitken kaybedilen 300 kararın 268'i aynı türden yeni odaya gitti. |
| 21 Aralık 2026 | [004 · Ek yankı hangi tarafa kayıyor?](004-yanki-kaymasi/) | Hareket kaynağı doğruluğu 003'e göre %51,25'ten %55,63'e çıktı. Ek 300 pencerede +3,00 puan. V3 bölgesel profili harekette önde kaldı. |
| 21 Aralık 2026 | [005 · Aynı yankıyı daha az darbeyle okuyabilir miyiz?](005-kodlu-seritler/) | 129 yerine 39 hesapla 004'ün %64,92 doğruluğu ve 8.300 seçimin tümü korundu. Tek girdide profil çıkarma ortalama 2,95 kat hızlandı. İki adımlı yayılımda eşitlik bozuldu. |
| 21 Aralık 2026 | [006 · Işığı ortada dağıtınca ne değişiyor?](006-isik-gecisi/) | Ses kaynağı doğruluğu 005'e göre %49,88'den %52,88'e çıktı. Kanalları karıştıran kontrol %53,61 verdi. Doğru hizalamanın katkısı gösterilemedi. |
| 21 Aralık 2026 | [007 · Bağlantılar değişince yankılar birlikte mi oynuyor?](007-baglanti-dalgalanmasi/) | Yeni 400 seste ortak bağlantı %52,50, bağımsız kontrol %51,00, 006 hizalı %53,00. Beş bölmenin üçünde kazanım, ikisinde eşitlik. |
| 21 Aralık 2026 | [008 · Kırılgan geçitler yan yana mı?](008-kirilgan-gecit/) | 2.000 yeni görüntüde komşu hasar %89,80, sırasız kontrol %89,70, 007 ortak %91,05. Dokuz düzeltme ve yedi kayıp. Komşuluk ölçütü karşılanmadı. |
| 21 Aralık 2026 | [009 · Tek geçit tesadüfen de oluşur mu?](009-tek-gecit/) | 2.000 yeni görüntüde beklenen hasarı çıkarınca %91,25 → %91,10. Temel 28 tepkiye beklenen hasarı ekleyen kontrol %92,25 verdi. |
| 21 Aralık 2026 | [010 · Parlak noktalar kat değiştirebilir mi?](010-katlar-arasi/) | 2.000 yeni görüntüde satır içi %91,30, pencere içi %90,50, tüm harita %88,25. Satır yöntemi iki kontrolü birlikte 3/5 bölmede geçti. |
