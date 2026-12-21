# 21 Aralık 2026 · Rakam merkezlerini yazıya uydurmak işe yarıyor mu?

**Temiz görüntülerde belirgin kazanç yok.** [Dünkü iki merkeze](../2026-12-20/) göre 2.700 görev kararının 48'i düzeldi, 47'si bozuldu. Doğru rakam sayısı değişmedi. Yapay eğimde ise hizalama işe yaradı ve en iyi sonucu tek merkezi kaydırmak verdi.

## Fikir

Dünkü yöntem her rakamın eğitim örneklerini eğime göre ikiye ayırıp iki piksel ortalamasından en yakınını seçiyordu. Arada kalan bir yazı için o yazıya benzeyen geçici bir ortalama oluşturmayı denedik.

Örneğin iki 7 grubunun satır başına yatay kayması −0,2 ve +0,2 piksel, gelen yazınınki +0,1 olsun. İki merkezi de orta satır çizgisi etrafında girdinin eğimine doğru kaydırıyoruz. İlkini %25, ikincisini %75 ağırlıkla birleştiriyoruz. Aralık dışında ağırlık en yakın uca dayanıyor, kaydırma sürüyor. Her rakama aynı işlemi yapıp görüntüye Öklid uzaklığı en küçük olan geçici merkezin uzmanını seçiyoruz. Son rakamı o uzman belirliyor. **Kaydırmasız karışım** aynı merkez ve ağırlıklarla yalnız hizalamayı devreden çıkarıyor.

## Sonuçlar

Split Digits, beş görev, 101–105 tohumları. Yüzdeler ortalama ± örnek standart sapması. Son iki sütunda aynı test görüntülerinin üst ve alt ikişer satırını ters yönlerde bir piksel kaydırdık. Her iki yönü de denedik. Taşan piksel kırpıldı. Uzmanlar da değişmiş görüntüyü gördü.

| Yöntem | Temiz görev | Temiz rakam | Yapay eğim görev | Yapay eğim rakam |
|---|---:|---:|---:|---:|
| Rakam başına tek piksel merkezi | 91,07 ± 1,20 | 90,85 ± 1,26 | 79,70 ± 1,23 | 78,04 ± 1,67 |
| Tek ReLU merkezi | 87,11 ± 1,71 | 86,89 ± 1,62 | 73,61 ± 2,37 | 72,02 ± 2,27 |
| İki kanallı aktivasyon, iki eğim | 91,15 ± 1,28 | 90,89 ± 1,29 | 78,09 ± 1,09 | 76,37 ± 0,79 |
| Dünkü iki piksel merkezi | 93,33 ± 0,65 | 93,15 ± 0,71 | 83,89 ± 0,80 | 82,04 ± 0,79 |
| Kaydırmasız karışım | 93,41 ± 0,76 | 93,22 ± 0,72 | 83,56 ± 0,75 | 81,74 ± 0,55 |
| **Hizalı karışım** | **93,37 ± 0,61** | **93,15 ± 0,65** | **90,09 ± 0,62** | **87,96 ± 0,66** |
| Tek merkezi hizalama | 91,81 ± 0,87 | 91,59 ± 0,98 | 91,52 ± 1,26 | 89,37 ± 1,34 |

**Ana hipotez desteklenmedi.** Temizde hizalı karışım tek piksel merkezine göre hem görevde hem rakamda +2,30 puan kazandı. Ancak görevde dünkü yönteme karşı +0,04 ± 0,30 puan (3/5 galibiyet), kaydırmasız karışıma karşı −0,04 ± 0,42 puan (2/5) aldı. Önceden iki karşılaştırmada da pozitif ortalama ve en az dört galibiyet şartı koyduk.

**Dayanıklılık.** Yapay eğimde hizalamanın tek başına etkisi +6,54 ± 0,53 görev puanı. Düne göre görevde +6,20, rakamda +5,93 puan. Eğim doğal yazıda rakamın kimliği hakkında ipucu taşıyabilir. Yapay kayma bu ipucunu bozunca tek merkezi düzeltmek yeterli olabilir. Bu açıklamayı ayırmak için sonraki deneyde aynı kuralları farklı yazarların doğal el yazısında sınamak gerekir.

**Maliyet.** Dünkü yöntem 20 uzaklık ve 10.240 bayt özet kullanıyor. Hizalı karışım 10 uzaklık, 20 şablon kaydırması ve 10.400 bayt gerektiriyor. Tek merkezi hizalamada 10 uzaklık, 10 kaydırma ve 5.200 bayt var. Her ikisinde girdi eğimi bir kez hesaplanıyor. Uzmanlar ve geçici diziler hariç bellek görev sayısıyla doğrusal artıyor. Uzaklık sayısı tek başına hız ölçüsü değildir.

## Tekrar ve sınırlar

Depo kökünde Python 3.12 ve CPU ile çalıştırın.

```bash
python -m pip install -r requirements.txt
python -B daily/2026-12-21/deney.py
```

[Kod](deney.py) her tohumda aynı eğitim örneklerini ve beş dondurulmuş uzmanı kullanıyor. Aktivasyonlar ilk uzmandan okunuyor. Eğitim havuzunun dörtte biri önceki düzenle aynı biçimde ayrılıp kullanılmıyor. Ek eğitim, arama, kalibrasyon veya çıkarımda görev etiketi yok. [CSV](results.csv) 11 yöntemin tohum bazında sayımlarını, maliyetini ve eşleştirilmiş puan farklarını içeriyor. İki çalıştırma aynı CSV'yi üretti, dünkü 40 kontrol satırı doğrulandı.

Tohum başına 540 test görüntüsü ve bunların 1.080 değiştirilmiş görünümü var. Bölmeler önceki günlerde de kullanıldı ve örtüşüyor. Yapay kayma yöntemle akraba bir bozulma. Yeni yazarlara genelleme veya genel üstünlük gösterilmedi.

## En yakın çalışmalar

[Simard, LeCun ve Denker, NIPS 1992](https://proceedings.nips.cc/paper_files/paper/1992/hash/26408ffa703a72e8ac0117e74ad46f33-Abstract.html) el yazısı tanımada eğim dahil küçük dönüşümlere duyarlılığı azaltan bir uzaklık kullandı. [Beier ve Neely, SIGGRAPH 1992](https://doi.org/10.1145/142920.134003) iki görüntüyü biçimlerini değiştirerek harmanladı. Buradaki deneme, [Castro ve arkadaşlarının, JMLR 2019](https://www.jmlr.org/papers/v20/19-033.html) görüntü momentlerine dayalı eğim ölçüsünü kullanarak her aday rakamın iki ortalamasını görev seçimi sırasında girdiye uyduruyor. Eğim doğrudan hesaplanıyor. Bu birleşim depoda yeni, literatürde ilk olduğu iddia edilmiyor.
