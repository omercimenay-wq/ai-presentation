"""Adil yarış: veri, ön işlem, araçlar, istatistikler. Ağ eğitimi yok."""
import numpy as np,torch,pickle,hashlib,gzip,time,sys,json,os
torch.set_num_threads(2)
from pathlib import Path
KOK=Path(os.environ.get('VERI','/mnt/user-data/uploads'))
MD5={'train-images':'6bbc9ace898e44ae57da46a324031adb','train-labels':'a25bea736e30d166cdddb491f175f624','c100_train':'16019d7e3df5f24257cddd939b257f8d','c100_test':'f0ef6b0ae62326f3e7ffdfab6717acfc',
 'b1':'c99cafc152244af753f735de768cd75f','b2':'d4bba439e000b95fd0a9bffe97cbabec','b3':'54ebc095f3ab1f0389bbae665268c751','b4':'634d18415352ddfa80567beed471001a','b5':'482c414d41f54cd18b22e5b47cb7c3cb','bt':'40351d587109b95175f43aff81a1287e'}
def bul():
    c=Path(__file__).parent/'sonuc'/'dosyalar.json'
    if c.exists():return json.load(open(c))
    ters={v:k for k,v in MD5.items()};o={}
    for p in KOK.iterdir():
        if p.is_file() and p.stat().st_size>5e4:
            h=hashlib.md5(open(p,'rb').read()).hexdigest()
            if h in ters:o[ters[h]]=str(p)
    assert set(o)==set(MD5),set(MD5)-set(o);json.dump(o,open(c,'w'));return o
def mnist():
    d=bul();x=np.fromfile(d['train-images'],np.uint8)[16:].reshape(-1,1,28,28);y=np.fromfile(d['train-labels'],np.uint8)[8:].astype(int)
    r=Path('/home/claude/temiz/veri');xt=np.frombuffer(gzip.open(r/'t10k-images-idx3-ubyte.gz').read(),np.uint8)[16:].reshape(-1,1,28,28);yt=np.frombuffer(gzip.open(r/'t10k-labels-idx1-ubyte.gz').read(),np.uint8)[8:].astype(int)
    assert len(x)==len(y)==60000 and len(xt)==len(yt)==10000;return x,y,xt,yt
