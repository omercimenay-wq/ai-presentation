"""Matrisleri ham sayımlardan ikinci kez kurar. Seçici, sızıntı ve bellek sınamalarını içerir."""
import numpy as np, csv, json, argparse, hashlib
from pathlib import Path
from collections import defaultdict
from karisim import SEEDS,SEN,stream,refs
from threadpoolctl import threadpool_limits
import secici
from deney import single,bank
from secim import decide

def check_selector():
    rng=np.random.default_rng(199)
    assert len(secici.LIST)==10700
    for n in (8,28):
        x=rng.random((9,n,n))
        for i,f in enumerate(bank(x)[1]):
            assert np.allclose(single(x,i).reshape(len(x),-1),f)
    a=np.array([[0.],[2.],[4.],[7.]],dtype='f')
    v=secici.metric(a,a,2,4)
    assert np.array_equal(v,[[2,4],[2,2],[2,3],[5,3]])
    assert np.allclose(secici.metric(a,a,2,0)[[0,1,2,3],[0,0,1,1]],0)
    # Hızlı sayımın bağ, oy ağırlığı ve yanlış sınıf kontrolü.
    lib=secici.native
    for k in (2,7,15,50):
        d=rng.integers(0,12,(40,26,k)).astype('f')
        y=rng.integers(k,size=26);w=rng.integers(1,20,size=26)
        fast=secici.select(d,y,w)
        secici.native=None
        assert fast==secici.select(d,y,w)
        secici.native=lib
    router=secici.Secici(8,'ornek',101)
    old=[]
    for i in range(3):
        x=rng.random((30,8,8));v=rng.random((13,8,8))
        _,_,r,pack,num=router.ekle(x,v)
        assert num==8*(i+1)
        assert set(vars(router))=={'refs','q','seed','m','kind'}
        assert sum(z.size for z in router.refs)==(i+1)*8*64
        assert all(np.array_equal(a,b) for a,b in zip(old,router.refs))
        assert np.array_equal(router.refs[-1],refs(x,101,i+1,8,'ornek'))
        old=[z.copy() for z in router.refs];x.fill(np.nan);v.fill(np.nan)
        assert all(np.array_equal(a,b) for a,b in zip(old,router.refs))
        test=rng.random((19,8,8))
        assert np.array_equal(router.tahmin(test),decide(test,pack,router.q,8))
        assert np.array_equal(router.tahmin(test),np.array([router.tahmin(j)[0] for j in test]))
    print('40 işlem, 10.700 aday, öz dışlama, saklama ve tekil tahmin sınamaları geçti.',flush=True)

def check_data(root):
    for name in ['ana','ayni','olcek','az20','az50','buyuk']:
        batches,tests,src=stream(name,root,101)
        assert all(len(a)>=20 and len(b)>0 for a,b in batches)
        if name=='ana' or name=='buyuk':
            assert [sum(len(c[i]) for c in batches) for i in [0,1]]==[15858,3965]
            assert sum(map(len,tests))==5797
        if name=='ayni':assert np.array_equal(*tests)
        if name.startswith('az'):assert all(len(a)==int(name[2:]) for a,b in batches)
        if name=='olcek':assert len(tests)==50 and len(set(src))==5
        # Ham dosyalarda tekrarlı piksel içeriklerinden doğan olası riski ayrıca bildir.
        def vals(groups):return {hashlib.sha256(np.ascontiguousarray(z).tobytes()).digest() for g in groups for z in g}
        u=vals([a for a,b in batches]);v=vals([b for a,b in batches]);w=vals(tests)
        print(name,'eğitim/doğrulama, eğitim/test, doğrulama/test ortak piksel desenleri',len(u&v),len(u&w),len(v&w),flush=True)

