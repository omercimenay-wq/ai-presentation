"""python kiyas.py <veri> <uc>: kıyas çizgisi olan, bütün veriyi saklayıp eğitilen kontrolcüye hakkını verelim.
Girdi (son çıktı / iz), etiket (görev / sınıf) ve dönem sayısı doğrulamada seçilir. Sürekli öğrenme değildir."""
from hazir_ortak import *
import torch.nn as nn,torch.nn.functional as Fn
ad,uc=sys.argv[1],sys.argv[2];o=Oz(ad);t0=time.time();YOL=f'sonuc/kiyas_{ad}_{uc}.json';R={};EP=int(os.environ.get('EP',12))
IZ=[(i,1) for i in range(12)]
if uc=='vit':G={'son':{q:o.al(q,['son']).half() for q in ('tr','va','te')},'iz':{q:torch.cat([o.al(q,[b]).half() for b in IZ],1) for q in ('tr','va','te')}}
else:
    A=np.load(f'{OZ}{ad}_t3_tr.npy',mmap_mode='r');y=o.ak.y[o.ak.tr];p=np.random.default_rng(1).permutation(len(A));G={'parca':dict(tr=torch.from_numpy(np.array(A[np.sort(p[4500:])])),va=torch.from_numpy(np.array(A[np.sort(p[:4500])])),te=torch.from_numpy(np.array(np.load(f'{OZ}{ad}_t3_te.npy',mmap_mode='r'))))};o.y=dict(tr=y[np.sort(p[4500:])],va=y[np.sort(p[:4500])],te=o.ak.yt)
def tah(m,X,mm,ss):
    with torch.inference_mode():return torch.cat([m((q.float()-mm)/ss) for q in X.split(1024)]).argmax(1).numpy()
def uzmanlar(g,toh):          # sistem.py'deki uzmanların aynısı: her biri yalnız kendi görevinde eğitilir
    X=G['son' if uc=='vit' else 'parca'];HU=128 if uc=='vit' else 48;torch.manual_seed(100+toh);O=[];gt=g[o.y['tr']];i0=torch.from_numpy(np.where(gt==0)[0]);x0=X['tr'][i0].float();mm,ss=x0.mean(0),x0.std(0)+1e-3
    for q in range(o.k):
        S_=np.where(g==q)[0];yer=np.full(o.S,-1);yer[S_]=np.arange(len(S_));i=torch.from_numpy(np.where(gt==q)[0]);y=torch.as_tensor(yer[o.y['tr'][i.numpy()]]);m=nn.Sequential(nn.Linear(X['tr'].shape[1],HU),nn.ReLU(),nn.Linear(HU,len(S_)));p=torch.optim.AdamW(m.parameters(),lr=1e-3,weight_decay=1e-2)
        for e in range(8):
            for j in torch.randperm(len(i)).split(256):l=Fn.cross_entropy(m((X['tr'][i[j]].float()-mm)/ss),y[j]);p.zero_grad();l.backward();p.step()
        O.append(S_[tah(m,X['te'],mm,ss)])
    return np.stack(O,1)
for toh in range(3):
    g=o.gorev[toh] if toh in o.gorev else ortak.Akis(ad,toh).gorev;en=None;UZ=uzmanlar(g,toh);yt=o.y['te']
    for a,X in G.items():
        s=X['tr'][:5000].float();mm,ss=s.mean(0),s.std(0)+1e-3
        for et in ('gorev','sinif'):
            torch.manual_seed(toh);C=o.k if et=='gorev' else o.S;m=nn.Sequential(nn.Dropout(.1),nn.Linear(X['tr'].shape[1],256),nn.ReLU(),nn.Dropout(.3),nn.Linear(256,C));y=torch.as_tensor(g[o.y['tr']] if et=='gorev' else o.y['tr']);n=len(y);T=EP*(n//256+1);opt=torch.optim.AdamW(m.parameters(),lr=1e-3,weight_decay=.05);sch=torch.optim.lr_scheduler.OneCycleLR(opt,2e-3,total_steps=T)
            cev=(lambda q:q) if et=='gorev' else (lambda q:g[q])
            for e in range(EP):
                m.train()
                for j in torch.randperm(n).split(256):l=Fn.cross_entropy(m((X['tr'][j].float()-mm)/ss),y[j]);opt.zero_grad();l.backward();opt.step();sch.step()
            m.eval();ol=lambda k:float(np.mean([100*(cev(tah(m,X[k],mm,ss))[g[o.y[k]]==t]==t).mean() for t in range(o.k)]));v,te=ol('va'),ol('te');print('%4.0f'%(time.time()-t0),toh,a,et,round(v,2),round(te,2),flush=True)
            s_=cev(tah(m,X['te'],mm,ss));c_=UZ[np.arange(len(yt)),s_];son=float(np.mean([100*(c_[g[yt]==t]==yt[g[yt]==t]).mean() for t in range(o.k)]))
            if en is None or v>en[0]:en=(v,te,a,et,son)
    R[toh]=dict(dogrulama=en[0],gorev=en[1],girdi=en[2],etiket=en[3],ort=en[4]);json.dump(R,open(YOL,'w'),indent=1)
