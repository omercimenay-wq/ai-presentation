"""Örnek ve merkez kolları. Geçmişe erişebilen seçim ayrı bir sınıftadır."""
from karisim import *
from secici import Secici,feats,metric,select,typical
from deney import single

class Arsiv:
    """Yalnız bilgi avantajlı kıyas. Önceki eğitim ve doğrulamaları burada görebilir."""
    def __init__(self):
        self.fx=[];self.fv=[];self.saved=0
    def update(self,x,v,r,m):
        start=clock()
        keys,fr=feats(r)
        self.fx.append(feats(x)[1]);self.fv.append(feats(v)[1])
        self.saved+=x.size+v.size
        t=len(self.fx)
        val=np.repeat(np.arange(t),[len(a[0]) for a in self.fv])
        s=np.concatenate([a[1] for a in self.fx]).std(0)
        s=np.where(s>1.e-10,s,1.);fr[1]=fr[1]/s
        scale=[];scores=[]
        for j,c in enumerate(fr):
            own=[]
            for g,z in enumerate(self.fx):
                u=z[j] if j!=1 else z[j]/s
                own.append(metric(u,c[g*m:(g+1)*m],m).ravel())
            unit=typical(np.concatenate(own));scale.append(unit)
            vs=np.concatenate([a[j] for a in self.fv])
            scores.append(metric(vs if j!=1 else vs/s,c,m)/unit)
        q=(0,) if t==1 else select(np.stack(scores),val,np.ones(len(val)))[0]
        return q,(keys,fr,s,scale),len(val),clock()-start

def decide(x,pack,q,m):
    keys,fr,s,scale=pack
    z=0.
    for j in q:
        scores=[]
        for i in range(0,len(x),1024):
            a=x[i:i+1024]
            u=single(a,j).reshape(len(a),-1).astype('f')
            if j==1:u/=s
            scores.append(metric(u,fr[j],m)/scale[j])
        z=z+np.concatenate(scores)
    return z.argmin(1)

def experiment(name,root,out,seed,kind,m):
    batches,tests,src=stream(name,root,seed)
    evals=list(cases(tests,name,seed))
    router=Secici(m,kind,seed)
    bound=Arsiv() if name=='ana' else None
    rows=[]
    for t in range(1,len(batches)+1):
        x,v=batches[t-1];batches[t-1]=None
        build,choose,r,live,n=router.ekle(x,v)
        assert len(router.refs)==t and r.shape[0]==m*t
        packs=[('arac',router.q,live,build+choose,0,n)]
        if bound is not None:
            q,high,num,sec=bound.update(x,v,r,m)
            packs.append(('arsiv',q,high,build+sec,bound.saved,num))
        for sc,ts in evals:
            inp=np.concatenate(ts[:t])
            start=clock()
            p=metric(inp.reshape(len(inp),-1).astype('f'),r.reshape(len(r),-1).astype('f'),m).argmin(1)
            rows.append(row(sc,seed,t,'piksel',kind,m,p,ts,src,build,clock()-start,0,r.size))
            for meth,q,pack,fit,old,nv in packs:
                start=clock()
                p=decide(inp,pack,q,m)
                duration=clock()-start
                ops=' + '.join(pack[0][j] for j in q)
                rows.append(row(sc,seed,t,meth,kind,m,p,ts,src,fit,duration,0,r.size,old,len(q),ops,nv))
        del x,v,live,packs,pack,r
    save(out/f'{name}_{seed}_{kind}_{m}.json',rows)
