"""Guclendirilmis egitimsiz yontem (6 sabit arac + sinif ozetleri) ile ayni boyda RanDumb tarzi donusum.
Calistirma: bu dosyayi depodaki experiments/fpr/v2.1 klasorune koy, orada  python guclu_yontem.py
Veri ilk calistirmada veri/ klasorune iner. Ag egitilmez: yalnizca ortalama ve ortak kovaryans hesaplanir.
temiz/gur/parlak/kayma: 15 gorev; az20: gorev basina 20 egitim ornegi; aci5: iki gorev, 5 derece; olcek: 50 gorev."""
from karisim import *
from threadpoolctl import threadpool_limits
from time import process_time as ck
S=[]
for x,y,n,g,s in sources('ana',Path('veri')):
    tr,va=train_test_split(np.arange(n),test_size=.2,stratify=y[:n],random_state=310)
    for j in np.unique(g):
        u=tr[g[tr]==j];w=np.arange(n,len(y));w=w[g[w]==j]
        S.append((x[u].reshape(len(u),-1),y[u],x[w].reshape(len(w),-1)))
k=15;y=np.repeat(np.arange(k),[len(s[2]) for s in S]);X=np.concatenate([s[2] for s in S])
def run(feat,bycls,lam):
    mu=[];own=[];D=None;N=0;R=np.full((k,k),np.nan);t0=ck()
    for t,(x,c,_) in enumerate(S):
        f=feat(x)
        if D is None:D=np.zeros((f.shape[1],)*2)
        for grp in ([f[c==q] for q in np.unique(c)] if bycls else [f]):
            m=grp.mean(0);mu.append(m);own.append(t);D+=(grp-m).T@(grp-m);N+=len(grp)
        C=D/N;C=C+lam*np.trace(C)/len(C)*np.eye(len(C));M=np.array(mu);W=np.linalg.solve(C,M.T)
        ok=y<=t;sc=feat(X[ok])@W-.5*(M*W.T).sum(1)
        p=np.array(own)[sc.argmax(1)]
        R[t,:t+1]=[100*(p[y[ok]==j]==j).mean() for j in range(t+1)]
    F=np.mean([np.nanmax(R[j:,j])-R[-1,j] for j in range(k-1)])
    d=D.shape[0];return R[-1].mean(),F,d*(d+1)//2+len(mu)*d,ck()-t0
def rff(seed,dim,gam):
    r=np.random.default_rng(seed);A=r.normal(0,np.sqrt(2*gam),(64,dim//2))
    return lambda x:np.hstack([np.cos(x@A),np.sin(x@A)])
from deney import bank
from rakip import init,forward,train
A6=['Piksel','Gradyan','Fourier','Yön histogramı','Yerel kontrast','Hellinger']
# tasarimdan: kaydirma/parlakliga duyarsiz olmasi beklenenler (sonuca bakmadan)
DY=['Gradyan','Fourier','Gradyan → Fourier','Kütle merkezine kaydır','Merkezli kosinüs','Kaydır → yön histogramı']
def ops(sel):
    def f(x):
        k_,b=bank(x.reshape(-1,8,8));return np.hstack([b[k_.index(s)] for s in sel])
    return f
def fit(feat,lim=None,seed=0):
    mu=[];task=[];D=0;N=0
    for t,(x,c,_) in enumerate(S):
        if lim:
            ix=np.random.default_rng(seed+23*t).permutation(len(x))[:lim];x=x[ix];c=c[ix]
        f=feat(x)
        for q in np.unique(c):
            g=f[c==q];m=g.mean(0);mu.append(m);task.append((t,q));D=D+(g-m).T@(g-m);N+=len(g)
    C=D/N;C=C+1e-3*np.trace(C)/len(C)*np.eye(len(C))
    if lim:C=.9*C+.1*np.trace(C)/len(C)*np.eye(len(C))
    M=np.array(mu);W=np.linalg.solve(C,M.T);b=.5*(M*W.T).sum(1);T=np.array(task)
    def pred(X):return T[(feat(X)@W-b).argmax(1)]
    return pred
mac=lambda p:np.mean([100*(p[y==j]==j).mean() for j in range(k)])
def cond(seed):
    r=np.random.default_rng(88000+seed);I=X.reshape(-1,8,8)
    return dict(temiz=X,gurultu=np.clip(X+r.normal(0,.15,X.shape),0,1),parlak=np.clip(X+.2,0,1),kayma=np.pad(I[:,:,:-1],((0,0),(0,0),(1,0))).reshape(len(X),-1))
def show(n,L):
    a=np.array(L);print(n,'|',' '.join('%.1f±%.1f'%z for z in zip(a.mean(0),a.std(0,ddof=1))),flush=True)
def load(name):
    o=[]
    for x,y,n,g,s in sources(name,Path('veri')):
        tr,_=train_test_split(np.arange(n),test_size=.2,stratify=y[:n],random_state=310)
        for j in np.unique(g):
            u=tr[g[tr]==j];w=np.arange(n,len(y));w=w[g[w]==j]
            o.append((x[u].reshape(len(u),-1),y[u],x[w].reshape(len(w),-1)))
    return o
def fix(x):
    from scipy.ndimage import shift
    z=np.asarray(x,float).reshape(-1,8,8);z=z-np.minimum(z.min((1,2),keepdims=True),1);s=z.sum((1,2))+1e-9
    a=np.arange(8);cy=np.rint(3.5-(z.sum(2)@a)/s).astype(int);cx=np.rint(3.5-(z.sum(1)@a)/s).astype(int)
    o=np.stack([np.roll(np.roll(q,i,0),j,1) for q,i,j in zip(z,cy,cx)]).reshape(len(z),-1)
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9)*4
D=[('6 dayanikli arac',lambda q:ops(DY)),('RanDumb 304',lambda q:rff(q,304,.1)),('RanDumb 328',lambda q:rff(q,328,.1)),('duzelt+rastgele304',lambda q:(lambda h:lambda x:h(fix(x)))(rff(q,304,.1)))]
with threadpool_limits(2):
    for nm,f in D:
        show(nm+' temiz/gur/parlak/kayma',[[mac((P:=fit(f(q)))(v)[:,0]) for v in cond(q).values()] for q in SEEDS])
        show(nm+' az20',[[mac(fit(f(q),20,q)(X)[:,0])] for q in SEEDS])
        # buyume
        A0=S;cur=[]
        for q in SEEDS:
            r=[]
            for t in range(1,16):
                S=A0[:t];p=fit(f(q))(X[y<t])[:,0];r.append(np.mean([100*(p[y[y<t]==j]==j).mean() for j in range(t)]))
            cur.append(r)
        S=A0;print(nm,'buyume',np.round(np.mean(cur,0),1).tolist(),flush=True)
    for sn in ('aci5','ayni','olcek'):
        S=load(sn);k=len(S);y=np.repeat(np.arange(k),[len(s[2]) for s in S]);X=np.concatenate([s[2] for s in S])
        for nm,f in D:show(sn+' '+nm,[[mac(fit(f(q))(X)[:,0])] for q in SEEDS])
