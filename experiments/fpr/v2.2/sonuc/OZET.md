# V2.2 doğrulama kontrolü

Son adımda 101, 102 ve 103 tohumlarının ortalaması ± örnek standart sapması. Her tohum aynı veri bölmesini kullanır. 0,00 değeri farklı veri bölmelerinde belirsizliğin sıfır olduğunu göstermez.

## Doğru görev oranı (%)

Her görev eşit ağırlıktadır. İlk tablo 15 görevli ana deneyin test koşullarını gösterir.

| Yöntem | Temiz | Gürültü | Parlaklık | Kayma |
|---|---:|---:|---:|---:|
| En yakın sınıf ortalaması | 75,78 ± 0,00 | 72,95 ± 0,18 | 45,69 ± 0,00 | 31,41 ± 0,00 |
| Piksel + LDA | 80,37 ± 0,00 | 71,34 ± 0,11 | 78,05 ± 0,00 | 28,73 ± 0,00 |
| FeCAM benzeri | 89,78 ± 0,00 | 75,07 ± 0,48 | 31,32 ± 0,00 | 48,35 ± 0,00 |
| Görev alt uzayı | 84,93 ± 0,00 | 76,24 ± 0,28 | 59,07 ± 0,00 | 34,54 ± 0,00 |
| ReLU + ridge | 85,24 ± 0,43 | 74,58 ± 0,40 | 64,16 ± 2,82 | 30,67 ± 1,84 |
| RFF + LDA | 86,72 ± 0,39 | 79,43 ± 0,58 | 46,65 ± 2,12 | 38,96 ± 2,67 |
| Altı işlem + LDA | 88,00 ± 0,00 | 78,15 ± 0,12 | 78,75 ± 0,00 | 70,24 ± 0,00 |
| Ön işlem + piksel + LDA | 77,05 ± 0,00 | 63,74 ± 0,22 | 76,79 ± 0,00 | 75,85 ± 0,00 |
| Ön işlem + RFF + LDA | 85,81 ± 0,36 | 72,98 ± 0,86 | 85,58 ± 0,27 | 84,57 ± 0,73 |
| Ön işlem + altı işlem + LDA | 86,68 ± 0,00 | 67,78 ± 0,18 | 86,28 ± 0,00 | 85,19 ± 0,00 |

Az veride 15 görev, her görevde 20 eğitim ve 5 doğrulama örneği var. Açı ve özdeş girdi deneylerinde ikişer görev var.

| Yöntem | Az veri | 5° | Özdeş | 50 görev |
|---|---:|---:|---:|---:|
| En yakın sınıf ortalaması | 70,62 ± 0,87 | 56,50 ± 0,00 | 50,00 ± 0,00 | 55,11 ± 0,00 |
| Piksel + LDA | 73,59 ± 1,30 | 59,45 ± 0,00 | 50,00 ± 0,00 | 58,16 ± 0,00 |
| FeCAM benzeri | 78,40 ± 1,09 | 66,85 ± 0,00 | 50,00 ± 0,00 | 82,15 ± 0,00 |
| Görev alt uzayı | 74,21 ± 0,71 | 57,73 ± 0,00 | 50,00 ± 0,00 | 75,84 ± 0,00 |
| ReLU + ridge | 74,57 ± 0,44 | 64,08 ± 0,74 | 50,00 ± 0,00 | 65,13 ± 0,67 |
| RFF + LDA | 77,12 ± 0,71 | 65,04 ± 0,55 | 50,00 ± 0,00 | 70,55 ± 0,17 |
| Altı işlem + LDA | 79,07 ± 0,55 | 72,80 ± 0,00 | 50,00 ± 0,00 | 75,49 ± 0,00 |
| Ön işlem + piksel + LDA | 70,23 ± 0,64 | 60,92 ± 0,00 | 50,00 ± 0,00 | 57,14 ± 0,00 |
| Ön işlem + RFF + LDA | 73,02 ± 0,75 | 64,77 ± 0,16 | 50,00 ± 0,00 | 68,59 ± 0,55 |
| Ön işlem + altı işlem + LDA | 77,03 ± 0,70 | 71,03 ± 0,00 | 50,00 ± 0,00 | 72,84 ± 0,00 |