def read(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def check_rows(raw,out):
    table=read(out/'adim_tohum.csv')
    def key(r):return r['senaryo'],r['yontem'],r['temsil'],int(r['M']),int(r['tohum'])
    lookup={(key(r),int(r['t'])):r for r in table}
    assert len(lookup)==len(table)
    seq=defaultdict(list)
    assert len(list(raw.glob('*.json')))==len(SEN)*27
    for f in raw.glob('*.json'):
        for r in json.loads(f.read_text()):seq[key(r)].append(r)
    assert sum(map(len,seq.values()))==len(table)
    assert len(seq)==(13*13+4)*3
    mats=defaultdict(list)
    checks=defaultdict(list)
    for k,rows in seq.items():
        sc,method,rep,m,seed=k
        T=(2 if sc=='ayni' or sc.startswith('aci') else 50 if sc=='olcek' else 15)
        D=784 if sc=='buyuk' else 64
        assert len(rows)==T and seed in SEEDS
        a=np.full((T,T),np.nan)
        for i,r in enumerate(rows):
            t=i+1
            assert r['t']==t and len(r['adet'])==len(r['isabet'])==t
            assert r['n']==sum(r['adet']) and r['dogru']==sum(r['isabet'])
            assert r['dogru']+r['kaynak_hata']+r['gorev_hata']==r['n']
            assert min(r['kaynak_hata'],r['gorev_hata'])>=0
            if sc=='ayni' or sc.startswith('aci'):assert not r['kaynak_hata']
            if sc=='ayni' and t==2:assert 2*r['dogru']==r['n']
            if method=='arac':
                assert r['arsiv']==0 and 1<=r['kod']<=3
                assert r['oy_sayisi']==(t-1)*m+(min(m,int(sc[2:])//4) if sc.startswith('az') else m)
            if method not in ('toplu','arsiv'):assert r['arsiv']==0
            assert r['referans']==D*t*m
            assert r['toplam']==r['parametre']+r['referans']+r['arsiv']
            par=t*(D*16+16+16*D+D) if method=='kapi' else 96*(D+1)+97*T if method in ('sirali','tekrar','toplu') else 0
            assert r['parametre']==par
            a[i,:t]=[100*h/n for h,n in zip(r['isabet'],r['adet'])]
            rec=lookup[k,t]
            assert abs(float(rec['A'])-np.mean(a[i,:t]))<1.e-6 and abs(float(rec['yeni'])-a[i,i])<1.e-6
            if i:
                f=np.mean([max(a[j:t,j])-a[i,j] for j in range(i)])
                assert abs(float(rec['F'])-f)<1.e-6
            else:assert not rec['F'] and a[0,0]==100
            checks[k[:-1]+(t,)].append(float(rec['A']))
            if sc in ('gurultu','parlak','kayma'):
                c=lookup[(('ana',)+k[1:],t)]
                assert c['secim']==r['secim'] and int(c['toplam'])==r['toplam']
        mats[k[:-1]].append(a)
        q=out/'R'/sc/('_'.join(map(str,k[1:]))+'.csv')
        assert np.allclose(np.genfromtxt(q,delimiter=',',skip_header=1)[:,1:],a,equal_nan=True)
    for k,v in mats.items():
        assert len(v)==3
        for tag,z in [('ortalama',np.mean(v,0)),('ss',np.std(v,0,ddof=1))]:
            q=out/'R'/k[0]/('_'.join(map(str,k[1:]))+'_'+tag+'.csv')
            assert np.allclose(np.genfromtxt(q,delimiter=',',skip_header=1)[:,1:],z,equal_nan=True)
    for r in read(out/'adim_ozet.csv'):
        v=checks[(r['senaryo'],r['yontem'],r['temsil'],int(r['M']),int(r['t']))]
        assert len(v)==3 and abs(float(r['A_ort'])-np.mean(v))<1.e-6 and abs(float(r['A_ss'])-np.std(v,ddof=1))<1.e-6
    print(len(seq),'tohum matrisi,',2*len(mats),'özet matrisi,',len(table),'adım doğrulandı.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('veri'))
    p.add_argument('--ham',type=Path,default=Path('ham'));p.add_argument('--out',type=Path,default=Path('sonuc'))
    p.add_argument('--sadece-kayit',action='store_true');p.add_argument('--sadece-kod',action='store_true')
    args=p.parse_args()
    assert hashlib.sha256(Path('OLCUM.md').read_bytes()).hexdigest()==Path('OLCUM.sha256').read_text().split()[0]
    with threadpool_limits(1):
        if not args.sadece_kayit:check_selector();check_data(args.data)
        if not args.sadece_kod:check_rows(args.ham,args.out)
