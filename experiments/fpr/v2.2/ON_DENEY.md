# Aday sayısı ve ortak gövdenin değişimi

[Ön deney kodu](gelen/on_deney.py) · [Gönderilen sonuç](gelen/on_deney_cikti.txt) · [Yerel tekrar](tekrar/on_deney.txt)

Bir görev eklendiğinde daha önce doğru seçtiğimiz bir uzmanı neden kaçırırız? Yeni bir aday daha yakın bir eşleşme verebilir. Ortak ağ değiştiği için aynı girdinin yeni aktivasyonları eski saklanmış özetlerle de uyuşmayabilir. Bu iki etkiyi ayırmak için kod bir dizi karşılaştırma kuruyor.

## Deney düzeni

Ortak gövde 64 girdiyi 128 ve 64 birimlik iki ReLU katmanından geçiriyor. Her görevin ayrı sınıflandırma başlığı var. Ağ her görevde 12 tur eğitiliyor. Görev bitince gövdenin bir kopyası, aktivasyon ortalaması ve merkezlenmiş veri matrisinin ilk sekiz sağ tekil vektörü tutuluyor. Yönlendirme için ya en yakın ortalamayı ya da sekiz boyutlu alt uzaya en küçük artık uzaklığı veren görevi seçiyoruz.

Aynı veri kaynağından 10, farklı kaynaklardan 10 adet beş görevlik dizi var. Her birini üç başlangıçla tekrar ettik. Her dizide ilk dört görev için görevin eklendiği an ile son an karşılaştırılıyor. Beşinci görevin ardından yeni aday gelmediği için bu görev ortalamaya girmiyor. İlk görevin ilk ölçümünde tek aday bulunduğu için doğru yönlendirme zorunlu olarak %100.

## Dört karşılaştırma

| Kod | Görüntüyü işleyen gövde | Aday görevlerin kayıtları |
|---|---|---|
| A | İlgili görev eklendiği andaki gövde | O ana kadar eklenen görevlerin kendi dönemlerinde saklanan özetleri |
| B | Aynı eski gövde | A’ya ek olarak gelecekteki görevlerin bu eski gövdeyle hesaplanan özetleri |
| C | Son gövde | A’daki kayıtlar |
| D | Son gövde | Bütün görevlerin kendi dönemlerinde saklanan özetleri |

Kod, aday sayısının payını [(A−B) + (C−D)] / 2, gövde değişiminin payını [(A−C) + (B−D)] / 2 olarak tanımlıyor. İkisinin toplamı cebir gereği A−D eder. Etkileşimi eşit bölmek bir analiz tercihidir. B ve D arasında yeni adayların özetlerini üreten gövde de değiştiğinden ikinci pay saf bir nedensel kayma ölçümü sayılamaz.

E, geçmişin bütün eğitim verilerine dönülüp özetler son gövdeyle yeniden hesaplansaydı elde edilecek sonuçtur. B gelecekteki girdileri, E geçmişteki ham veriyi kullanır. Bu iki hesap yalnızca tanı amaçlıdır.

## Gönderilen bulgular

İlk, son ve yenileme sütunları doğru yönlendirme yüzdesidir. İki pay yüzde puandır. Ondalığa yuvarlama küçük fark yaratabilir.

| Dizi | Kural | İlk | Son | Aday sayısı payı | Gövde değişimi payı | Yenileme (E) |
|---|---|---:|---:|---:|---:|---:|
| Aynı kaynak | Ortalama | 74,6 | 25,6 | 46,7 | 2,3 | 36,2 |
| Aynı kaynak | Alt uzay | 96,4 | 31,9 | 37,8 | 26,7 | 75,7 |
| Farklı kaynak | Ortalama | 84,8 | 22,2 | 45,1 | 17,5 | 50,4 |
| Farklı kaynak | Alt uzay | 99,3 | 14,6 | 37,3 | 47,4 | 92,8 |

Farklı kaynaklı alt uzay kuralında 10 dizinin 8’inde gövde değişimine atanan pay daha büyük. Aynı kaynaklı dizilerde bu sayı 0. Kayıtların hangi gövdeyle üretildiği önemli görünüyor. %92,8 eski veriye tam erişim isteyen tanısal sonucun değeridir.

## Yorum sınırı

- Veri kaynağı, benzerlik için kaba bir varsayım. İki görevin aynı kaynaktan gelmesi görsel benzerliği garanti etmez.
- V2.1 ölçekleme düzenindeki 50 görevin 34’ü tek sınıflı. KMNIST’te 10, EMNIST’te 24 tane var. Tek çıkışlı softmax her zaman 1 verir. Çapraz entropi ve gövdeye giden gradyan sıfırdır. Aynı kaynaklı dizilerin ikisinde beş görevin tamamı bu durumda. Sabit dizi örneklemesinde 100 görev konumundan 38’i tek sınıflı. Her konum üç tohumda tekrar ediliyor.
- Ortak gövde güncelleniyor, geçmiş gövde kopyaları ve ham veriler tutuluyor. Bu, sabit bellekli katı parametre izolasyonu deneyi değildir. Uzmanların sınıflandırma doğruluğundaki unutmayı ölçmüyor.
- Daha temiz bir takip deneyinde bütün başlıkların en az iki sınıfı olmalı. Sabit ve güncellenen gövde aynı görev dizilerini görmeli. Aday sayısı ile gövde sürümü ayrı ayrı değiştirilmeli.

İlgili çalışmalar arasında [görevler arası karışma ve unutma](https://arxiv.org/abs/2107.12308) ile [yönlendirme kayması üzerine ön baskı](https://arxiv.org/abs/2611.22429) bulunuyor. Buradaki iki pay, gönderilen betiğin kendi tanımlarıdır.
