"""python yaris.py pmnist|cifar10|cifar100   Eğitimsiz yöntemlerin adil yarışı."""
from ortak import *
ad=sys.argv[1];YOL=Path('sonuc');T0=time.time()
SON={};TAH={}
BOZ=(None,'gurultu','parlak','kayma')
def log(*a):print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
if (YOL/f'{ad}.json').exists() and '--devam' in sys.argv:SON=json.load(open(YOL/f'{ad}.json'));TAH=dict(np.load(YOL/f'{ad}_tahmin.npz'))
var=lambda i,t:str(t) in SON.get(i,{})
def kaydet():
    json.dump(SON,open(YOL/f'{ad}.json','w'),ensure_ascii=False,indent=1);np.savez_compressed(YOL/f'{ad}_tahmin.npz',**TAH)
ak0=Akis(ad,0);C,H=ak0.C,ak0.H;DB=C*(3*H*H+2*H*(H//2+1)+32);DK=304*C;ALT=3000 if ad=='pmnist' else 15000;VAL=600 if ad=='pmnist' else 5000
gir=lambda o,k:(lambda x:on(kucult(x) if k else x,o))        # önce boyut, sonra ön işlem
def bagla(o,k,f):
    g=gir(o,k);return lambda x:f(g(x))
def sec(ak,f,tur='lda'):
    I=Ist(ak,f,alt=ALT);W=[getattr(I,tur)(l) for l in LAM];P,Y=tahmin(ak,f,I.o,W,'va',alt=VAL);v=[oran(p,Y,ak.gorev) for p in P];return max(v)
def medyan(ak,g):
    x=g(next(ak.parca('tr',boy=600))[0]).flatten(1);d=torch.cdist(x[:300],x[300:])**2;return float(d.median())
def bitir(isim,f,tur='lda',tohum=0,bozmalar=BOZ,lim=None,karistir=False,ayrintı=True,alt=None):
    ak=Akis(ad,tohum,karistir,lim);t=time.time();I=Ist(ak,f,alt=alt);W=[];
    for l in LAM:W.append(getattr(I,tur)(l))
    egt=time.time()-t;P,Y=tahmin(ak,f,I.o,W,'va');v=[oran(p,Y,ak.gorev) for p in P];i=int(np.argmax(v));r={'lam':LAM[i],'dogrulama':v[i],'D':I.D,'egitim_sn':round(egt,1),'sayi':I.D*(I.D+1)//2+ak.S*I.D}
    for b in bozmalar:
        t=time.time();(p,),Yt=tahmin(ak,f,I.o,[W[i]],'te',b);
        if b is None:r['test_sn']=round(time.time()-t,2);r['n_test']=len(Yt);TAH[f'{isim}_{tohum}']=p.astype(np.uint8);r['sinif']=float(100*(p==Yt).mean())
        r[b or 'temiz']=oran(p,Yt,ak.gorev)
        if b is None and ak.S==100 and ad!='pmnist':r['gorev20']=oran(p,Yt,ak.gorev20)
        if b is None and ad!='pmnist' and tohum==0:           # belirlenimci yöntemler: diğer sınıf dağılımları aynı tahminden sayılır
            r['diger_dagilim']=[oran(p,Yt,Akis(ad,q).gorev) for q in (1,2)]
    SON.setdefault(isim,{})[str(tohum)]=r;log(isim,tohum,{k:(round(u,1) if isinstance(u,float) and u>1 else u) for k,u in r.items()});kaydet();return I,W[i]
AY={}
def ayarla():
    d={}
    for lig,k in (('kucuk',True),('buyuk',False)):
        v={o:sec(ak0,bagla(o,k,araclar)) for o in ON};d['bizim_'+lig]=[max(v,key=v.get),v]
        v={o:sec(ak0,bagla(o,k,piksel)) for o in ON};d['slda_'+lig]=[max(v,key=v.get),v]
        D1=DK if k else 4000;v={};w={}
        for o in ON:
            for kk in ((True,False) if k else (False,)):
                g=gir(o,kk);m=medyan(ak0,g);dd=g(next(ak0.parca('tr',boy=2))[0]).flatten(1).shape[1]
                for c in (.1,.3,1.,3.):v[f'{o}|{int(kk)}|{c}|{c/m}']=sec(ak0,bagla(o,kk,rff(dd,D1,c/m,0)))
                w[f'{o}|{int(kk)}']=sec(ak0,bagla(o,kk,relu(dd,D1,0)),'ridge')
        d['randumb_'+lig]=[max(v,key=v.get),v];d['ranpac_'+lig]=[max(w,key=w.get),w]
        log(lig,{a:(b[0],round(max(b[1].values()),1)) for a,b in d.items() if lig in a})
    return d
f_ay=YOL/f'{ad}_ayar.json'
if f_ay.exists():AY=json.load(open(f_ay))
else:AY=ayarla();json.dump(AY,open(f_ay,'w'),ensure_ascii=False,indent=1)
def ff(yon,lig,tohum):
    a=AY[f'{yon}_{lig}'][0];k=lig=='kucuk';D=DK if k else DB
    if yon=='bizim':return bagla(a,k,araclar)
    if yon=='slda':return bagla(a,k,piksel)
    p=a.split('|');kk=bool(int(p[1]));dd=C*(64 if kk else H*H)
    return bagla(p[0],kk,rff(dd,D,float(p[3]),100+tohum) if yon=='randumb' else relu(dd,D,100+tohum))
def ncm(lig,ak,tohum):
    best=None;k=lig=='kucuk'
    for o in ON:
        f=bagla(o,k,piksel);I=None;n=torch.zeros(ak.S);T=None
        for x,y in ak.parca('tr'):
            F=f(x);y=torch.as_tensor(y);T=torch.zeros(ak.S,F.shape[1]) if T is None else T;T.index_add_(0,y,F);n.index_add_(0,y,torch.ones(len(y)))
        M=T/n[:,None];W=[(M.T,-.5*(M*M).sum(1))];(p,),Y=tahmin(ak,f,0,W,'va');v=oran(p,Y,ak.gorev)
        if best is None or v>best[0]:best=(v,o,f,W)
    r={'dogrulama':best[0],'on':best[1],'sayi':ak.S*M.shape[1]}
    for b in BOZ:
        (p,),Y=tahmin(ak,best[2],0,best[3],'te',b);r[b or 'temiz']=oran(p,Y,ak.gorev)
        if b is None:TAH[f'ncm_{lig}_{tohum}']=p.astype(np.uint8);r['sinif']=float(100*(p==Y).mean())
        if b is None and ad!='pmnist' and tohum==0:r['diger_dagilim']=[oran(p,Y,Akis(ad,q).gorev) for q in (1,2)]
        if b is None and ak.S==100 and ad!='pmnist':r['gorev20']=oran(p,Y,ak.gorev20)
    SON.setdefault('ncm_'+lig,{})[str(tohum)]=r;log('ncm',lig,tohum,round(r['temiz'],1));kaydet()
def parca_etkisi(I,lig):              # tek araç / biri çıkarılmış: aynı istatistiğin alt matrisi
    ak=ak0;f=ff('bizim',lig,0);bo=[H*H,H*(H//2+1),H*(H//2+1),H*H,H*H,32] if lig=='buyuk' else [64,40,40,64,64,32]
    e=np.concatenate([[q]*(b*C) for q,b in enumerate(bo)]);r={}
    sec_=[(ARAC[q],e==q) for q in range(6)]+[('- '+ARAC[q],e!=q) for q in range(6)]
    for nm,m in sec_:
        J=Ist.__new__(Ist);ix=torch.from_numpy(np.flatnonzero(m));J.n=I.n;J.G=I.G[ix][:,ix];J.T=I.T[:,ix];J.o=I.o[ix]
        W=[J.lda(l) for l in LAM];g=lambda x:f(x)[:,ix];P,Y=tahmin(ak,g,J.o,W,'va');i=int(np.argmax([oran(p,Y,ak.gorev) for p in P]));(p,),Y=tahmin(ak,g,J.o,[W[i]],'te');r[nm]=oran(p,Y,ak.gorev)
    SON['parca_'+lig]=r;log('parça',lig,{a:round(b,1) for a,b in r.items()});kaydet()
if __name__=='__main__':
    pm=ad=='pmnist'
    for lig in ('kucuk','buyuk'):
        for t in range(3):
            if pm or t==0:
                if not var('bizim_'+lig,t):
                    I,_=bitir('bizim_'+lig,ff('bizim',lig,t),tohum=t)
                    if t==0 and lig=='kucuk':parca_etkisi(I,lig)
                    del I
                if not var('slda_'+lig,t):bitir('slda_'+lig,ff('slda',lig,t),tohum=t)
                if not var('ncm_'+lig,t):ncm(lig,Akis(ad,t),t)
            if not var('randumb_'+lig,t):bitir('randumb_'+lig,ff('randumb',lig,t),tohum=t)
            if not var('ranpac_'+lig,t):bitir('ranpac_'+lig,ff('ranpac',lig,t),'ridge',tohum=t)
        if not pm and not var('karisik_bizim_'+lig,0):bitir('karisik_bizim_'+lig,ff('bizim',lig,0),karistir=True,bozmalar=(None,))
    log('bitti')
