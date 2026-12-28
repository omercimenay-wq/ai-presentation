"""Bizim yontem (6 sabit arac + sinif ozetleri) ile alti egitimsiz rakip: NCM, SLDA, FeCAM, alt uzay, RanPAC/ACIL, RanDumb/KLDA.
Rakipler makaledeki fikre gore kurulan sade surumlerdir, yazarlarin kodu degildir; ayarlari temiz testte onlarin lehine secilir.
Calistirma: depodaki experiments/fpr/v2.1 klasorune koy, orada  python egitimsiz_rakipler.py"""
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
def data(lim=None,seed=0):
    for t,(x,c,_) in enumerate(S):
        if lim:
            ix=np.random.default_rng(seed+23*t).permutation(len(x))[:lim];x=x[ix];c=c[ix]
        yield t,x.astype(float),c
def ncm(lim,seed,p=None):
    M=[];T=[]
    for t,x,c in data(lim,seed):
        for q in np.unique(c):M.append(x[c==q].mean(0));T.append(t)
    M=np.array(M);T=np.array(T);return lambda X:T[(X@M.T-.5*(M*M).sum(1)).argmax(1)]
def slda(lim,seed,p=None):
    P=fit(lambda x:x,lim,seed);return lambda X:P(X)[:,0]
def lda(f):
    def g(lim,seed,p=None):
        P=fit(f(seed),lim,seed);return lambda X:P(X)[:,0]
    return g
def fecam(lim,seed,p):          # sinif basina kovaryans, buzme, kovaryans normalizasyonu, Tukey
    tk=lambda x:np.sqrt(np.maximum(x,0));L=[]
    for t,x,c in data(lim,seed):
        for q in np.unique(c):
            g=tk(x[c==q]);m=g.mean(0);C=np.cov(g.T,bias=True);d=len(C);v=np.trace(C)/d;off=np.abs(C[~np.eye(d,dtype=bool)]).mean()
            C=C+p*v*np.eye(d)+p*off*(1-np.eye(d));s=np.sqrt(np.diag(C));C=C/s[:,None]/s[None]
            L.append((t,m,np.linalg.inv(C+1e-6*np.eye(d))))
    def f(X):
        X=tk(X);D=[]
        n=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Z=X/n
        for t,m,A in L:
            r=Z-m/(np.linalg.norm(m)+1e-9);D.append(((r@A)*r).sum(1))
        return np.array([l[0] for l in L])[np.argmin(D,0)]
    return f
def alt(lim,seed,p):            # gorev basina alt uzay (Oja 1983; Alshoibi ve Khan'daki karar kurali)
    U=[]
    for t,x,c in data(lim,seed):U.append(np.linalg.svd(x,full_matrices=False)[2][:p])
    return lambda X:np.argmax([((X@u.T)**2).sum(1) for u in U],0)
def ridge(lim,seed,p,d=304):    # RanPAC / ACIL: rastgele izdusum + ReLU + kapali bicim ridge
    W=np.random.default_rng(seed).normal(size=(64,d));f=lambda x:np.maximum(x@W,0)
    G=np.zeros((d,d));C=[];T=[]
    for t,x,c in data(lim,seed):
        h=f(x);G+=h.T@h
        for q in np.unique(c):C.append(h[c==q].sum(0));T.append(t)
    B=np.linalg.solve(G+p*np.eye(d),np.array(C).T);T=np.array(T);return lambda X:T[(f(X)@B).argmax(1)]
M=[('NCM piksel',ncm,[0]),('SLDA piksel',slda,[0]),('FeCAM tarzi',fecam,[.03,.1,.3,1,3]),('Alt uzay',alt,[4,8,12,16,24]),('RanPAC/ACIL tarzi',ridge,[1e-2,1,10,100]),
   ('RanDumb/KLDA tarzi',lda(lambda q:rff(q,304,.1)),[0]),('Bizim',lda(lambda q:ops(DY)),[0])]
best={}
with threadpool_limits(2):
    for nm,g,G in M:
        a=[(np.mean([mac(g(None,q,p)(X)) for q in SEEDS[:1]]),p) for p in G];best[nm]=max(a)[1];print(nm,'ayar',[(round(u,1),p) for u,p in a],flush=True)
        show(nm+' temiz/gur/parlak/kayma',[[mac((P:=g(None,q,best[nm]))(v)) for v in cond(q).values()] for q in SEEDS])
        show(nm+' az20',[[max(mac(g(20,q,p)(X)) for p in G)] for q in SEEDS])
    for sn in ('aci5','olcek'):
        S=load(sn);k=len(S);y=np.repeat(np.arange(k),[len(s[2]) for s in S]);X=np.concatenate([s[2] for s in S])
        for nm,g,G in M:show(sn+' '+nm,[[mac(g(None,q,best[nm])(X))] for q in SEEDS])
