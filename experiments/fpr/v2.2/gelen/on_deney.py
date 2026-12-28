# Unutma mi kalabalik mi: sirayla egitilen, degisen ortak govde + gorev basina baslik
import torch,copy,numpy as np,torch.nn as nn
from karisim import *
torch.set_num_threads(2)
P=[]
for x,y,n,g,s in sources('olcek',Path('veri')):
    for j in np.unique(g):
        u=np.where(g[:n]==j)[0];w=np.arange(n,len(y));w=w[g[w]==j]
        cl=np.unique(y[u]);f=lambda q:torch.tensor(np.searchsorted(cl,y[q]))
        T=lambda q:torch.tensor(x[q].reshape(len(q),-1),dtype=torch.float32)
        P.append((T(u)[:3000],f(u)[:3000],T(w)[:1000],len(cl),s))
src=np.array([p[4] for p in P]);print('kaynak basina gorev',np.bincount(src))
def mk():return nn.Sequential(nn.Linear(64,128),nn.ReLU(),nn.Linear(128,64),nn.ReLU())
@torch.no_grad()
def tr(net,x):return net(x)
def prnt(net,x):
    h=tr(net,x);m=h.mean(0);V=torch.linalg.svd(h-m,full_matrices=False)[2][:8];return m,V
def acc(net,X,pr,true,kind):
    h=tr(net,X);D=[]
    for m,V in pr:
        z=h-m;D.append((z**2).sum(1)-(((z@V.T)**2).sum(1) if kind=='alt' else 0))
    return 100*(torch.stack(D,1).argmin(1)==true).float().mean().item()
def run(ids,seed):
    torch.manual_seed(seed);net=mk();own=[];nets=[]
    for i in ids:
        x,y,_,c,_=P[i];hd=nn.Linear(64,c);opt=torch.optim.Adam([*net.parameters(),*hd.parameters()],1e-3)
        for _ in range(12):
            for b in torch.randperm(len(x)).split(64):
                opt.zero_grad();nn.functional.cross_entropy(hd(net(x[b])),y[b]).backward();opt.step()
        nets.append(copy.deepcopy(net));own.append(prnt(net,x))
    K=len(ids);F=nets[-1];out={}
    for kind in ('ort','alt'):
        R=[]
        for j in range(K-1):
            N=nets[j];X=P[ids[j]][2]
            A=acc(N,X,own[:j+1],j,kind)
            B=acc(N,X,own[:j+1]+[prnt(N,P[i][0]) for i in ids[j+1:]],j,kind)
            C=acc(F,X,own[:j+1],j,kind) if j else 100.
            D=acc(F,X,own,j,kind)
            E=acc(F,X,[prnt(F,P[i][0]) for i in ids],j,kind)
            R.append([A,D,((A-B)+(C-D))/2,((A-C)+(B-D))/2,A-B,A-C,E])
        out[kind]=np.mean(R,0)
    return out
rng=np.random.default_rng(0);S=np.unique(src);res={}
sim=[list(rng.permutation(np.where(src==s)[0])[:5]) for s in S for _ in range(2)]
dif=[[int(rng.choice(np.where(src==s)[0])) for s in rng.permutation(S)[:5]] for _ in range(10)]
for nm,seqs in (('benzer',sim),('farkli',dif)):
    L=[run(q,sd) for q in seqs for sd in (101,102,103)]
    for kind in ('ort','alt'):
        a=np.array([l[kind] for l in L]);sq=a.reshape(len(seqs),3,-1).mean(1)
        print(nm,kind,'n_dizi',len(seqs),'| ilk %.1f son %.1f | KALABALIK %.1f KAYMA %.1f | tek basina kal %.1f kay %.1f | kayit tazelenirse %.1f'%tuple(a.mean(0)),'| dizi ss kal %.1f kay %.1f'%tuple(sq.std(0,ddof=1)[2:4]),'| kayma>kal dizi',int((sq[:,3]>sq[:,2]).sum()),flush=True)
