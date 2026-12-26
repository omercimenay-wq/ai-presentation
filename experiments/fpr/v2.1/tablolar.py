"""Senaryo tablolarını ve eşleşmiş farkları CSV dosyalarından üret."""
from rapor import *
def gen(src,dest):
    q=pd.read_csv(src/'adim_ozet.csv').set_index(['senaryo','yontem','temsil','M','t'])
    pairs=pd.read_csv(src/'eslesmis_fark.csv')
    lines=[]
    def line(s=''):lines.append(s)
    def table(hd,rs):
        line('| '+' | '.join(hd)+' |')
        line('|---|'+'---:|'*(len(hd)-1))
        for v in rs:line('| '+' | '.join(v)+' |')
        line()
    def val(sc,t,j,m=8,typ='ornek',f='A'):
        z=q.loc[(sc,*key(j,m,typ),t)]
        return compact(z[f+'_ort'],z[f+'_ss'])
    line('# Görev yönlendirme deneyleri')
    line()
    line('Oranlar yüzde, bozulma ve eşleşmiş farklar yüzde puan. Her sayı üç başlangıcın ortalaması ± örnek standart sapmasıdır. Sütun başlıklarındaki örnek sayısı görev başına tutulur. Raporlanan adımda görülen görevler eşit ağırlıklıdır.')
    line()
    line('## Ana tablo')
    line()
    for m in (8,20):
        line(f'### Görev başına {m} gerçek örnek')
        line()
        fields=['A','F','yeni','A_akis','yeni_akis']
        table(['Yöntem','Son A','Son F','Son yeni','Akış A','Yeni ort.','Sayı','CPU sn'],[
            [NAMES[j]]+[val('ana',15,j,m,f=f) for f in fields]+[str(int(q.loc[('ana',*key(j,m),15)].toplam_ort)),val('ana',15,j,m,f='sure_sn')] for j in NAMES])
    line('Sayı sütununa ağırlık, referans ve varsa ham veri eşdeğeri dahildir. Seçimin 1–3 işlem kimliği ve geçmişli kıyastaki gerçek dönüşüm önbelleği için [bellek tablosuna](sonuc/bellek_ozet.csv) bak. CPU süresi son aşamaya kadar olan toplam eğitim, seçim ve test süresidir. Geçmişle seçim ek kontrolü yalnız ana deneyde yer alır.')
    line()
    cases=[('Özdeş girdiler',[('ayni',2)]),('Döndürülmüş MNIST',[(f'aci{k}',2) for k in [45,30,15,5]]),('Ölçeklenme',[('olcek',t) for t in [15,30,50]]),('Az eğitim örneği',[('az20',15),('az50',15)]),('Test bozulması',[('ana',15),('gurultu',15),('parlak',15),('kayma',15)]),('Çözünürlük',[('ana',15),('buyuk',15)])]
    def label(s,t):
        if s=='olcek':return str(t)+' görev'
        if s=='ana':return 'Temiz 8 × 8'
        return SCEN[s]
    for i,(title,items) in enumerate(cases):
        line(f'## {i+1}. {title}')
        line()
        table(['Koşul','M','Piksel','Operatör','Sıralı MLP','MLP + örnek','Kapı','Toplu MLP'],[[label(s,t),str(m)]+[val(s,t,j,m) for j in list(NAMES)[:6]] for s,t in items for m in (8,20)])
    line('## Aynı referans sayısında örnek ve merkez')
    line()
    items=list(dict.fromkeys([('ana',15)]+[it for title,items in cases for it in items]))
    table(['Koşul','M','Piksel / örnek','Piksel / merkez','Operatör / örnek','Operatör / merkez'],[[label(s,t),str(m)]+[val(s,t,j,m,r) for j in ['piksel','arac'] for r in ['ornek','merkez']] for s,t in items for m in (8,20)])
    line('## Aynı tohumdaki farklar')
    line()
    line('Gerçek örnekli seçici eksi rakip. Her koşulda M = 8. Aynı dosyanın CSV sürümü iki bütçeyi ve ek karşılaştırmaları içerir.')
    line()
    def fmt(a):return f'{a:+.2f}'.replace('.',',')
    table(['Koşul','Rakip','101','102','103','Fark ± ss'],[
        [label(s,t),NAMES[who.split('_')[0]]]+[fmt(row[f'tohum_{sd}']) for sd in SEEDS]+[fmt(row.ortalama)+' ± '+fmt(row.ss).lstrip('+')] for s,t in items for who in ['piksel_ornek','tekrar_ornek','kapi','toplu'] for _,row in pairs[(pairs.M==8)&(pairs.t==t)&(pairs.senaryo==s)&(pairs.sol=='arac_ornek')&(pairs.sag==who)].iterrows()])
    dest.write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--inpath',type=Path,default=Path('sonuc'));a.add_argument('--md',type=Path,default=Path('SONUCLAR.md'))
    args=a.parse_args();gen(args.inpath,args.md)
