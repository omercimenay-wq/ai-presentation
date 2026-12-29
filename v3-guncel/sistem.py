"""python sistem.py <veri> <on uc>   Bütün sistem: ortak donmuş ön uç + seçici + yalıtılmış uzmanlar.
Sunum 1'deki dört ağ: (1) sırayla eğitilen normal ağ, (2) öğrenen kontrolcü (eski veri yok / az bellek / bütün veri), (3) bizim seçici, (4) görev etiketi verilen üst sınır.
Görevler sırayla gelir. Her görevden sonra o ana kadarki bütün görevlerin testinde ölçülür. Unutma = son doğruluk - öğrenildiği andaki doğruluk."""
from hazir_ortak import *
import torch.nn as nn,torch.nn.functional as Fn
ad,uc=sys.argv[1],sys.argv[2];o=Oz(ad);k,S=o.k,o.S;YOL=f'sonuc/sistem_{ad}_{uc}.json';t0=time.time();log=lambda *a:print('%5.0f'%(time.time()-t0),*a,flush=True)
IZ=[(i,1) for i in range(12)]          # 12 katmanın parça ortalaması (iç iz)
if uc=='vit':X={q:o.al(q,['son']) for q in ('tr','te')};XS={q:torch.cat([o.al(q,[b]).half() for b in IZ],1) for q in ('tr','te')}
else:
    Z={q:np.load(f'{OZ}{ad}_t3_{q}.npy',mmap_mode='r') for q in ('tr','te')};X={q:torch.from_numpy(np.array(Z[q],dtype='f')) for q in Z};o.y['tr']=o.ak.y[o.ak.tr];XS=X
Y={q:torch.as_tensor(o.y[q]) for q in ('tr','te')};D=X['tr'].shape[1];HU=int(os.environ.get('HU',128 if uc=='vit' else 48));EP=int(os.environ.get('EP',8))
def ag(d,h,c):return nn.Sequential(nn.Linear(d,h),nn.ReLU(),nn.Linear(h,c))
def egit(m,x,y,ep=EP,lr=1e-3,maske=None):
    p=torch.optim.AdamW(m.parameters(),lr=lr,weight_decay=1e-2)
    for e in range(ep):
        for j in torch.randperm(len(x)).split(256):
            c=m(x[j]);c=c if maske is None else c+maske;l=Fn.cross_entropy(c,y[j]);p.zero_grad();l.backward();p.step()
    return m
def matris(tahmin_fn,g,t):   # t. görevden sonra 0..t görevlerinin test doğruluğu
    y=Y['te'];gy=torch.as_tensor(g)[y];r=[]
    for q in range(t+1):j=torch.where(gy==q)[0];r.append(100*(tahmin_fn(j)==y[j]).float().mean().item())
    return r+[None]*(k-1-t)
