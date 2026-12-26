"""Akış içinde izinli durum sadece M referans ve seçilmiş işlem kimlikleridir."""
from karisim import refs,clock
from deney import bank
from pathlib import Path
from itertools import combinations
from scipy.spatial.distance import cdist
import ctypes as ct
import numpy as np
import os
LIST=[p for size in (1,2,3) for p in combinations(range(40),size)]
IDX=np.array([p+(40,)*(3-len(p)) for p in LIST],np.int32)
lib=Path(__file__).with_name('say.so')
native=None
if lib.exists():
    native=ct.CDLL(str(lib)).tally
    native.restype=None
    native.argtypes=[ct.c_void_p]*3+[ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]

def select(d,y,w):
    d=np.ascontiguousarray(d,np.float32)
    assert d.shape[0]==40 and np.isfinite(d).all()
    y=np.ascontiguousarray(y,np.int32); w=np.ascontiguousarray(w,np.int32)
    out=np.zeros(len(LIST),np.int32)
    if native:
        native(d.ctypes.data,y.ctypes.data,w.ctypes.data,len(y),d.shape[-1],IDX.ctypes.data,len(LIST),out.ctypes.data)
    else:
        for i,q in enumerate(LIST):out[i]=w[sum(d[j] for j in q).argmin(1)==y].sum()
    return LIST[out.argmax()],int(out.max())

def feats(x):
    keys,b=bank(x)
    return keys,[np.ascontiguousarray(u,dtype=np.float32) for u in b]

def metric(a,c,m,leave=0):
    # leave ilk sorgunun ilk referans olduğu hizalı ön ek uzunluğudur.
    if len(a)*len(c)*a.shape[1] < 3000000:
        d=cdist(a,c,'sqeuclidean').astype('f')
    else:
        d=-2*(a@c.T)
        d+=np.einsum('ij,ij->i',a,a)[:,None]
        d+=np.einsum('ij,ij->i',c,c)[None,:]
        np.maximum(d,0,out=d)
    if leave:
        i=np.arange(leave)
        d[i,i]=np.inf
        assert np.isinf(d[i,i]).all()
    return np.sqrt(d.reshape(len(a),-1,m).min(2))

def typical(z):
    s=float(np.median(z))
    if s<1.e-6:s=float(np.median(z[z>1.e-6])) if (z>1.e-6).any() else 1.
    return s

def setup(r,m):
    # Geçici ölçekler yalnızca saklanan referanslardan türetilir.
    keys,fr=feats(r)
    s=fr[1];mad=np.abs(s-s.mean(0)).mean(0)
    weights=np.where(mad>1.e-6,mad,1.)
    fr[1]=s/weights
    return keys,fr,weights

def choice(r,v,m):
    keys,fr,s=setup(r,m)
    t=len(r)//m;L=(t-1)*m;nv=len(v)
    _,fv=feats(v);fv[1]/=s
    own=np.arange(len(r))//m
    ys=np.r_[own[:L],np.full(nv,t-1)]
    weights=np.r_[np.full(L,nv),np.full(nv,m)]
    scale=[];d=[]
    for c,z in zip(fr,fv):
        # Her referansın en yakın görev içi mesafesi de kendisi dışarıda bırakılarak hesaplanır.
        allq=metric(np.vstack([c,z]),c,m,len(r))
        unit=typical(allq[np.arange(len(r)),own])
        scale.append(unit)
        d.append(np.vstack([allq[:L],allq[len(r):]])/unit)
    q=(0,) if t==1 else select(np.stack(d),ys,weights)[0]
    return q,(keys,fr,s,scale),len(ys)

class Secici:
    """Seçim arabiriminde eski eğitim, eski doğrulama veya test girişi yoktur."""
    def __init__(self,m,kind,seed):
        self.m=m;self.kind=kind;self.seed=seed;self.refs=[];self.q=None
    def ekle(self,egitim,dogrulama):
        t=len(self.refs)+1
        start=clock()
        self.refs.append(refs(egitim,self.seed,t,self.m,self.kind))
        r=np.concatenate(self.refs)
        ref_time=clock()-start
        st=clock()
        val=np.random.default_rng(self.seed+803*t).permutation(len(dogrulama))[:self.m]
        self.q,temp,n=choice(r,dogrulama[val],self.m)
        return ref_time,clock()-st,r,temp,n
    def tahmin(self,x):
        if not self.refs:raise ValueError('Önce bir görev ekle.')
        x=np.asarray(x)
        if x.ndim==2:x=x[None,:,:]
        r=np.concatenate(self.refs)
        names,fr,s=setup(r,self.m)
        _,f=feats(x);f[1]/=s
        groups=np.arange(len(r))//self.m
        dist=0
        for j in self.q:
            dd=metric(fr[j],fr[j],self.m,len(r))
            u=typical(dd[np.arange(len(r)),groups])
            dist=dist+metric(f[j],fr[j],self.m)/u
        return dist.argmin(1)

