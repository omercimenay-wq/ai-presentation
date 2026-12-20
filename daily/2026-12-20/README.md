# 20 Aralık 2026 · Yazı eğimi doğru uzmanı bulmaya yardım eder mi?

**Hipotez.** Dik ve yatık yazılmış 7'lerin tek ortalaması iki yazı biçimine de uzak kalabilir. İki biçimi ayrı tutarsak sistem 7'yi daha sık 6–7 uzmanına gönderebilir.

**İşleyiş.** Her eğitim görüntüsünde çizginin bir satır aşağı inerken yatayda ne kadar kaydığını piksel yoğunluklarından hesaplıyoruz. Her rakamın örneklerini kendi içinde eğime göre sıralayıp iki yarıya ayırıyoruz. Her yarı için bir ortalama saklıyoruz. Örneğin 7'lerin hepsi sağa yatık olsa bile daha az ve daha çok yatık olanları ayırıyoruz.

Ana deneyde ortalamayı ilk dondurulmuş uzmanın [iki kanallı değerlerinden](../2026-12-19/) alıyoruz. Her nöronun pozitif ve negatif kısmı ayrı tutuluyor. Testte eğim hesaplamıyoruz. Öklid uzaklığıyla en yakın merkezin uzmanını seçiyoruz. Son rakamı o uzman tahmin ediyor. Aynı grupları ham piksellerde de ölçüyoruz.

## Sonuçlar

Split Digits'te beş rakam çifti, 101–105 tohumları ve her tekrarda 540 test görüntüsü kullandık. Doğru uzman da rakamı karıştırabildiği için iki başarıyı ayrı ölçtük. Tablo ortalama ± örnek standart sapmayı gösteriyor. Farkları rakam başına tek piksel merkezine göre, yuvarlamadan önce yüzde puan olarak hesapladık.

| Temsil ve rakam başına gruplama | Doğru uzman (%) | Doğru rakam (%) | Fark (uzman / rakam) | Merkez belleği (bayt) |
|---|---:|---:|---:|---:|
| Piksel, tek | 91,07 ± 1,20 | 90,85 ± 1,26 | 0 / 0 | 5.120 |
| ReLU, tek | 87,11 ± 1,71 | 86,89 ± 1,62 | −3,96 / −3,96 | 7.680 |
| ReLU öncesi, tek | 89,22 ± 1,39 | 88,96 ± 1,30 | −1,85 / −1,89 | 7.680 |
| İki kanal, tek | 89,26 ± 1,37 | 89,00 ± 1,30 | −1,81 / −1,85 | 15.360 |
| İki kanal, rastgele iki grup | 90,15 ± 1,43 | 89,89 ± 1,36 | −0,93 / −0,96 | 30.720 |
| **İki kanal, eğime göre iki grup** | **91,15 ± 1,28** | **90,89 ± 1,29** | **+0,07 / +0,04** | 30.720 |
| Piksel, rastgele iki grup | 91,85 ± 1,54 | 91,63 ± 1,61 | +0,78 / +0,78 | 10.240 |
| **Piksel, eğime göre iki grup** | **93,33 ± 0,65** | **93,15 ± 0,71** | **+2,26 / +2,30** | 10.240 |

**Eğimin katkısı.** Grup sayısı ve boyutları sabitken eğime göre ayırma, rastgele ayırmayı beş tohumda da geçti. Eşleştirilmiş görev doğruluğu farkı iki kanalda +1,00 ± 0,85, pikselde +1,48 ± 1,03 puan oldu. Benzer çizgileri birlikte ortalamak rakamın şeklini korumuş olabilir. İki kanallı yöntem, tek piksel merkezini yalnız iki tohumda geçti (+0,07 ± 0,64 puan). İç değerlerin üstünlüğüne dair kanıt zayıf.

**Maliyet.** İki grup kullanınca görüntü başına 10 yerine 20 uzaklık hesaplanıyor. Görev başına dört merkez saklanıyor, bellek görev sayısıyla doğrusal artıyor. Tablo yalnızca 64 bitlik merkezleri sayıyor. İki kanal ayrıca ilk uzmanın gizli katmanını çalıştırıyor.

**Sınır ve takip.** Test bölmeleri önceki deneylerde de kullanıldı ve birbirleriyle örtüşüyor. Beş tekrar bağımsız kanıt sağlamıyor. Her tohumda tek rastgele gruplama kullandık. Takipte aynı kuralı hiç kullanılmamış bir veri kümesinde, eğitim ve test yazarlarını ayırarak sınayalım.

## Tekrarlama

Depo kökünde Python 3.12 ve CPU ile çalıştırın.

```bash
python -m pip install -r requirements.txt
python daily/2026-12-20/deney.py
```

[Kod](deney.py) tüm yöntemlerde aynı uzmanları ve eğitim örneklerini kullanır. Önceki deneyde olduğu gibi eğitim havuzunun dörtte birini dışarıda bırakır. Ek eğitim ve kalibrasyon yoktur. Test etiketleri yalnızca puanlamada kullanılır. Komut [tohum başına sonuçları](results.csv) bu klasörde yeniden üretir.

## Yakın çalışmalar

[Mensink, Verbeek, Perronnin ve Csurka, IEEE TPAMI 2013](https://doi.org/10.1109/TPAMI.2013.83) sınıf başına birden fazla merkezi k-ortalamalarla oluşturdu. [Castro ve arkadaşları, JMLR 2019, §2.4](https://www.jmlr.org/papers/volume20/19-033/19-033.pdf#page=8) el yazısının eğimini görüntü momentleriyle ölçtü. Burada açıya çevirmeden aynı eğim oranıyla eğitim örneklerini sıralayıp uzman seçimini sınadık. Bu birleşim depoda yeni, literatürde ilk olduğu iddiası yok.
