# Adil yarış: kod ve sonuçlar (Sunum 2)

Soru: Etiketsiz bir görüntünün hangi göreve ait olduğunu, seçici bir ağ eğitmeden ve eski görüntüleri saklamadan bulabilir miyiz?

## Dosyalar
| Dosya | Ne yapar? |
|---|---|
| `PROTOKOL.md` | Sonuçlardan önce yazılan kurallar ve tahminler. En altta sonradan yapılan değişiklikler ve nedenleri |
| `ortak.py` | Veri okuma, görev bölme, bozulmuş test görüntüleri, altı araç, ortalama + ortak tablo (LDA) ve ridge |
| `yaris.py`, `dig_buyuk.py` | 1. lig: NCM, SLDA, RanDumb tarzı, RanPAC tarzı ve altı araç; ikinci dosya FeCAM ve alt uzay |
| `ek_rakip.py` | FeCAM ve alt uzayın genişletilmiş ayar ızgarası ve Permuted MNIST sonuçları |
| `takim3.py` | Parça takımı: 6×6 parça, sabit Gabor süzgeçleri, gürültü ölçer, 3×3 bölge ortalaması |
| `t3_secim*.py` | Parça takımının tasarım denemeleri. Yalnız CIFAR-10 eğitim/doğrulama verisi kullanır |
| `t3_lig.py` | Parça takımının testteki sonuçları (360, 900, 3.204, 6.300 ve 12.564 özellik) |
| `t3_ozellik.py` | Parça takımının özelliklerini bütün sistem denemesi için dosyaya yazma |
| `t3_temiz.py` | Parça takımında önce temizleme denemesi (doğrulama, sunuma alınmadı) |
| `vit.py`, `cikar.py`, `bolum.py` | Donmuş ViT-B/16'dan katman katman özellik çıkarma |
| `hazir_ortak.py`, `hazir.py` | 2. lig: aynı donmuş ağ üzerinde bütün eğitimsiz yöntemler ve iç iz takımı |
| `secim_iz.py`, `secim_iz2.py` | İç iz takımının katman ve karar formülü seçimi (doğrulama verisi) |
| `dogrusalsiz.py` | İç izin üstüne doğrusal olmayan dönüşüm ekleme denemesi (doğrulama, kullanılmadı) |
| `sistem.py` | Bütün sistem: tek ağ, öğrenen kontrolcü, bizim seçici, görev etiketi verilen üst sınır, unutma |
| `kiyas.py` | Bütün veriyi saklayan öğrenen kontrolcünün güçlü sürümü (kıyas çizgisi) |
| `temizle.py` | 2. ligde gürültü ölçer ve temizleme |
| `cikar_rn.py`, `rn_lig.py` | İkinci bir hazır ağ (ResNet-50) ile iç iz denemesi |
| `yazar_kod.py`, `yazar_randumb.py` | Rakiplerin karar adımını yazarların GitHub kodlarıyla çalıştırma. Depoları `/home/claude/yazar` altına klonlamak gerekir |
| `sure.py` | Görüntü başına karar süresi |
| `dogrula.py`, `dogrula2.py` | Bağımsız doğrulama: düz döngüyle özellik, scikit-learn, timm ve sayıların yeniden sayılması |
| `sonuc/` | Bütün sayılar (json), tahminler (npz) ve kayıtlar (log) |

## Çalıştırma sırası
1. MNIST ve CIFAR dosyalarını bir klasöre koy, `VERI=/klasor` olarak ver. Dosyalar md5 ile doğrulanır.
2. 1. lig: `python yaris.py cifar10` (ayrıca `cifar100`, `pmnist`), sonra `python t3_lig.py cifar10` ve `cifar100`.
3. 2. lig: hazır ağın ağırlığını indir (`jx_vit_base_patch16_224_in21k-e5005f0a.pth`, timm GitHub sürümü), `cikar.py`, `bolum.py`, sonra `python hazir.py cifar100 ncm slda fecam altuzay layup ranpac randumb iciz_r`.
4. Bütün sistem: `python sistem.py cifar100 vit` ve `python sistem.py cifar10 t3`.

Klasör yolları kodda `/home/claude/adil` olarak yazılı. Kendi bilgisayarında bunları değiştirmen gerekir.

## Bilinmesi gerekenler
- Rakipleri makaleye göre biz kurduk. Sayılar makalelerle ve (RanDumb, RanPAC, FeCAM, LayUP için) yazarların kendi karar koduyla karşılaştırıldı.
- `iciz` (LDA kararlı ilk hal) ve `iciz_r` (ridge kararlı son hal) ayrı ayrı duruyor. Sunumda `iciz_r` kullanıldı.
- Büyük boy ~3 GB bellek ister. Aynı anda iki ağır iş çalıştırma.