def ozet(A):son=np.array(A[-1],float);il=np.array([A[q][q] for q in range(k)],float);return dict(ort=son.mean(),unutma=(son-il)[:-1].mean(),matris=A)
R={};DS=XS['tr'].shape[1];PAR=lambda m:sum(p.numel() for p in m.parameters())
BEL={'az':2000}     # az: literatürde yaygın 2.000 görüntülük bellek; esit: bizim tablonun baytı kadar 32x32x3 görüntü (bütün veriden azsa)
e=(DS*(DS+1)//2+S*DS)*4//3072
if e<len(Y['tr']):BEL['esit']=e
KHU=int(os.environ.get('KHU',128));KEP=int(os.environ.get('KEP',5));DEC=os.environ.get('KARAR','ridge' if uc=='vit' else 'lda');LAMB=float(os.environ.get('LAMB','1e-5' if uc=='vit' else '1e-2'))
def egit_ix(m,ix,hy,ep=KEP,maske=None,lr=1e-3):
    """ix: XS['tr'] satırları (tekrar edebilir), hy: görev etiketi"""
    p=torch.optim.AdamW(m.parameters(),lr=lr,weight_decay=1e-2)
    for e in range(ep):
        for j in torch.randperm(len(ix)).split(256):
            c=m((XS['tr'][ix[j]].float()-mS)/sS);c=c if maske is None else c+maske;l=Fn.cross_entropy(c,hy[ix[j]]);p.zero_grad();l.backward();p.step()
    return m
def hepsi(m,X_,mm,ss):
    with torch.inference_mode():return torch.cat([m((q.float()-mm)/ss) for q in X_.split(1024)])
for toh in range(int(os.environ.get('TOH','3'))):
    torch.manual_seed(toh);np.random.seed(toh);g=ortak.Akis(ad,toh).gorev;gt=torch.as_tensor(g);gtr=gt[Y['tr']];sin=[torch.as_tensor(np.where(g==q)[0]) for q in range(k)];yer=torch.zeros(S,dtype=torch.long)
    for q in range(k):yer[sin[q]]=torch.arange(len(sin[q]))
    i0=torch.where(gtr==0)[0];m0,s0=X['tr'][i0].mean(0),X['tr'][i0].std(0)+1e-3;xi=XS['tr'][i0].float();mS,sS=xi.mean(0),xi.std(0)+1e-3;del xi;H=lambda x:(x-m0)/s0
    c=len(sin[0]);uz=[];toplam=k*PAR(ag(D,HU,c));hn=max(8,int((toplam-S)/(D+S+1)));nor=ag(D,hn,S);KN=('yok',)+tuple(BEL);kon={q:ag(DS,KHU,k) for q in KN};bel={q:[] for q in BEL}
    st=Say(S,DS);A={q:[] for q in ('normal','secici','kahin')+tuple('kontrolcu_'+q for q in KN)};GS={q:[] for q in ('secici',)+tuple('kontrolcu_'+q for q in KN)};U_=[]
    for t in range(k):
        j=torch.where(gtr==t)[0];x=H(X['tr'][j]);y=Y['tr'][j];uz.append(egit(ag(D,HU,c),x,yer[y]));egit(nor,x,y)
        gm=torch.full((k,),-1e9);gm[:t+1]=0;egit_ix(kon['yok'],j,gtr,maske=gm)
        for q in BEL:
            if t:p=torch.cat(bel[q]);r=max(1,round(len(j)*min(t,3)/len(p)));ix=torch.cat([j,p.repeat(r)])
            else:ix=j
            egit_ix(kon[q],ix,gtr,maske=gm);n=BEL[q]//(t+1);bel[q]=[b[:n] for b in bel[q]]+[j[torch.randperm(len(j))[:n]]]
        for jj in j.split(1024):st.ekle(XS['tr'][jj].float(),Y['tr'][jj])
        W,b=getattr(st,DEC)(LAMB if st.n.sum()>1.5*DS else max(LAMB,1e-3));b=b.clone();b[st.n==0]=-1e30
        U_.append(sin[t][hepsi(uz[-1],X['te'],m0,s0).argmax(1)]);uc_=torch.stack(U_,1);sk=torch.cat([(q.float()-st.o)@W+b for q in XS['te'].split(1024)]);kn={q:(hepsi(m,XS['te'],mS,sS)+gm).argmax(1) for q,m in kon.items()};no=hepsi(nor,X['te'],m0,s0).argmax(1)
        gy=gt[Y['te']];SE=dict(secici=gt[sk.argmax(1)],**{'kontrolcu_'+q:v for q,v in kn.items()})
        A['normal'].append(matris(lambda j:no[j],g,t));A['kahin'].append(matris(lambda j:uc_[j,gy[j]],g,t))
        for ism,s in SE.items():A[ism].append(matris(lambda j:uc_[j,s[j]],g,t));GS[ism].append([100*(s[gy==q]==q).float().mean().item() for q in range(t+1)]+[None]*(k-1-t))
        log(toh,t,{q:round(float(np.mean([v for v in a[-1] if v is not None])),1) for q,a in A.items()})
    hep=egit_ix(ag(DS,KHU,k),torch.arange(len(gtr)),gtr);s=hepsi(hep,XS['te'],mS,sS).argmax(1)
    r={q:ozet(a) for q,a in A.items()};r.update({f'gorev_{q}':ozet(a) for q,a in GS.items()});r['kontrolcu_hep']=dict(ort=float(np.mean(matris(lambda j:uc_[j,s[j]],g,k-1))),gorev=float(np.mean([100*(s[gy==q]==q).float().mean().item() for q in range(k)])))
    r['parametre']=dict(uzman=toplam,normal=PAR(nor),kontrolcu=PAR(hep),tablo=DS*(DS+1)//2+S*DS);r['secici_uzmansiz']=100*(sk.argmax(1)==Y['te']).float().mean().item();R[toh]=r;json.dump(R,open(YOL,'w'),indent=1)
    log('tohum',toh,{q:(round(v['ort'],1),round(v.get('unutma',0),1)) for q,v in r.items() if isinstance(v,dict) and 'ort' in v},round(r['secici_uzmansiz'],1))
