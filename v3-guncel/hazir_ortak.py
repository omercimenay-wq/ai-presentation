"""Hazır model ligi: herkes AYNI donmuş ViT-B/16'nın çıktısını kullanır. Ağ eğitimi yok, eski görüntü saklanmaz."""
import numpy as np,torch,time,json,os,sys
sys.path.insert(0,'/home/claude/adil')
import ortak
torch.set_num_threads(2)
OZ='/home/claude/adil/ozellik/';AR=('cls','ortalama','sapma','yatay kenar','düşey kenar');LAM=(1e-4,1e-3,1e-2,1e-1,1.)
class Oz:
    """kume: tr | va | te | gurultu | parlak | kayma ; blok: 'son' ya da (katman 0-11, istatistik 0-4)"""
    def __init__(s,ad,n=None):
        s.ad=ad;s.ak=ortak.Akis(ad,0);z=np.load(f'{OZ}{ad}_sira.npz');s.trs,s.alt=z['trs'],z['alt'];n=n or len(np.load(f'{OZ}{ad}_tr_son.npy',mmap_mode='r'));s.n=n
        va=np.zeros(len(s.trs),bool);va[s.ak.va]=True;u=s.trs[:n];s.ix=dict(tr=np.where(~va[u])[0],va=np.where(va[u])[0],te=np.arange(len(s.ak.xt)));s.y=dict(tr=s.ak.y[u[s.ix['tr']]],va=s.ak.y[u[s.ix['va']]],te=s.ak.yt)
        for b in ('gurultu','parlak','kayma','gurultem'):s.ix[b]=np.arange(len(s.alt));s.y[b]=s.ak.yt[s.alt]
        s.S=s.ak.S;s.gorev={t:ortak.Akis(ad,t).gorev for t in range(5)};s.k=s.ak.k
    def al(s,kume,bloklar,j=None):
        d='tr' if kume in ('tr','va') else kume;ix=s.ix[kume] if j is None else s.ix[kume][j];O=[]
        for b in bloklar:
            f=f'{OZ}{s.ad}_{d}_b{b[0]}_{b[1]}.npy' if b!='son' else f'{OZ}{s.ad}_{d}_son.npy'
            if os.path.exists(f):O.append(torch.from_numpy(np.load(f,mmap_mode='r')[ix].astype('f')))
            else:O.append(torch.from_numpy(np.load(f'{OZ}{s.ad}_{d}_ic.npy',mmap_mode='r')[ix,b[0],b[1]].astype('f')))
        return O[0] if len(O)==1 else torch.cat(O,1)
class Say:
    """Artımlı istatistik: sınıf sayısı, sınıf toplamı, ortak ikinci moment. Görüntü saklanmaz."""
    def __init__(s,S,D,dt=torch.float32):s.dt=dt;s.n=torch.zeros(S,dtype=dt);s.T=torch.zeros(S,D,dtype=dt);s.G=torch.zeros(D,D,dtype=dt);s.o=None;s.D=D
    def ekle(s,F,y):
        if s.o is None:s.o=F.mean(0)
        F=(F-s.o).to(s.dt);y=torch.as_tensor(y);s.G.addmm_(F.T,F);s.n.index_add_(0,y,torch.ones(len(y),dtype=s.dt));s.T.index_add_(0,y,F)
    def _coz(s,C,B):
        L=torch.linalg.cholesky(C);X=torch.cholesky_solve(B,L)
        if s.dt==torch.float32:X+=torch.cholesky_solve(B-C@X,L)      # tek adım iyileştirme
        return X
    def lda(s,lam,ix=None,var=None):
        """ortak kovaryans + lam*köşegen (her özelliğin kendi ölçeğine göre büzme)"""
        v=var if var is not None else torch.where(s.n>0)[0];T=s.T[v];C=s.G.clone() if ix is None else s.G[ix][:,ix]
        if ix is not None:T=T[:,ix]
        M=T/s.n[v][:,None];C.addmm_((M*s.n[v][:,None]).T,M,alpha=-1);C/=s.n.sum();d=C.diagonal().clamp_min(1e-12).sqrt();C/=d[:,None];C/=d[None];C.diagonal().add_(lam)
        Z=M/d;W=s._coz(C,Z.T);b=(-.5*(Z.T*W).sum(0)).float();W=(W/d[:,None]).float();B=torch.full((len(s.n),),-1e30);A=torch.zeros(W.shape[0],len(s.n));A[:,v]=W;B[v]=b;return A,B
    def ridge(s,lam):
        """RanPAC/ACIL/LayUP: Gram + lam*I, tek-sıcak hedef, sabit terimli"""
        N=s.n.sum();t=s.T.sum(0);C=s.G.clone();C.addr_(t,t/N,alpha=-1);C.diagonal().add_(lam*C.diagonal().mean().item())
        W=s._coz(C,(s.T-(s.n/N)[:,None]*t[None]).T);return W.float(),((s.n/N)-(t/N)@W).float()
def skor(o,F,o0,Wb):return (F-o0)@Wb[0]+Wb[1]
def say_kur(o,f,kume='tr',boy=2048,sec=None,dt=torch.float32):
    j=np.arange(len(o.ix[kume])) if sec is None else sec;S=None
    for i in range(0,len(j),boy):
        F=f(kume,j[i:i+boy]);S=S or Say(o.S,F.shape[1],dt);S.ekle(F,o.y[kume][j[i:i+boy]])
    return S
def skorla(o,f,S,Ws,kume,boy=2048):
    n=len(o.ix[kume]);O=[[] for _ in Ws]
    for i in range(0,n,boy):
        F=f(kume,np.arange(i,min(i+boy,n)))-S.o
        for q,(W,b) in zip(O,Ws):q.append(F@W+b)
    return [torch.cat(q) for q in O]
def olc(o,P,kume,tohumlar=(0,),k20=False):
    """P: tahmin edilen sınıf. sınıf doğruluğu ve görev seçimi (görevler eşit ağırlıkta)"""
    y=o.y[kume];r=dict(sinif=100*float((P==y).mean()),gorev=[ortak.oran(P,y,o.gorev[t]) for t in tohumlar])
    if k20:r['g20']=ortak.oran(P,y,ortak.Akis(o.ad,0).gorev20)
    return r