## Kaynağı doğru seçme oranı (%)

15 görevli deneyde her görüntü eşit ağırlıktadır. Tahmin edilen uzmanın ait olduğu veri kümesini saydık. Uzmanın sınıf cevabını ölçmedik.

| Yöntem | Temiz | Gürültü | Parlaklık | Kayma | Az veri |
|---|---:|---:|---:|---:|---:|
| En yakın sınıf ortalaması | 95,01 ± 0,00 | 94,04 ± 0,08 | 66,52 ± 0,00 | 70,42 ± 0,00 | 93,58 ± 0,40 |
| Piksel + LDA | 97,76 ± 0,00 | 93,93 ± 0,04 | 97,33 ± 0,00 | 77,35 ± 0,00 | 95,62 ± 0,73 |
| FeCAM benzeri | 99,43 ± 0,00 | 92,73 ± 0,06 | 45,39 ± 0,00 | 69,59 ± 0,00 | 98,60 ± 0,28 |
| Görev alt uzayı | 99,05 ± 0,00 | 96,18 ± 0,02 | 73,50 ± 0,00 | 66,26 ± 0,00 | 97,66 ± 0,41 |
| ReLU + ridge | 97,87 ± 0,30 | 92,52 ± 0,22 | 81,04 ± 4,80 | 71,63 ± 0,66 | 95,64 ± 0,55 |
| RFF + LDA | 99,39 ± 0,07 | 96,95 ± 0,10 | 63,29 ± 1,83 | 79,56 ± 2,75 | 97,64 ± 0,49 |
| Altı işlem + LDA | 99,76 ± 0,00 | 98,05 ± 0,25 | 93,65 ± 0,00 | 94,65 ± 0,00 | 98,87 ± 0,41 |
| Ön işlem + piksel + LDA | 97,36 ± 0,00 | 87,55 ± 0,20 | 97,08 ± 0,00 | 96,77 ± 0,00 | 95,85 ± 0,55 |
| Ön işlem + RFF + LDA | 98,56 ± 0,06 | 91,98 ± 0,64 | 98,42 ± 0,10 | 98,34 ± 0,12 | 96,12 ± 0,29 |
| Ön işlem + altı işlem + LDA | 99,19 ± 0,00 | 88,85 ± 0,16 | 98,96 ± 0,00 | 98,90 ± 0,00 | 98,07 ± 0,27 |

## Aynı tohumdaki görev doğruluğu farkı (yüzde puan)

Soldaki yöntemden sağdakini çıkardık. Farkları yuvarlamadan önce hesapladık.

