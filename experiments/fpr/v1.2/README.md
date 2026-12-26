# V1.2 · Dört darbeden yedi tepkiye

[Önceki kod](../v1.1/FPR_deney_v1_1.py) · [V1.2 kodu](FPR_deney_v1_2.py) · [4.890 kayıt](FPR_sonuclar_v1_2.csv) · [Etkileşimli rapor](FPR_rapor_v1_2.html)

V1.1'de basınç ve kırılma ölçümleri bir rakam 180° döndüğünde değişmiyordu. V1.2'de üç adımlık yayılmadan sonra kalan enerji, parlak alanın en büyük bağlı parçasının payı ve düşey enerji merkezi eklendi. Her çeyreğin yankısı ayrı tutulunca toplam 28 değer oluştu. Kodu ve önceden üretilen çıktıları V1.3 ile birlikte arşivledik.

| Temiz Split Digits, 101–105 | Görev doğruluğu (%) |
|---|---:|
| V1.1 bölgesel, 16 boyut | 41,74 ± 1,06 |
| V1.2 bölgesel, 28 boyut | 67,37 ± 1,12 |
| Rastgele projeksiyon, 28 boyut | 69,99 ± 0,85 |
| Piksel merkezi | 81,67 ± 0,76 |

Düşey dengeyi dört bölgeden çıkarınca doğruluk 16,26 puan düştü. Gürültülü denemede eski dört tepkinin askı oranı, temiz ve gürültülü kalibrasyonu birleştirince %72,81'den %19,04'e indi. Toplam doğruluk %24'te kaldı. İki kademeli kapı gürültüde, aynı oranda rastgele devirden yalnızca 0,02 puan daha iyi çıktı.

Sentetik çizgilerde yedi tepki %80,22, piksel merkezi %49,33 elde etti. Bu, frekans ayrımına özel bir gözlem. [V1.3](../v1.3/) aynı yedi tepkiyi farklı gerçek kaynaklar birlikteyken sınar.

## Tekrarlama

Depo kökünde Python 3.12 ile çalıştırın. CSV yeniden üretilir. Rapor, ilk çalıştırmanın sabit bir özetidir ve indirildikten sonra tarayıcıda açılabilir.

```bash
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 threadpoolctl==3.6.0
python -B experiments/fpr/v1.2/FPR_deney_v1_2.py --v1 experiments/fpr/v1.1/FPR_sonuclar_v1_1.csv --sure
```
