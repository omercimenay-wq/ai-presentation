"""python -I yazar_randumb.py <veri> <özellik sayısı>
RanDumb'ı YAZARLARIN KENDİ KODUYLA çalıştırır ve aynı boyda bizim kurduğumuz sürümle karşılaştırır.
Kod: github.com/drimpossible/RanDumb, src/legacy_model.py (değiştirilmedi), ön işlem feats/get_feats.py ile aynı, özellik: scikit-learn RBFSampler (main.py ile aynı).
Tek müdahale: scikit-learn'ün OAS sınıfında sonuçta kullanılmayan ters matris hesabı kapatıldı (süre için). Çevirme çoğaltması (--augment) kullanılmadı."""
import sys,os,time,json,importlib.util;K='/home/claude/adil';sys.path.insert(0,K);os.chdir(K);ad,D=sys.argv[1],int(sys.argv[2]);sys.argv=['x',ad]
from ortak import *
import sklearn.covariance as sc
from sklearn.kernel_approximation import RBFSampler
class OAS(sc.OAS):
    def __init__(self,*,store_precision=False,assume_centered=False):super().__init__(store_precision=store_precision,assume_centered=assume_centered)
sc.OAS=OAS
q=importlib.util.spec_from_file_location('legacy','/home/claude/yazar/RanDumb/src/legacy_model.py');legacy=importlib.util.module_from_spec(q);q.loader.exec_module(legacy)
ORT=dict(cifar10=((.4914,.4822,.4465),(.2470,.2435,.2616)),cifar100=((.5071,.4867,.4408),(.2675,.2565,.2761)))[ad]
t0=time.time();log=lambda *a:print('%4.0f'%(time.time()-t0),*a,flush=True);ak=Akis(ad,0);m,s=[np.array(v,'f')[None,:,None,None] for v in ORT]
g=lambda x:((x.astype('f')/255-m)/s).reshape(len(x),-1)
X,T=g(ak.x),g(ak.xt);e=RBFSampler(gamma='scale',n_components=D,random_state=0).fit(X);X=e.transform(X).astype('f');T=e.transform(T).astype('f');log('özellik',X.shape,X.dtype)
M=legacy.SLDA(D,ak.S);M.fit(torch.from_numpy(X),torch.from_numpy(ak.y));del X;log('kuruldu');p=M.predict(torch.from_numpy(T)).numpy();del T
Y=f'sonuc/yazar_randumb.json';R=json.load(open(Y)) if os.path.exists(Y) else {};R[f'{ad}_{D}']=r=dict(yazar=dict(sinif=100*float((p==ak.yt).mean()),gorev=oran(p,ak.yt,ak.gorev)));log(r);json.dump(R,open(Y,'w'),indent=1);del M
a=json.load(open(f'sonuc/{ad}_ayar.json'))['randumb_buyuk'][0].split('|');f0=rff(3072,D,float(a[3]),100);f=lambda x:f0(on(x,a[0]))
I=Ist(ak,f);W=[I.lda(l) for l in LAM];P,yv=tahmin(ak,f,I.o,W,'va');i=int(np.argmax([oran(v,yv,ak.gorev) for v in P]));(p,),yt=tahmin(ak,f,I.o,[W[i]],'te')
r['bizim']=dict(sinif=100*float((p==yt).mean()),gorev=oran(p,yt,ak.gorev),lam=LAM[i]);log(r);json.dump(R,open(Y,'w'),indent=1)
