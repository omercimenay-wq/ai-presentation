"""Sabit bölmeler ve değerlendirme. Eğitim tarafına test etiketi verilmez."""
from ek import digits,mnist,small,more
import numpy as np
from scipy.ndimage import zoom,rotate
from sklearn.model_selection import train_test_split
from pathlib import Path
from time import process_time as clock
import csv, json, os
SEN=['ana','ayni','aci45','aci30','aci15','aci5','olcek','az20','az50','bozuk','buyuk']
SEEDS=[101,102,103]
def sources(name,root):
    if name=='ayni' or name.startswith('aci'):
        x,y,n=mnist(root,False,True)
        a=small(x)
        b=a if name=='ayni' else small(rotate(x,int(name[3:]),axes=(1,2),reshape=False,order=1,mode='constant',cval=0))
        for z in (a,b):yield z,y,n,np.zeros(len(y),int),1
        return
    high=name=='buyuk'
    x,y,n=digits()
    if high:x=zoom(x,(1,3.5,3.5),order=1)
    yield x,y,n,y//2,0
    for j in (0,1):
        x,y,n=mnist(root,bool(j),high)
        yield x,y,n,y//2,1+j
    if name=='olcek':
        for j,(x,y) in enumerate(more(root)):
            tr,te=train_test_split(np.arange(len(x)),test_size=.2,stratify=y,random_state=310)
            ids=np.r_[tr,te];f=y[ids]
            yield x[ids],f,len(tr),np.minimum(f,24),3+j

def stream(name,root,seed):
    # Ayrım tarafı eğitim, doğrulama ve test havuzlarını bir kez oluşturur.
    batches=[];tests=[];src=[]
    for x,y,n,g,s in sources(name,root):
        tr,va=train_test_split(np.arange(n),test_size=.2,stratify=y[:n],random_state=310)
        te=np.arange(n,len(y))
        assert len(set(tr)&set(va))==0 and tr.max()<n and va.max()<n
        for j in np.unique(g):
            u=tr[g[tr]==j];v=va[g[va]==j];w=te[g[te]==j]
            if name.startswith('az'):
                k=int(name[2:])
                rng=np.random.default_rng(seed+len(batches)*23)
                u=rng.permutation(u)[:k];v=rng.permutation(v)[:k//4]
            batches.append((x[u].copy(),x[v].copy()));tests.append(x[w].copy());src.append(s)
    assert len(batches)==(2 if name.startswith('aci') or name=='ayni' else 50 if name=='olcek' else 15)
    return batches,tests,np.array(src)

def refs(x,seed,t,m,kind):
    if kind=='ornek':
        ix=np.random.default_rng(seed+311*t).permutation(len(x))[:m]
        return x[ix].copy()
    if len(x)==m:return x.copy()
    from sklearn.cluster import KMeans
    return KMeans(m,n_init=5,random_state=seed+311*t).fit(x.reshape(len(x),-1)).cluster_centers_.reshape(m,*x.shape[1:])

def cases(tests,name,seed):
    if name!='bozuk':
        yield name,tests
        return
    rng=np.random.default_rng(88000+seed)
    yield 'gurultu',[np.clip(a+rng.normal(0,.15,a.shape),0,1) for a in tests]
    yield 'parlak',[np.clip(a+.2,0,1) for a in tests]
    yield 'kayma',[np.pad(a[:,:,:-1],((0,0),(0,0),(1,0))) for a in tests]

def row(sc,seed,t,method,rep,m,pred,tests,src,fit,ev,par,ref,old=0,code=0,ops='',valid=0):
    n=np.array([len(z) for z in tests[:t]],int)
    y=np.repeat(np.arange(t),n)
    assert pred.shape==y.shape and np.min(pred)>=0 and np.max(pred)<t
    hit=pred==y;correct=np.bincount(y[hit],minlength=t)
    wrongsrc=int(sum(src[pred]!=src[y]))
    return dict(senaryo=sc,tohum=seed,t=t,yontem=method,temsil=rep,M=m,n=len(y),dogru=int(hit.sum()),kaynak_hata=wrongsrc,
        gorev_hata=int((~hit).sum())-wrongsrc,egitim_sn=fit,test_sn=ev,parametre=par,referans=ref,arsiv=old,
        toplam=par+ref+old,kod=code,secim=ops,oy_sayisi=valid,adet=n.tolist(),isabet=correct.tolist())

def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows,ensure_ascii=False,allow_nan=False))
    os.replace(tmp,path)
