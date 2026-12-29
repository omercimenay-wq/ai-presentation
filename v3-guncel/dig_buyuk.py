"""python dig_buyuk.py <veri>: 1. ligin eksikleri. FeCAM (sınıfa özel kovaryans) ve görev alt uzayı, ham 32x32x3 piksel (3.072 değer). Yalnız temiz test.
Ayarlar doğrulamada: ön işlem 3 seçenek (CIFAR-10'da seçilir, CIFAR-100'e taşınır), büzme p, alt uzay boyu."""
import sys;ad=sys.argv[1];sys.argv=['x',ad,'--devam']
from ortak import *
t0=time.time();YOL=f'sonuc/{ad}_dig_buyuk.json';ak=Akis(ad,0);A5=[Akis(ad,t).gorev for t in range(3)];R={}
def topla(kume,o,alt=None):
    X,Y=[],[]
    for x,y in ak.parca(kume,alt=alt):X.append(on(x,o).flatten(1));Y.append(y)
    return torch.cat(X),np.concatenate(Y)
f=lambda z:z.clamp_min(0).sqrt();nrm=lambda z:z/(z.norm(dim=1,keepdim=True)+1e-9)
def fecam(o,ps,test=True):
    F,y=topla('tr',o);F=f(F);V,yv=topla('va',o,2000);Z=nrm(f(V));yt=None
    if test:T,yt=topla('te',o);Z=torch.cat([Z,nrm(f(T))])
    S=[torch.zeros(len(Z),ak.S) for _ in ps]
    for c in range(ak.S):
        g=F[torch.from_numpy(y==c)];m=g.mean(0);u=g-m;C=u.T@u/len(u);d=len(C);v=C.diagonal().mean().item();of=(C.abs().sum()-C.diagonal().abs().sum()).item()/(d*d-d);m=m/(m.norm()+1e-9)
        for i,p in enumerate(ps):
            A=C+p*of;A.diagonal().add_(p*v-p*of+1e-9);s=A.diagonal().sqrt();A=A/s[:,None]/s[None];A.diagonal().add_(1e-5);L=torch.linalg.cholesky(A);S[i][:,c]=(torch.linalg.solve_triangular(L,(Z-m).T,upper=False)**2).sum(0)
        if c%10==9:print('%4.0f'%(time.time()-t0),'sınıf',c+1,flush=True)
    P=[s.argmin(1).numpy() for s in S];v=[oran(p[:len(yv)],yv,ak.gorev) for p in P];i=int(np.argmax(v));return v,i,(P[i][len(yv):],yt)
if ad=='cifar10':
    b=[(max(fecam(o,(1.,),False)[0]),o) for o in ON];o=max(b)[1];json.dump(o,open('sonuc/fecam_on.json','w'));ps=(.3,1.,3.,10.,30.);R['on_secim']=b
else:o=json.load(open('sonuc/fecam_on.json'));ps=(1.,3.,10.)
v,i,(p,yt)=fecam(o,ps);R['fecam']=dict(on=o,p=ps[i],dogrulama=v,temiz=oran(p,yt,ak.gorev),dagilim=[oran(p,yt,g) for g in A5],sinif=100*float((p==yt).mean()));print(R,flush=True);json.dump(R,open(YOL,'w'),indent=1)
rs=(4,8,16,32,64,128,256);en=None
for o in ON:
    F,y=topla('tr',o);U=[]
    for t in range(ak.k):u=F[torch.from_numpy(ak.gorev[y]==t)];U.append(torch.linalg.eigh(u.T@u)[1].flip(1)[:,:256])
    def tah(z):e=[((z@u)**2).cumsum(1) for u in U];return [torch.stack([q[:,r-1] for q in e],1).argmax(1).numpy() for r in rs]
    ol=lambda q,yy:float(np.mean([100*(q[ak.gorev[yy]==t]==t).mean() for t in range(ak.k)]));V,yv=topla('va',o);w=[ol(q,yv) for q in tah(V)];j=int(np.argmax(w))
    if en is None or w[j]>en[0]:T,yt=topla('te',o);en=(w[j],o,rs[j],ol(tah(T)[j],yt))
R['altuzay']=dict(dogrulama=en[0],on=en[1],rank=en[2],temiz=en[3]);json.dump(R,open(YOL,'w'),indent=1);print('%4.0f'%(time.time()-t0),R['altuzay'])
