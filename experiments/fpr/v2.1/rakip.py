"""Eğitilen karşılaştırmalar. Yönlendirici koduyla ağırlık paylaşmaz."""
from karisim import *
def flat(z):
    return z.reshape(len(z),-1).astype('f')
def init(d,h,k,seed):
    r=np.random.default_rng(seed)
    return [r.normal(0,np.sqrt(2/d),(d,h)).astype('f'),np.zeros(h,'f'),
            r.normal(0,np.sqrt(1/h),(h,k)).astype('f'),np.zeros(k,'f')]
def forward(net,x):
    a,b,c,d=net
    h=np.maximum(x@a+b,0)
    return h,h@c+d
def train(net,x,y,seed):
    rng=np.random.default_rng(seed)
    ema=[np.zeros_like(a) for a in net]
    sq=[np.zeros_like(a) for a in net]
    step=0
    for _ in range(20 if y is None else 16):
        perm=rng.permutation(len(x))
        for lo in range(0,len(x),128):
            ids=perm[lo:lo+128];u=x[ids]
            h,z=forward(net,u)
            if y is None:dz=(z-u)*(2./u.size)
            else:
                dz=np.exp(z-z.max(1,keepdims=True))
                dz/=dz.sum(1,keepdims=True)
                dz[np.arange(len(ids)),y[ids]]-=1
                dz/=len(ids)
            dh=(dz@net[2].T)*(h>0)
            step+=1
            for w,g,m,v in zip(net,(u.T@dh,dh.sum(0),h.T@dz,dz.sum(0)),ema,sq):
                m*=.9;m+=.1*g;v*=.999;v+=.001*(g*g)
                w-=.003*(m/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1.e-8)
    assert all(np.isfinite(z).all() for z in net)
    return net

def experiment(name,root,out,seed,method,m=0):
    batches,tests,src=stream(name,root,seed)
    k=len(batches);d=tests[0].shape[1]**2
    rows=[];mem=[];gates=[];net=None
    archives=[];labels=[]
    evals=list(cases(tests,name,seed))
    for t in range(1,k+1):
        x,_=batches[t-1];batches[t-1]=None;start=clock()
        nr=0;old=0
        if method=='kapi':
            gates.append(train(init(d,16,d,seed+131*t),flat(x),None,seed+13*t))
            par=sum(a.size for e in gates for a in e)
        else:
            z=flat(x)
            if method=='toplu':
                archives.append(z);labels.append(np.full(len(z),t-1))
                a=np.concatenate(archives);b=np.concatenate(labels)
                net=init(d,96,k,seed);old=a.size
            else:
                if net is None:net=init(d,96,k,seed)
                a=z;b=np.full(len(z),t-1)
                if method=='tekrar':
                    if mem:
                        a=np.vstack(mem+[z]);b=np.r_[np.repeat(np.arange(t-1),m),b]
                    mem.append(flat(refs(x,seed,t,m,'ornek')))
                    nr=t*m*d
            net=train(net,a,b,seed+13*t)
            par=sum(w.size for w in net)
        fit=clock()-start
        for sc,ts in evals:
            st=clock()
            test=flat(np.concatenate(ts[:t]))
            if method=='kapi':
                p=np.stack([((forward(e,test)[1]-test)**2).mean(1) for e in gates],1).argmin(1)
            else:p=forward(net,test)[1][:,:t].argmax(1)
            rows.append(row(sc,seed,t,method,'ornek' if m else '-',m,p,ts,src,fit,clock()-st,par,nr,old))
        # Sonraki adımda yalnız güncellenen ağ, varsa M örnek veya izinli arşiv.
        del x,_
        if method!='kapi':del a,b,z
    save(out/f'{name}_{seed}_{method}_{m}.json',rows)

