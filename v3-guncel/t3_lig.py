"""python t3_lig.py <veri> [karistir] [seed=1] [K=698] [olcek=2] [val]
Parça takımı (hazır model yok, ağ eğitimi yok). Büyük boy = altı araçla aynı özellik sayısı (12.576). Alt boylar aynı istatistiğin alt tablosudur.
Ayar: yalnız büzme değeri, doğrulamada. Tasarım CIFAR-10 doğrulamasında seçildi, diğer verilere aynen taşındı."""
from takim3 import *
torch.set_num_threads(int(os.environ.get('IS','2')))
ad=sys.argv[1];KAR='karistir' in sys.argv;SEED=next((int(a[5:]) for a in sys.argv if a.startswith('seed=')),1);TAS=json.load(open('sonuc/t3_tasarim.json'));VAL='val' in sys.argv
for a in sys.argv:
    if a.startswith('olcek='):TAS['olcek']=int(a[6:])
KK=next((int(a[2:]) for a in sys.argv if a.startswith('K=')),698)
isim=f'{ad}{"_kar" if KAR else ""}{"" if SEED==1 else f"_s{SEED}"}{"_val_o%d"%TAS.get("olcek",1) if VAL else ""}';YOL=f'sonuc/t3_{isim}.json';t0=time.time();log=lambda *a:print('%5.0f'%(time.time()-t0),*a,flush=True)
ak=Akis(ad,0,karistir=KAR);AK={t:Akis(ad,t).gorev for t in range(5)};K=KK if ad!='pmnist' else 179
f=Takim3(ak,K,seed=SEED,**TAS);g2=f.g**2;R={};TH={}
class Ist32:
    """f32, tek kopya: 12.576 özellikte bellek ~2 GB"""
    def __init__(s,ak,f):
        s.n=torch.zeros(ak.S);s.G=None;m=0
        for i,(x,y) in enumerate(ak.parca('tr',boy=1500)):
            F=f(x);y=torch.as_tensor(y)
            if s.G is None:D=F.shape[1];s.G=torch.zeros(D,D);s.T=torch.zeros(ak.S,D);s.o=F.mean(0);s.D=D
            F=F-s.o;s.G.addmm_(F.T,F);s.n.index_add_(0,y,torch.ones(len(y)));s.T.index_add_(0,y,F);m+=len(y)
            if i%6==0:log('istatistik',m)
    def lda(s,lams,ix=None):
        T=s.T if ix is None else s.T[:,ix];M=T/s.n[:,None];C=s.G.clone() if ix is None else s.G[ix][:,ix];C.addmm_((M*s.n[:,None]).T,M,alpha=-1);C/=s.n.sum();dg=C.diagonal().mean().item();O=[];on=0
        for l in lams:
            C.diagonal().add_((l-on)*dg);on=l;L=torch.linalg.cholesky(C);W=torch.cholesky_solve(M.T,L);r=M.T-C@W;W+=torch.cholesky_solve(r,L);del L;O.append((W,-.5*(M.T*W).sum(0)))
        return O
S=Ist32(ak,f);log('D',S.D)
BOYLAR=[k for k in (20,50,178,350) if k<K]+[K];ix=lambda k:None if k==K else torch.cat([torch.arange(k*g2),K*g2+torch.arange(k*g2)])
W={k:S.lda(LAM,ix(k)) for k in BOYLAR};del S.G;log('cozuldu')
def tahminle(kume,boz,Ws):
    P={q:[] for q in Ws};Y=[]
    for x,y in ak.parca(kume,boz,boy=1500):
        F=f(x)-S.o;Y.append(y)
        for (k,l),(w,b) in Ws.items():P[k,l].append(((F if ix(k) is None else F[:,ix(k)])@w+b).argmax(1).numpy())
    return {q:np.concatenate(p) for q,p in P.items()},np.concatenate(Y)
P,Y=tahminle('va',None,{(k,l):w for k in BOYLAR for l,w in zip(LAM,W[k])});EN={}
for k in BOYLAR:
    v=[oran(P[k,l],Y,ak.gorev) for l in LAM];i=int(np.argmax(v));EN[k,LAM[i]]=W[k][i];R[str(2*g2*k)]=dict(K=k,lam=LAM[i],dogrulama=v)
log({d:(r['lam'],round(max(r['dogrulama']),2)) for d,r in R.items()})
if VAL:
    json.dump(R,open(YOL,'w'),indent=1);sys.exit()
for b in ([None] if KAR or SEED>1 or ad=='pmnist' else [None,'gurultu','parlak','kayma']):
    P,Y=tahminle('te',b,EN)
    for (k,l),p in P.items():
        r=R[str(2*g2*k)];r[b or 'temiz']=oran(p,Y,ak.gorev);TH[f'{2*g2*k}_{b or "temiz"}']=p.astype(np.uint8)
        if b is None:
            r['sinif']=float(100*(p==Y).mean());r['gorevler']=[oran(p,Y,g) for g in AK.values()] if ad!='pmnist' else [r['temiz']]
            if ad=='cifar100':r['gorev20']=oran(p,Y,ak.gorev20)
    log(b or 'temiz',{d:(round(r[b or 'temiz'],1),round(r['sinif'],1)) for d,r in R.items()});json.dump(R,open(YOL,'w'),indent=1);np.savez_compressed(YOL[:-5]+'.npz',**TH)
log('bitti')
