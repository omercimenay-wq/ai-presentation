"""İkinci hazır ağda (ResNet-50, ImageNet-1K) aynı soru: iç iz, son çıktıdan iyi mi? CIFAR-100, 30.000 eğitim görüntüsü (doğrulama dahil), bütün test."""
from hazir_ortak import *
import gc
boy=[256]*3+[512]*4+[1024]*6+[2048]*3;bas=np.cumsum([0]+boy);A={k:np.load(f'{OZ}rn50_{k}.npy',mmap_mode='r') for k in ('tr','te')};n=len(A['tr']);R={};YOL='sonuc/rn50_cifar100.json';RID=(1e-6,1e-5,1e-4,1e-3,1e-2,1e-1)
class O2:pass
g=Oz('cifar100');o=O2();o.S=100;o.gorev=g.gorev;va=np.zeros(50000,bool);va[g.ak.va]=True;u=g.trs[:n];o.ix=dict(tr=np.where(~va[u])[0],va=np.where(va[u])[0],te=np.arange(10000));o.y=dict(tr=g.ak.y[u[o.ix['tr']]],va=g.ak.y[u[o.ix['va']]],te=g.ak.yt)
def al(k,c,j):d='te' if k=='te' else 'tr';ix=np.sort(o.ix[k][j]);return torch.from_numpy(np.asarray(A[d][ix][:,c],dtype='f'))
t0=time.time();va_g=lambda p,k='va',t=0:ortak.oran(p,o.y[k],o.gorev[t]);print({k:len(v) for k,v in o.ix.items()},flush=True)
def yar(isim,f,tur,L):
    S=say_kur(o,f,boy=1024);en=None
    for l in L:
        W=getattr(S,tur)(l);v=va_g(skorla(o,f,S,[W],'va',1024)[0].argmax(1).numpy())
        if en is None or v>en[0]:en=(v,l,W)
        gc.collect()
    p=skorla(o,f,S,[en[2]],'te',1024)[0].argmax(1).numpy();R[isim]=dict(D=S.D,lam=en[1],dogrulama=en[0],sinif=100*float((p==o.y['te']).mean()),gorev=[va_g(p,'te',t) for t in range(5)]);json.dump(R,open(YOL,'w'),indent=1);print('%4.0f'%(time.time()-t0),isim,S.D,{k:(np.round(v,2).tolist()) for k,v in R[isim].items() if k!='D'},flush=True);del S;gc.collect()
SON=slice(bas[15],bas[16]);son=lambda k,j:al(k,SON,j)
if os.path.exists(YOL) and 'devam' in sys.argv:R=json.load(open(YOL))
else:
    S=say_kur(o,son);M=S.T/S.n[:,None]+S.o;M/=M.norm(dim=1,keepdim=True);F=son('te',np.arange(10000));p=(F/F.norm(dim=1,keepdim=True)@M.T).argmax(1).numpy();R['ncm']=dict(D=2048,sinif=100*float((p==o.y['te']).mean()),gorev=[va_g(p,'te',t) for t in range(5)]);print('ncm',R['ncm'],flush=True)
    yar('slda',son,'lda',LAM);yar('son_ridge',son,'ridge',RID)
    ph=ortak.relu(2048,10000,1);yar('ranpac',lambda k,j:ph(son(k,j)),'ridge',RID)
# her özellik, ilk görevin görüntülerindeki kendi yayılımına bölünür (bloklar çok farklı ölçekte)
i0=np.where(o.gorev[0][o.y['tr']]==0)[0];sd=al('tr',slice(0,bas[16]),i0).std(0)+1e-3;L4=(1e-4,1e-3,1e-2,1e-1)
ik=np.concatenate([np.arange(bas[i],bas[i+1]) for i in (1,2,5,6,11,12,14,15)]);yar('iz_8blok',lambda k,j:al(k,ik,j)/sd[ik],'ridge',L4)
yar('iz_16blok',lambda k,j:al(k,slice(0,bas[16]),j)/sd,'ridge',L4)
