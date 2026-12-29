"""python hazir.py <veri>  Hazır model ligi. Ayarlar yalnız doğrulamada seçilir, test bir kez ölçülür."""
from hazir_ortak import *
ad=sys.argv[1];o=Oz(ad,int(os.environ["N"]) if "N" in os.environ else None);T3=(0,1,2,3,4);KU=['te']+(os.environ['KUME'].split(',') if 'KUME' in os.environ else ['gurultu','parlak','kayma'] if ad=='cifar100' else []);YOL=f"sonuc/hazir_{ad}{os.environ.get('EK','')}.json"
R=json.load(open(YOL)) if os.path.exists(YOL) else {};TH=dict(np.load(YOL[:-5]+'.npz')) if os.path.exists(YOL[:-5]+'.npz') else {}
t0=time.time();log=lambda *a:print('%5.0f'%(time.time()-t0),*a,flush=True)
def yaz(isim,P,**ek):
    r=dict(ek)
    for k,p in P.items():r[k]=olc(o,p,k,T3 if k=='te' else (0,),k20=ad=='cifar100' and k=='te');TH[isim+'_'+k]=p.astype(np.uint8)
    R[isim]=r;json.dump(R,open(YOL,'w'),indent=1);np.savez_compressed(YOL[:-5]+'.npz',**TH);log(isim,{k:(round(r[k]['sinif'],2),[round(v,2) for v in r[k]['gorev']][:3]) for k in P},ek)
son=lambda k,j:o.al(k,['son'],j)
va_g=lambda p:ortak.oran(p,o.y['va'],o.gorev[0]);am=lambda q:q.argmax(1).numpy()
def lda_yarisi(isim,f,lam=LAM,tur='lda',S=None,**ek):
    S=S or say_kur(o,f);W=[getattr(S,tur)(l) for l in lam];v=[va_g(am(q)) for q in skorla(o,f,S,W,'va')];i=int(np.argmax(v));yaz(isim,{k:am(skorla(o,f,S,[W[i]],k)[0]) for k in KU},lam=lam[i],dogrulama=v,ozellik=S.D,**ek);return S
RID=(1e-6,1e-5,1e-4,1e-3,1e-2,1e-1)
def ncm():
    S=say_kur(o,son);M=S.T/S.n[:,None]+S.o;M=(M/M.norm(dim=1,keepdim=True)).float()
    f=lambda k:(lambda F:am(F/F.norm(dim=1,keepdim=True)@M.T))(son(k,None));yaz('ncm',{k:f(k) for k in KU},ozellik=768)
