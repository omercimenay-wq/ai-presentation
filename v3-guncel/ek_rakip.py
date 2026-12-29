"""python ek_rakip.py pmnist | cifar10 | cifar100
1. ligde rakiplerin eksik kalan ayarları. Izgaranın kenarında seçilen ayarlar genişletildi:
FeCAM büzmesi 10'dan sonra 30 ve 100, alt uzay boyu 256'dan sonra 512 ve 1.024. Permuted MNIST'te ikisi de ilk kez koşuyor. Seçim yalnız doğrulamada."""
import sys;ad=sys.argv[1];sys.argv=['x',ad,'--devam']
from ortak import *
t0=time.time();YOL=f'sonuc/{ad}_ek_rakip.json';ak=Akis(ad,0);R={};log=lambda *a:print('%4.0f'%(time.time()-t0),*a,flush=True);nrm=lambda z:z/(z.norm(dim=1,keepdim=True)+1e-9);kok=lambda z:z.clamp_min(0).sqrt()
PM=ad=='pmnist'
def topla(kume,o,alt=None,q=None):
    X,Y=[],[];tut=ak.perm
    if q is not None:ak.perm=[tut[q]]
    for x,y in ak.parca(kume,alt=alt):X.append(on(x,o).flatten(1));Y.append(y%10+10*q if q is not None else y)
    ak.perm=tut;return torch.cat(X),np.concatenate(Y)
def fecam(o,ps,test=True,vn=2000):
    V,yv=topla('va',o,vn);Z=nrm(kok(V));nv=len(yv);yt=None
    if test:T,yt=topla('te',o);Z=torch.cat([Z,nrm(kok(T))]);del T
    S=[torch.zeros(len(Z),ak.S) for _ in ps]
    for q in (range(10) if PM else [None]):
        F,y=topla('tr',o,q=q);F=kok(F)
        for c in np.unique(y):
            g=F[torch.from_numpy(y==c)];m=g.mean(0);u=g-m;C=u.T@u/len(u);d=len(C);v=C.diagonal().mean().item();of=(C.abs().sum()-C.diagonal().abs().sum()).item()/(d*d-d);m=m/(m.norm()+1e-9)
            for i,p in enumerate(ps):
                A=C+p*of;A.diagonal().add_(p*v-p*of+1e-9);s=A.diagonal().sqrt();A=A/s[:,None]/s[None];A.diagonal().add_(1e-5);L=torch.linalg.cholesky(A);S[i][:,c]=(torch.linalg.solve_triangular(L,(Z-m).T,upper=False)**2).sum(0)
            if c%10==9:log('sınıf',int(c)+1)
    P=[s.argmin(1).numpy() for s in S];v=[oran(p[:nv],yv,ak.gorev) for p in P];i=int(np.argmax(v));return v,i,(P[i][nv:],yt)
o='yok' if PM else json.load(open('sonuc/fecam_on.json'));ps=(1.,10.) if PM else (3.,10.,30.) if ad=='cifar10' else (10.,30.,100.)
v,i,(p,yt)=fecam(o,ps,vn=300 if PM else 2000);R['fecam']=dict(on=o,p=ps[i],izgara=ps,dogrulama=v,temiz=oran(p,yt,ak.gorev),sinif=100*float((p==yt).mean()));log(R['fecam']);json.dump(R,open(YOL,'w'),indent=1)
rs=(4,16,64,128,256,512) if PM else (64,128,256,512,1024);en=None
for o in (('yok','kontrast') if PM else ('kontrast','orta')):
    U=[]
    if not PM:F,y=topla('tr',o)
    for t in range(ak.k):
        if PM:u,_=topla('tr',o,q=t)
        else:u=F[torch.from_numpy(ak.gorev[y]==t)]
        U.append(torch.linalg.eigh(u.T@u)[1].flip(1)[:,:rs[-1]].clone())
    def tah(z):
        e=[torch.cat([((z[i:i+4096]@u)**2).cumsum(1)[:,[r-1 for r in rs]] for i in range(0,len(z),4096)]) for u in U];return [torch.stack([q[:,j] for q in e],1).argmax(1).numpy() for j in range(len(rs))]
    ol=lambda q,yy:float(np.mean([100*(q[ak.gorev[yy]==t]==t).mean() for t in range(ak.k)]));V,yv=topla('va',o,1000 if PM else None);w=[ol(q,yv) for q in tah(V)];j=int(np.argmax(w));log('alt uzay',o,w)
    if en is None or w[j]>en[0]:T,yt=topla('te',o);en=(w[j],o,rs[j],ol(tah(T)[j],yt),w)
R['altuzay']=dict(dogrulama=en[0],egri=en[4],izgara=rs,on=en[1],rank=en[2],temiz=en[3]);json.dump(R,open(YOL,'w'),indent=1);log(R['altuzay'])