| Karşılaştırma | Koşul | 101 | 102 | 103 | Ortalama ± SS |
|---|---|---:|---:|---:|---:|
| Alti − Piksel | Temiz | 7,63 | 7,63 | 7,63 | 7,63 ± 0,00 |
| Alti − Piksel | Gürültü | 6,79 | 6,79 | 6,86 | 6,81 ± 0,04 |
| Alti − Piksel | Parlaklık | 0,70 | 0,70 | 0,70 | 0,70 ± 0,00 |
| Alti − Piksel | Kayma | 41,51 | 41,51 | 41,51 | 41,51 ± 0,00 |
| Alti − Piksel | Az veri | 3,94 | 5,94 | 6,56 | 5,48 ± 1,37 |
| Alti − Piksel | 5° | 13,35 | 13,35 | 13,35 | 13,35 ± 0,00 |
| Alti − Piksel | Özdeş | 0,00 | 0,00 | 0,00 | 0,00 ± 0,00 |
| Alti − Piksel | 50 görev | 17,33 | 17,33 | 17,33 | 17,33 ± 0,00 |
| Alti − RFF | Temiz | 1,46 | 1,56 | 0,83 | 1,28 ± 0,39 |
| Alti − RFF | Gürültü | -0,89 | -1,06 | -1,90 | -1,28 ± 0,54 |
| Alti − RFF | Parlaklık | 32,34 | 34,09 | 29,86 | 32,10 ± 2,12 |
| Alti − RFF | Kayma | 33,77 | 28,46 | 31,61 | 31,28 ± 2,67 |
| Alti − RFF | Az veri | 1,73 | 2,22 | 1,92 | 1,96 ± 0,25 |
| Alti − RFF | 5° | 8,35 | 7,65 | 7,27 | 7,76 ± 0,55 |
| Alti − RFF | Özdeş | 0,00 | 0,00 | 0,00 | 0,00 ± 0,00 |
| Alti − RFF | 50 görev | 4,75 | 5,02 | 5,07 | 4,95 ± 0,17 |
| Duzelt_Alti − Duzelt_RFF | Temiz | 1,09 | 1,07 | 0,45 | 0,87 ± 0,36 |
| Duzelt_Alti − Duzelt_RFF | Gürültü | -5,89 | -4,53 | -5,17 | -5,19 ± 0,68 |
| Duzelt_Alti − Duzelt_RFF | Parlaklık | 0,96 | 0,71 | 0,42 | 0,70 ± 0,27 |
| Duzelt_Alti − Duzelt_RFF | Kayma | 1,04 | 1,03 | -0,23 | 0,61 ± 0,73 |
| Duzelt_Alti − Duzelt_RFF | Az veri | 4,11 | 3,99 | 3,95 | 4,02 ± 0,08 |
| Duzelt_Alti − Duzelt_RFF | 5° | 6,43 | 6,23 | 6,10 | 6,25 ± 0,16 |
| Duzelt_Alti − Duzelt_RFF | Özdeş | 0,00 | 0,00 | 0,00 | 0,00 ± 0,00 |
| Duzelt_Alti − Duzelt_RFF | 50 görev | 4,19 | 4,82 | 3,73 | 4,25 ± 0,55 |
| Alti − FeCAM | Temiz | -1,78 | -1,78 | -1,78 | -1,78 ± 0,00 |
| Alti − FeCAM | Gürültü | 3,67 | 2,51 | 3,05 | 3,08 ± 0,58 |
| Alti − FeCAM | Parlaklık | 47,43 | 47,43 | 47,43 | 47,43 ± 0,00 |
| Alti − FeCAM | Kayma | 21,89 | 21,89 | 21,89 | 21,89 ± 0,00 |
| Alti − FeCAM | Az veri | -0,60 | 1,04 | 1,58 | 0,67 ± 1,13 |
| Alti − FeCAM | 5° | 5,95 | 5,95 | 5,95 | 5,95 ± 0,00 |
| Alti − FeCAM | Özdeş | 0,00 | 0,00 | 0,00 | 0,00 ± 0,00 |
| Alti − FeCAM | 50 görev | -6,66 | -6,66 | -6,66 | -6,66 ± 0,00 |
| Duzelt_Alti − Alti | Temiz | -1,32 | -1,32 | -1,32 | -1,32 ± 0,00 |
| Duzelt_Alti − Alti | Gürültü | -10,25 | -10,39 | -10,47 | -10,37 ± 0,11 |
| Duzelt_Alti − Alti | Parlaklık | 7,53 | 7,53 | 7,53 | 7,53 ± 0,00 |
| Duzelt_Alti − Alti | Kayma | 14,94 | 14,94 | 14,94 | 14,94 ± 0,00 |
| Duzelt_Alti − Alti | Az veri | -2,26 | -2,04 | -1,82 | -2,04 ± 0,22 |
| Duzelt_Alti − Alti | 5° | -1,77 | -1,77 | -1,77 | -1,77 ± 0,00 |
| Duzelt_Alti − Alti | Özdeş | 0,00 | 0,00 | 0,00 | 0,00 ± 0,00 |
| Duzelt_Alti − Alti | 50 görev | -2,65 | -2,65 | -2,65 | -2,65 ± 0,00 |

## Kol adları

- `NCM` = En yakın sınıf ortalaması
- `Piksel` = Piksel + LDA
- `FeCAM` = FeCAM benzeri
- `AltUzay` = Görev alt uzayı
- `ReLU_Ridge` = ReLU + ridge
- `RFF` = RFF + LDA
- `Alti` = Altı işlem + LDA
- `Duzelt_Piksel` = Ön işlem + piksel + LDA
- `Duzelt_RFF` = Ön işlem + RFF + LDA
- `Duzelt_Alti` = Ön işlem + altı işlem + LDA
