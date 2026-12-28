"""Çıktıları veri indirmeden denetle. --yaz ile OZET.md tablosunu da üret."""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
import re
from statistics import mean, stdev

KOK = Path(__file__).resolve().parent
KOLLAR = {
    'NCM': 'En yakın sınıf ortalaması',
    'Piksel': 'Piksel + LDA',
    'FeCAM': 'FeCAM benzeri',
    'AltUzay': 'Görev alt uzayı',
    'ReLU_Ridge': 'ReLU + ridge',
    'RFF': 'RFF + LDA',
    'Alti': 'Altı işlem + LDA',
    'Duzelt_Piksel': 'Ön işlem + piksel + LDA',
    'Duzelt_RFF': 'Ön işlem + RFF + LDA',
    'Duzelt_Alti': 'Ön işlem + altı işlem + LDA',
}
DURUM = {'temiz': 'Temiz', 'gurultu': 'Gürültü', 'parlak': 'Parlaklık',
         'kayma': 'Kayma', 'az20': 'Az veri', 'aci5': '5°', 'ayni': 'Özdeş', 'olcek': '50 görev'}
TOHUM = [101, 102, 103]


def oku(klasor, ad):
    with (klasor/ad).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def anahtar(r):
    return r['senaryo'], r['kol'], int(r['tohum'])


def denetle(klasor):
    for satir in (KOK/'GELEN.sha256').read_text(encoding='utf-8').splitlines():
        sha, ad = satir.split('  ')
        assert hashlib.sha256((KOK/ad).read_bytes()).hexdigest() == sha, ad
    ayarlar = defaultdict(list)
    for r in oku(klasor, "ayar.csv"):
        ayarlar[r['senaryo'], r['kol']].append((float(r['dogrulama_yuzde']), int(r['secildi'])))
    assert set(ayarlar) == {(s, m) for s in ['ana', 'az20'] for m in ['AltUzay','FeCAM','ReLU_Ridge']}
    for k, g in ayarlar.items():
        assert len(g) == (4 if k[1]=='ReLU_Ridge' else 5)
        assert sum(b for _, b in g) == 1 and max(g, key=lambda z:z[0])[1] == 1
    gorev = defaultdict(dict)
    for r in oku(klasor, "gorev.csv"):
        k = anahtar(r)
        j = int(r['gorev'])
        h, n = int(r['isabet']), int(r['toplam'])
        assert j not in gorev[k] and 0 <= h <= n and n > 0
        gorev[k][j] = h, n
    puan, kaynak = {}, {}
    for r in oku(klasor, "tohum.csv"):
        k = anahtar(r)
        s, _, _ = k
        sayi = {'aci5':2, 'ayni':2, 'olcek':50}.get(s, 15)
        g = gorev[k]
        assert k not in puan and set(g) == set(range(1, sayi+1))
        toplam = sum(n for h,n in g.values())
        assert toplam == {15:5797, 2:4000, 50:11957}[sayi]
        puan[k] = float(r['gorev_makro'])
        assert abs(puan[k]-mean(100*h/n for h,n in g.values())) < 1e-6, k
        if s == 'ayni':
            assert puan[k] == 50
        if sayi == 15:
            kaynak[k] = float(r['kaynak_mikro'])
            assert 100*sum(h for h,n in g.values())/toplam-1e-6 <= kaynak[k] <= 100
            assert abs(kaynak[k]*toplam/100-round(kaynak[k]*toplam/100)) < 1e-5
        else:
            assert r['kaynak_mikro'] == ''
    assert set(puan) == set(gorev) == {(s,m,q) for s in DURUM for m in KOLLAR for q in TOHUM}
    return puan, kaynak


def fmt(x):
    return f'{x:.2f}'.replace('.', ',')


def sonuc(a):
    return f'{fmt(mean(a))} ± {fmt(stdev(a))}'


