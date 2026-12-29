"""python -I yazar_kod.py fecam|ranpac|layup|randumb|iciz_layup
2. lig, Split CIFAR-100: rakiplerin karar adımı YAZARLARIN KENDİ KODUYLA. Girdi, herkese verdiğimiz aynı donmuş ViT çıktısı (45.000 eğitim, 10.000 test).
İşlevler yazar depolarındaki dosyalardan okunur, değiştirilmez:
  FeCAM  github.com/dipamgoswami/FeCAM   FeCAM_vit_cifar100.py : shrink_cov, normalize_cov, _mahalanobis
  RanPAC github.com/RanPAC/RanPAC        RanPAC.py             : optimise_ridge_parameter (son çözüm satırı da aynı)
  LayUP  github.com/ky-ah/LayUP          src/modules/ridge.py  : Ridge sınıfı (öntanımlı ayarlar)
  RanDumb github.com/drimpossible/RanDumb src/legacy_model.py  : SLDA sınıfı + RBFSampler
RanPAC ve LayUP görevleri sırayla işler ama son ağırlık yalnız biriken toplamlara ve son görevde seçilen lambdaya bağlıdır. Bu yüzden ilk dokuz görevin toplamı doğrudan alınır, son görev yazar koduyla işlenir. Sonuç aynıdır.
iciz_layup: LayUP'ın kodu hiç değişmeden, girdi olarak bizim iç iz (12 katmanın parça ortalaması) verilir."""
import sys,os,ast,time,json;K='/home/claude/adil';A='/home/claude/yazar/';sys.path.insert(0,K);os.chdir(K);NE=sys.argv[1];sys.argv=['x','cifar100']
from hazir_ortak import *
import torch.nn.functional as F,logging
t0=time.time();log=lambda *a:print('%4.0f'%(time.time()-t0),*a,flush=True);o=Oz('cifar100');ytr,yte=torch.as_tensor(o.y['tr']).long(),o.y['te'];son=(ytr>=90);tek=lambda y:F.one_hot(y,100).float()
def islev(yol,adlar,ek):
    """dosyadan yalnız adı verilen işlevleri/sınıfları olduğu gibi alır"""
    t=ast.parse(open(A+yol).read());T=ast.Module([n for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in adlar],[]);d=dict(ek);exec(compile(T,yol,'exec'),d);return d
def yaz(p,**k):
    Y='sonuc/yazar_kod.json';R=json.load(open(Y)) if os.path.exists(Y) else {};p=np.asarray(p);R[NE]=dict(sinif=100*float((p==yte).mean()),gorev=[ortak.oran(p,yte,o.gorev[t]) for t in range(5)],**k);json.dump(R,open(Y,'w'),indent=1);np.savez_compressed(f'sonuc/yazar_{NE}.npz',p=p.astype(np.uint8));log(NE,R[NE])
al=lambda k,b:o.al(k,b)
if NE=='fecam':
    inv,hz=np.linalg.pinv,{}
    def pinv(c):                      # yalnız hız: aynı matrisin tersi her test yığınında yeniden hesaplanmasın
        if id(c) not in hz:hz[id(c)]=inv(c)
        return hz[id(c)]
    d=islev('FeCAM/FeCAM_vit_cifar100.py',('shrink_cov','normalize_cov','_mahalanobis'),dict(np=np));np.linalg.pinv=pinv
    X=F.normalize(al('tr',['son'])).numpy();T=F.normalize(al('te',['son'])).numpy();ort,kov=[],[]
    for i in range(100):m=(ytr==i).numpy();ort.append(np.mean(X[m],axis=0));kov.append(d['shrink_cov'](np.cov(X[m].T)))
    N=d['normalize_cov'](kov);P=[]
    for i in range(0,len(T),512):
        z=T[i:i+512];P.append(np.argmin(np.array([d['_mahalanobis'](z-ort[c],N[c]) for c in range(100)]).T,axis=1))
        if i==0:log('ilk yığın')
    yaz(np.concatenate(P))
if NE=='ranpac':
    M=10000;torch.manual_seed(1);W=torch.randn(768,M);H=lambda k:F.relu(al(k,['son'])@W);j=torch.nonzero(son)[:,0];j=j[torch.randperm(len(j))];X=H('tr')
    f=islev('RanPAC/RanPAC.py',('optimise_ridge_parameter',),dict(torch=torch,np=np,F=F,logging=logging))['optimise_ridge_parameter'];G=X.T@X;Q=X.T@tek(ytr);h=X[j].clone();del X;log('toplamlar')
    r=f(None,h,tek(ytr[j]));log('lambda',r);Wo=torch.linalg.solve(G+r*torch.eye(M),Q).T;yaz((H('te')@Wo.T).argmax(1).numpy(),lam=float(r))
if NE in ('layup','iciz_layup'):
    s=open(A+'LayUP/src/modules/ridge.py').read();a='from ..logging.logger import Logger';assert s.count(a)==1;d={};exec(compile(s.replace(a,'Logger=None'),'ridge.py','exec'),d)   # Logger yalnız verbose=True iken kullanılır
    b=[(i,0) for i in range(6,12)] if NE=='layup' else [(i,1) for i in range(12)];X=al('tr',b);R_=d['Ridge'](X.shape[1],100);u=X[~son];R_.G+=u.T@u;R_.c+=u.T@d['target2onehot'](ytr[~son],100);del u;log('toplamlar',X.shape)
    X=X[son].clone();R_.update(X,ytr[son]);log('lambda',R_.ridge);T=al('te',b);yaz(torch.cat([R_(T[i:i+2000]).argmax(1) for i in range(0,len(T),2000)]).numpy(),lam=float(R_.ridge),ozellik=X.shape[1])
if NE=='randumb':
    import importlib.util,sklearn.covariance as sc;from sklearn.kernel_approximation import RBFSampler
    class OAS(sc.OAS):
        def __init__(self,*,store_precision=False,assume_centered=False):super().__init__(store_precision=store_precision,assume_centered=assume_centered)
    sc.OAS=OAS;q=importlib.util.spec_from_file_location('legacy',A+'RanDumb/src/legacy_model.py');L=importlib.util.module_from_spec(q);q.loader.exec_module(L);D=5000
    X,T=al('tr',['son']).numpy(),al('te',['son']).numpy();e=RBFSampler(gamma='scale',n_components=D,random_state=0).fit(X);X,T=[e.transform(v).astype('f') for v in (X,T)];M=L.SLDA(D,100);M.fit(torch.from_numpy(X),ytr);del X;yaz(M.predict(torch.from_numpy(T)).numpy(),ozellik=D)
