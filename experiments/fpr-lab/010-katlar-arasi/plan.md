# 010 · Ölçüm öncesi plan

21 Aralık 2026 · 18.00 İstanbul · [Başlangıç](https://github.com/omercimenay-wq/ai-presentation/commit/4d9c10b18c0d7e9c2f467c49245dffee7b507f3e)

009'da 28 + satır içi karıştırma beklentisi %92,25, yalnız 28 tepki %89,00 verdi. Çıkarma adayına karşı kazanç, görüntülerin ses veya hareket odalarına gitmesinin 129'dan 66'ya inmesiyle geldi. Birkaç dolu kat arasındaki boş bir kat tüm dik geçitleri kesebilir. Toplam doluluk bunu göstermiyor. Bu nedenle her katın parlaklıklarını korumanın yararlı olacağını öngörüyoruz.

## Tek müdahale

Tek geçidi kapatma kaybını bütün izinli yerleşimler üzerinden ortala. Sadece hangi hücreler arasında takas yapılabildiğini değiştir.

- S, 009'un satır içi takası. Her kat kendi değerlerini korur.
- P, her pencerenin değerlerini kendi içinde karıştırır. Kat sınırlarını kaldırır.
- G, 64 hücreyi birlikte karıştırıp aynı pencereleri okur. Pencere sınırlarını da kaldırır.

İki yönde, iki kutupta ve 4, 6, 8 uzunlukta 12 kanal, ilk 28 tepki ve karar kuralı ortak. Karıştırma beklentisi tam hesaplanacak. G'de yönler eşdeğer. Yönleri bir kez sayan 34 boyutlu sürüm, haritanın 12 eşit aralıklı orta yüzdeliği + 28, tek başına 12 kanal ve 009'un önceki yöntemleri kontrol. Yüzdelikler (i+0,5)/12, i=0,…,11. Deney sonrası seçim yok.

## Karar

Altı oda açıkken yeni görüntülerde askıdan önce kaynak doğruluğu. Birincil fark S−G, kat etkisi için S−P. S her ikisini de ortalamada ve aynı en az dört tohumda kesin geçerse satır hipotezi desteklenir. Aksi halde yetersiz. P−G, tür dışına kaçış, iki görüntünün karışması ve her iki yöndeki düzeltmeler açıklayıcı. S'yi sürdürmek için ayrıca 28 tepkiyi ve yüzdelik kontrolünü yeni grupta ortalamada geçmesini, eski altı odada 28 tepkiden geri kalmamasını istiyoruz. Başarısızlık eşdeğerlik kanıtı sayılmayacak.

## Sabitler

009'un altı kaynağı, tohumlar 101–105, her odada 240 referans, ayrı 80 kalibrasyon, önceki 80 test. Yeni grupta resmî testten sınıf ve tohum başına 20 giysi ve 20 yazı seç. Önceki beş bölmenin kullanılan görüntülerini, 008 ve 009 eklerini ve eşit haritaları dışla. Seçim tohumu 101000 + 10 × tohum + oda. Testte ayar seçme, model eğitimi, görev etiketli karar yok. Tohumlar arası örnek standart sapması, ilk üç odadaki değişim, askı, kabul, makro F1, hata geçişleri ve maliyet raporlanacak.