def ozet(puan, kaynak):
    metin = ['# V2.2 doğrulama kontrolü', '',
             'Son adımda 101, 102 ve 103 tohumlarının ortalaması ± örnek standart sapması. '
             'Her tohum aynı veri bölmesini kullanır. 0,00 değeri farklı veri bölmelerinde belirsizliğin sıfır olduğunu göstermez.', '']
    def tablo(d, sutun):
        metin.append('| Yöntem | '+' | '.join(DURUM[s] for s in sutun)+' |')
        metin.append('|---|'+'---:|'*len(sutun))
        for m, isim in KOLLAR.items():
            metin.append('| '+isim+' | '+' | '.join(sonuc([d[s,m,q] for q in TOHUM]) for s in sutun)+' |')
        metin.append('')
    metin += ['## Doğru görev oranı (%)', '', 'Her görev eşit ağırlıktadır. İlk tablo 15 görevli ana deneyin test koşullarını gösterir.', '']
    tablo(puan, list(DURUM)[:4])
    metin += ['Az veride 15 görev, her görevde 20 eğitim ve 5 doğrulama örneği var. Açı ve özdeş girdi deneylerinde ikişer görev var.', '']
    tablo(puan, list(DURUM)[4:])
    metin += ['## Kaynağı doğru seçme oranı (%)', '',
              '15 görevli deneyde her görüntü eşit ağırlıktadır. Tahmin edilen uzmanın ait olduğu veri kümesini saydık. Uzmanın sınıf cevabını ölçmedik.', '']
    tablo(kaynak, list(DURUM)[:5])
    metin += ['## Aynı tohumdaki görev doğruluğu farkı (yüzde puan)', '',
              'Soldaki yöntemden sağdakini çıkardık. Farkları yuvarlamadan önce hesapladık.', '',
              '| Karşılaştırma | Koşul | 101 | 102 | 103 | Ortalama ± SS |',
              '|---|---|---:|---:|---:|---:|']
    for sol, sag in [('Alti','Piksel'),('Alti','RFF'),('Duzelt_Alti','Duzelt_RFF'),
                     ('Alti','FeCAM'),('Duzelt_Alti','Alti')]:
        for s in DURUM:
            a = [puan[s,sol,q]-puan[s,sag,q] for q in TOHUM]
            metin.append(f'| {sol} − {sag} | {DURUM[s]} | '+' | '.join(map(fmt,a))+f' | {sonuc(a)} |')
    metin += ['', '## Kol adları', '']
    metin.extend(f'- `{k}` = {v}' for k,v in KOLLAR.items())
    return '\n'.join(metin)+'\n'


def tekrar():
    for ad in ['guclu_yontem','egitimsiz_rakipler','on_deney']:
        ilk = (KOK/'gelen'/(ad+'_cikti.txt')).read_text(encoding='utf-8').split('\n\nreal')[0].splitlines()
        simdi = (KOK/'tekrar'/(ad+'.txt')).read_text(encoding='utf-8').splitlines()
        assert len(ilk) == len(simdi) > 0
        if ad != 'on_deney':
            assert ilk == simdi, ad
            print(ad, len(ilk), 'sonuç satırı aynı.')
        else:
            assert ilk[0] == simdi[0]
            for satir in ilk[1:]+simdi[1:]:
                a,d,k,h = map(float, re.findall(r'-?\d+\.\d+',satir)[:4])
                assert abs(a-d-k-h) <= .201
            sayilar = lambda satir: list(map(float, re.findall(r'-?\d+(?:\.\d+)?',satir)))
            fark = []
            for a,b in zip(ilk[1:], simdi[1:]):
                assert a.split(' n_dizi')[0] == b.split(' n_dizi')[0]
                fark += [abs(x-y) for x,y in zip(sayilar(a),sayilar(b),strict=True)]
            assert max(fark) < .101
            print(ad, 'en büyük mutlak fark', fmt(max(fark)), 'puan.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sonuc', type=Path, default=KOK/'sonuc')
    ap.add_argument('--yaz', action='store_true')
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit('Denetimi -O olmadan çalıştırın.')
    cikti = ozet(*denetle(args.sonuc))
    hedef = args.sonuc/'OZET.md'
    if args.yaz:
        hedef.write_text(cikti, encoding='utf-8')
    elif hedef.exists():
        assert hedef.read_text(encoding='utf-8') == cikti
    print('Gelen dosyalar, ayarlar, görev isabetleri ve 240 sonuç kaydı doğrulandı.')
    tekrar()