def cifar(k):
    d=bul();L=lambda n:pickle.load(open(d[n],'rb'),encoding='bytes')
    if k==10:
        b=[L(f'b{i}') for i in range(1,6)];x=np.concatenate([q[b'data'] for q in b]);y=np.concatenate([q[b'labels'] for q in b]);t=L('bt');xt,yt=t[b'data'],np.array(t[b'labels'])
    else:a,t=L('c100_train'),L('c100_test');x,y,xt,yt=a[b'data'],np.array(a[b'fine_labels']),t[b'data'],np.array(t[b'fine_labels'])
    assert len(x)==50000 and len(xt)==10000 and (np.bincount(y)==50000//k).all();return x.reshape(-1,3,32,32),y,xt.reshape(-1,3,32,32),yt
_v={}
class Akis:
    """parça parça (görüntü, sınıf, görev). sınıf numarası bütün görevler içinde tektir."""
    def __init__(s,ad,tohum,karistir=False,lim=None):
        s.ad=ad;s.tohum=tohum
        if ad not in _v:_v.clear();_v[ad]=mnist() if ad=='pmnist' else cifar(int(ad[5:]))
        x,y,xt,yt=_v[ad];p=np.random.default_rng(2026).permutation(len(x));n=len(x)//10;s.va=np.sort(p[:n]);s.tr=np.sort(p[n:])
        s.x,s.y,s.xt,s.yt=x,y,xt,yt;s.C,s.H=x.shape[1],x.shape[2];r=np.random.default_rng(500+tohum)
        if lim:s.tr=np.sort(np.concatenate([r.permutation(s.tr[y[s.tr]==c])[:lim] for c in np.unique(y)]))
        if ad=='pmnist':
            s.k=10;s.S=100;s.perm=[np.arange(784)]+[r.permutation(784) for _ in range(9)];s.gorev=np.arange(100)//10
        else:
            q=int(ad[5:]);s.k=5 if q==10 else 10;s.S=q;sira=np.arange(q) if tohum==0 else r.permutation(q);s.gorev=np.empty(q,int);s.gorev[sira]=np.arange(q)//(q//s.k);s.gorev20=None
            if q==100:s.gorev20=np.empty(q,int);s.gorev20[sira]=np.arange(q)//5
            s.perm=[np.random.default_rng(77).permutation(s.H**2)] if karistir else [None]
    def etiket(s,kume):
        y=s.y[s.tr] if kume=='tr' else s.y[s.va] if kume=='va' else s.yt
        return np.concatenate([10*t+y for t in range(10)]) if s.ad=='pmnist' else y
    def parca(s,kume,bozma=None,boy=2048,alt=None):
        X,ix=(s.x,s.tr) if kume=='tr' else (s.x,s.va) if kume=='va' else (s.xt,np.arange(len(s.xt)))
        Y=s.y if kume!='te' else s.yt;r=np.random.default_rng(9000+s.tohum)
        if alt:ix=np.sort(np.random.default_rng(3).permutation(ix)[:alt])
        for t,p in enumerate(s.perm):
            for i in range(0,len(ix),boy):
                j=ix[i:i+boy];z=X[j].astype(np.float32)/255
                if bozma=='gurultu':z=np.clip(z+r.normal(0,.1,z.shape).astype('f'),0,1)
                if bozma=='parlak':z=np.clip(z+.1,0,1)
                if bozma=='kayma':
                    o=np.zeros_like(z);d=r.integers(0,4,len(z))
                    for q,(a,b) in enumerate(((0,2),(0,-2),(2,0),(-2,0))):
                        m=d==q;h=s.H;o[m,:,max(a,0):h+min(a,0),max(b,0):h+min(b,0)]=z[m][:,:,max(-a,0):h+min(-a,0),max(-b,0):h+min(-b,0)]
                    z=o
                if p is not None:z=z.reshape(len(z),s.C,-1)[:,:,p].reshape(z.shape)
                yield torch.from_numpy(np.ascontiguousarray(z)),(10*t+Y[j] if s.ad=='pmnist' else Y[j])
# ---------- ön işlem
def kucult(x):                      # alan ortalamasıyla 8x8, MNIST'in eski kodundaki ile aynı kural
    h=x.shape[-1];e=np.arange(9)*h/8;z=np.arange(h);a=np.maximum(0,np.minimum(e[1:,None],z[None]+1)-np.maximum(e[:-1,None],z[None]))/(h/8);a=torch.tensor(a,dtype=torch.float32);return a@x@a.T
def on(x,tur):
    if tur=='yok':return x
    h=x.shape[-1];z=x-x.amin((1,2,3),keepdim=True)
    if tur=='orta':
        g=z.sum(1);s=g.sum((1,2))+1e-9;a=torch.arange(h,dtype=torch.float32)
        cy=torch.round((h-1)/2-(g.sum(2)@a)/s).long();cx=torch.round((h-1)/2-(g.sum(1)@a)/s).long();i=torch.arange(h)
        iy=(i[None]-cy[:,None])%h;ix=(i[None]-cx[:,None])%h;b=torch.arange(len(z))[:,None,None]
        z=z.permute(0,2,3,1)[b,iy[:,:,None],ix[:,None,:]].permute(0,3,1,2)
    return z/(z.flatten(1).norm(dim=1)[:,None,None,None]+1e-9)*h/2
ON=('yok','kontrast','orta')
# ---------- altı araç (deney.py ile birebir aynı tanım, topluca hesaplanır)
def araclar(x,ayri=False):
    B,C,H,_=x.shape;u=x.reshape(B*C,H,H).double();h=H//2
    gr=lambda a:torch.gradient(a,dim=(1,2));fr=lambda a:torch.log1p(torch.fft.rfft2(a).abs())
    dy,dx=gr(u);g=torch.hypot(dy,dx);s=u.sum((1,2));a=torch.arange(H,dtype=torch.float64);ok=s>1e-10
    ky=torch.where(ok,h-.5-(u.sum(2)@a)/s.clamp_min(1e-10),torch.zeros((),dtype=torch.float64));kx=torch.where(ok,h-.5-(u.sum(1)@a)/s.clamp_min(1e-10),torch.zeros((),dtype=torch.float64))
    A=lambda k:(1-(a[None,None]-(a[None,:,None]-k[:,None,None])).abs()).clamp_min(0)
    c=A(ky)@u@A(kx).transpose(1,2);m=u-u.mean((1,2),keepdim=True);m=m/m.flatten(1).norm(dim=1).clamp_min(1e-9)[:,None,None]
    ey,ex=gr(c);b=((torch.atan2(ey,ex)%np.pi)*8/np.pi).long()%8;mg=torch.hypot(ex,ey)
    o=torch.stack([((b==i)*mg).reshape(-1,2,h,2,h).sum((2,4)) for i in range(8)],1)
    L=[z.reshape(B,-1).float() for z in (g,fr(u),fr(g),c,m,o)]
    return L if ayri else torch.cat(L,1)
ARAC=['Gradyan','Fourier','Gradyan → Fourier','Kütle merkezine kaydır','Merkezli kosinüs','Kaydır → yön histogramı']
piksel=lambda x:x.flatten(1)
def rff(d,D,gam,tohum):
    W=torch.from_numpy(np.random.default_rng(tohum).normal(0,np.sqrt(2*gam),(d,D//2)).astype('f'))
    def f(x):
        z=x.flatten(1)@W;return torch.cat([z.cos(),z.sin()],1)
    return f
def relu(d,D,tohum):
    W=torch.from_numpy(np.random.default_rng(tohum).normal(0,1,(d,D)).astype('f'));return lambda x:(x.flatten(1)@W).clamp_min(0)
# ---------- istatistik
LAM=(1e-4,1e-3,1e-2,1e-1,1.)
class Ist:
    def __init__(s,ak,f,kume='tr',alt=None):
        s.n=torch.zeros(ak.S,dtype=torch.float64);s.G=None
        for x,y in ak.parca(kume,alt=alt):
            F=f(x);y=torch.as_tensor(y)
            if s.G is None:D=F.shape[1];s.G=torch.zeros(D,D,dtype=torch.float64);s.T=torch.zeros(ak.S,D,dtype=torch.float64);s.o=F.mean(0)
            F=F-s.o;s.G+=F.T@F;s.n.index_add_(0,y,torch.ones(len(y),dtype=torch.float64));s.T.index_add_(0,y,F.double())
        s.D=D
    def lda(s,lam):
        M=s.T/s.n[:,None];C=s.G-(M*s.n[:,None]).T@M;C/=s.n.sum();C.diagonal().add_(lam*C.diagonal().mean().item());L=torch.linalg.cholesky(C);del C
        W=torch.cholesky_solve(M.T,L);return W.float(),(-.5*(M.T*W).sum(0)).float()
    def ridge(s,lam):               # sabit terimli ridge, tek-sıcak hedef
        N=s.n.sum();t=s.T.sum(0);C=s.G-torch.outer(t,t)/N;C.diagonal().add_(lam*C.diagonal().mean().item());L=torch.linalg.cholesky(C);del C
        W=torch.cholesky_solve((s.T-(s.n/N)[:,None]*t[None]).T,L);return W.float(),((s.n/N)-(t/N)@W).float()
def tahmin(ak,f,o,Ws,kume,bozma=None,alt=None):
    P=[[] for _ in Ws];Y=[]
    for x,y in ak.parca(kume,bozma,alt=alt):
        F=f(x)-o;Y.append(y)
        for q,(W,b) in zip(P,Ws):q.append((F@W+b).argmax(1).numpy())
    return [np.concatenate(q) for q in P],np.concatenate(Y)
def oran(p,y,g):                    # görevler eşit ağırlıkta
    a,b=g[p],g[y];return float(np.mean([100*(a[b==t]==t).mean() for t in np.unique(g)]))
