"""Parça takımı tasarım kararları, son tur. Yalnız CIFAR-10 eğitim (10 bin) / doğrulama. Karar formülü: LDA ve ridge aynı istatistikten."""
import sys;from takim3 import *
torch.set_num_threads(2);ak=Akis('cifar10',0);b=dict(sozluk='gabor',beyaz='sabit',e2=.5,pay=True)
for a in sys.argv[1:]:
    t=time.time();k=dict(b);K=400
    for p in a.split(','):
        if p=='temel':continue
        q,v=p.split('=')
        if q=='K':K=int(v)
        elif q in('sozluk','beyaz'):k[q]=v
        elif q in('kok','pay'):k[q]=v=='1'
        elif q in('kare','olcek','izgara'):k[q]=int(v)
        else:k[q]=float(v)
    f=Takim3(ak,K,**k);I=Ist(ak,f,alt=10000);W={('lda',l):I.lda(l) for l in (1e-3,1e-2,1e-1)};W.update({('ridge',l):I.ridge(l) for l in (1e-4,1e-3,1e-2,1e-1)});r={}
    for c,n in ((None,5000),('gurultu',2500)):
        P,Y=tahmin(ak,f,I.o,list(W.values()),'va',alt=n,bozma=c);r[c or 'temiz']={q:(round(float(100*(p==Y).mean()),1),round(oran(p,Y,ak.gorev),1)) for q,p in zip(W,P)}
    for ty in ('lda','ridge'):e=max((q for q in W if q[0]==ty),key=lambda q:r['temiz'][q][1]);print(a,I.D,e,'temiz',r['temiz'][e],'gurultu',r['gurultu'][e],'%.0f sn'%(time.time()-t),flush=True)