def fecam():
    F,y=son('tr',None),o.y['tr'];Z={k:(lambda q:q/q.norm(dim=1,keepdim=True))(son(k,None)) for k in ['va']+KU};P_=tuple(map(float,os.environ['FP'].split(','))) if 'FP' in os.environ else (.1,.3,1.,3.,10.);D={p:{k:torch.zeros(len(Z[k]),o.S) for k in Z} for p in P_}
    for c in range(o.S):
        g=F[y==c];m=g.mean(0);u=g-m;C=u.T@u/len(u);v=C.diagonal().mean().item();m=m/m.norm()
        for p in P_:
            A=C.clone();A.diagonal().add_(p*v);s=A.diagonal().sqrt();A=A/s[:,None]/s[None];A.diagonal().add_(1e-5);L=torch.linalg.cholesky(A)
            for k in Z:D[p][k][:,c]=(torch.linalg.solve_triangular(L,(Z[k]-m).T,upper=False)**2).sum(0)
    v=[va_g(D[p]['va'].argmin(1).numpy()) for p in P_];p=P_[int(np.argmax(v))];yaz('fecam',{k:D[p][k].argmin(1).numpy() for k in KU},p=p,dogrulama=v,ozellik=768,sayi=o.S*768*769//2)
def altuzay():
    y=o.y['tr'];F=son('tr',None);F=F/F.norm(dim=1,keepdim=True);R_=(8,16,32,64,128,256);res={}
    for t in T3:
        g=o.gorev[t];U=[]
        for q in range(o.k):u=F[torch.from_numpy(g[y]==q)];U.append(torch.linalg.eigh((u.T@u).double())[1].flip(1)[:,:256].float())
        def tah(k,rs):
            z=son(k,None);z=z/z.norm(dim=1,keepdim=True);e=[((z@u)**2).cumsum(1) for u in U];return [torch.stack([q[:,r-1] for q in e],1).argmax(1).numpy() for r in rs]
        ol=lambda p,yy:float(np.mean([100*(p[g[yy]==q]==q).mean() for q in range(o.k)]))
        if t==0:v=[ol(p,o.y['va']) for p in tah('va',R_)];r=R_[int(np.argmax(v))]
        for k in (KU if t==0 else ['te']):res.setdefault(k,dict(gorev=[]))['gorev'].append(ol(tah(k,[r])[0],o.y[k]))
    R['altuzay']=dict(res,rank=r,dogrulama=v,ozellik=768);json.dump(R,open(YOL,'w'),indent=1);log('altuzay',R['altuzay'])
def randumb(D=10000):
    F=son('tr',np.arange(3000));m=F.mean(0);d2=torch.pdist(F-m).pow(2).median().item();en=None;gs=[c/d2 for c in (.03,.06,.12,.25,.5,1.)];al=np.random.default_rng(5).permutation(len(o.ix['tr']))[:15000]
    for g in gs:     # çekirdek genişliği doğrulamada, 4.000 özellikle seçilir
        ph=ortak.rff(768,4000,g,1);f=lambda k,j:ph(son(k,j)-m);S=say_kur(o,f,sec=np.sort(al));v=max(va_g(am(q)) for q in skorla(o,f,S,[S.lda(l) for l in (1e-3,1e-2,1e-1)],'va'));log('gam',g*d2,v);en=max(en or (0,0),(v,g))
    ph=ortak.rff(768,D,en[1],1);lda_yarisi('randumb',lambda k,j:ph(son(k,j)-m),gam=en[1]*d2)
def ranpac(D=10000):
    ph=ortak.relu(768,D,1);lda_yarisi('ranpac',lambda k,j:ph(son(k,j)),RID,'ridge')
def layup():lda_yarisi('layup',lambda k,j:o.al(k,[(i,0) for i in range(6,11)]+['son'],j),RID,'ridge')
def slda():lda_yarisi('slda',son)
B=lambda k,a:[(i-1,a) for i in k]
def iz(isim,b,lam=(1e-3,1e-2,1e-1)):import gc;lda_yarisi(isim,lambda k,j:o.al(k,b,j),lam);gc.collect()
L4=(1e-4,1e-3,1e-2,1e-1)
def iciz():iz('iciz',B(range(1,13),1),L4)            # bizim: 12 katmanın hepsinde parça ortalaması (katman seçimi yok)
def iz_cls12():iz('iz_cls12',B(range(1,12),0)+['son'],L4)
def iz_son8():iz('iz_son8',B(range(5,13),1),L4)
def iz_ort12():iz('iz_ort12',B([12],1),L4)
def iz_cls8():iz('iz_cls8',B(range(5,12),0)+['son'])
def iz_ort6():iz('iz_ort6',B(range(7,13),1))
def _r(isim,b):import gc;lda_yarisi(isim,lambda k,j:o.al(k,b,j),RID,'ridge');gc.collect()
def iciz_r():_r('iciz_r',B(range(1,13),1))         # bizim son hali: 12 katmanın parça ortalaması + tek formül (ridge)
def son_r():_r('son_r',['son'])
def ort12_r():_r('ort12_r',B([12],1))
def cls12_r():_r('cls12_r',B(range(1,12),0)+['son'])
def ncm_iz():
    b=B(range(1,13),1);S=say_kur(o,lambda k,j:o.al(k,b,j));M=(S.T/S.n[:,None]+S.o);M=M/M.norm(dim=1,keepdim=True);yaz('ncm_iz',{k:np.concatenate([am(F/F.norm(dim=1,keepdim=True)@M.T) for F in (o.al(k,b,np.arange(i,min(i+2048,len(o.ix[k])))) for i in range(0,len(o.ix[k]),2048))]) for k in KU},ozellik=S.D)
def tek_blok():
    """12 katman x 5 istatistik: her birinin tek başına görev seçimi (doğrulama)."""
    M=np.zeros((12,5))
    for i in range(12):
        for j in range(5):
            f=lambda k,q:o.al(k,[(i,j)],q);S=say_kur(o,f);M[i,j]=max(va_g(am(q)) for q in skorla(o,f,S,[S.lda(l) for l in (1e-3,1e-2,1e-1)],'va'))
        log(i,M[i].round(1))
    R['tek_blok']=M.tolist();json.dump(R,open(YOL,'w'),indent=1)
if __name__=='__main__':
    for a in sys.argv[2:]:log('>>',a);globals()[a]()
