"""Takım-3: hazır model yok, ağ eğitimi yok. Küçük parçalara çok sayıda sabit süzgeçle bakan araç takımı.
Adımlar: (1) her 6x6 parçada parlaklık/kontrast eşitle, (2) komşu piksel bağımlılığını gider (beyazlatma, yalnız ilk görevin istatistiği),
(3) K süzgeçle karşılaştır, (4) eşik üstünü tut (+ ve - ayrı), (5) görüntünün bölgelerinde ortala. Sonra: sınıf ortalaması + ortak tablo."""
from ortak import *
import torch.nn.functional as Fn
def parcalar(ak,n=20000,s=6,ilk=True):
    """İlk görevin eğitim görüntülerinden rastgele s×s parça (yalnız istatistik ve isteğe bağlı sözlük için)."""
    r=np.random.default_rng(700+ak.tohum);ix=ak.tr
    if ilk and ak.ad!='pmnist':ix=ix[ak.gorev[ak.y[ix]]==0]
    j=r.choice(ix,n);h=ak.H-s+1;a,b=r.integers(0,h,n),r.integers(0,h,n)
    X=ak.x[j].astype('f')/255
    return torch.from_numpy(np.stack([X[i,:,a[i]:a[i]+s,b[i]:b[i]+s] for i in range(n)]).reshape(n,-1)),r
def esitle(P,e):P=P-P.mean(1,keepdim=True);return P/torch.sqrt((P*P).mean(1,keepdim=True)+e)
def gabor(K,s,C,seed=1):
    """Veriden bağımsız süzgeçler: yön, frekans, faz ve renk ekseni düşük tutarsızlıklı (Halton) diziyle taranır."""
    from scipy.stats import qmc
    u=qmc.Halton(6,seed=seed).random(K);th=np.pi*u[:,0];f=np.exp(np.log(.06)+u[:,1]*(np.log(.42)-np.log(.06)));ph=2*np.pi*u[:,2];sg=np.clip(.5/f,1.,s/1.6)
    g=np.arange(s)-(s-1)/2;yy,xx=np.meshgrid(g,g,indexing='ij');W=[]
    for k in range(K):
        ox,oy=(u[k,4]-.5)*2.4,(u[k,5]-.5)*2.4;t=(xx-ox)*np.cos(th[k])+(yy-oy)*np.sin(th[k])
        w=np.exp(-((xx-ox)**2+(yy-oy)**2)/(2*sg[k]**2))*np.cos(2*np.pi*f[k]*t+ph[k])
        if C==1:W.append(w[None]);continue
        q=u[k,3];c=np.array([1,1,1.])/3**.5 if q<.5 else (np.cos(4*np.pi*(q-.5))*np.array([1,-1,0])/2**.5+np.sin(4*np.pi*(q-.5))*np.array([1,1,-2])/6**.5)
        W.append(c[:,None,None]*w[None])
    return torch.from_numpy(np.array(W).reshape(K,-1).astype('f'))
class Takim3:
    def __init__(s,ak,K=400,sozluk='gabor',kare=6,e1=.01,e2=.1,alfa=.25,izgara=2,dt=torch.bfloat16,ilk=True,beyaz='ilk',ro=.95,rc=.9,kok=False,seed=1,gur=0.,olcek=1,pay=False):
        s.kare,s.e1,s.alfa,s.g,s.C=kare,e1,alfa,izgara,ak.C;s.dt=dt;s.kok=kok;s.gur=gur;s.pay=pay;s.olcek=olcek
        P,r=parcalar(ak,s=kare,ilk=ilk);P=esitle(P,e1);s.m=P.mean(0);Q=P-s.m;c=Q.T@Q/len(Q)
        if beyaz=='sabit':   # doğal görüntüde komşu pikselin benzerliği ro^uzaklık; renk kanalları rc kadar benzer. Veriden hesaplanmaz.
            g=torch.arange(kare).float();yy,xx=torch.meshgrid(g,g,indexing='ij');q=torch.stack([yy.flatten(),xx.flatten()],1);S=ro**torch.cdist(q,q);R=torch.full((ak.C,ak.C),rc)+torch.eye(ak.C)*(1-rc)
            c=torch.kron(R,S);J=torch.eye(len(c))-1/len(c);c=J@c@J;c=c/c.diag().mean();s.m=torch.zeros(len(c))
        elif beyaz=='yok':c=torch.eye(len(c));s.m=torch.zeros(len(c))
        l,U=torch.linalg.eigh(c.double());s.Z=(U@torch.diag((l+e2).rsqrt())@U.T).float()
        if sozluk=='parca':D=(P[torch.from_numpy(r.choice(len(P),K,replace=False))]-s.m)@s.Z
        elif sozluk=='gabor':D=(lambda w:(w-w.mean(1,keepdim=True)))(gabor(K,kare,ak.C,seed));D=D/D.norm(dim=1,keepdim=True);D=D@torch.linalg.pinv(s.Z.double()).float() if False else D
        elif sozluk=='gauss':D=torch.from_numpy(r.normal(size=(K,P.shape[1])).astype('f'))
        s.D=D/D.norm(dim=1,keepdim=True)
        # tek evrişim: z = D·Z·(p-ort)/std ; std ayrıca hesaplanır
        A=s.D@s.Z;s.b=-(A@s.m);A=A-A.mean(1,keepdim=True) if False else A;s.A=A.reshape(K,ak.C,kare,kare);s.K=K;s.An=A.norm(dim=1)
        s.GC=torch.tensor([[1.,-2,1],[-2,4,-2],[1,-2,1]]).expand(ak.C,1,3,3)/6
        s.bir=torch.full((1,ak.C,kare,kare),1/(ak.C*kare*kare));s.At=A.sum(1)
    @torch.inference_mode()
    def __call__(s,x):
        n=max(4,int(3e7/(s.K*(x.shape[-1]-s.kare+1)**2)));O=torch.cat([s._f(q) for q in x.split(n)]);return O.sqrt() if s.kok else O
    def gurultu_olc(s,x):
        """görüntünün kendi gürültü düzeyi: en ince ayrıntı süzgecinin ortanca tepkisi (Donoho ve Johnstone, 1994 kuralı)"""
        return Fn.conv2d(x,s.GC,groups=s.C).abs().flatten(1).median(1)[0]/.6745
    def _tepki(s,x,A,b,At,An,sg):
        m=Fn.conv2d(x,s.bir);v=(Fn.conv2d(x*x,s.bir)-m*m).clamp_min(0);w=s.pay and sg is not None
        if w:v=(v-(sg**2)[:,None,None,None]).clamp_min(0)          # kontrasttan gürültünün payını çıkar
        sd=torch.sqrt(v+s.e1);z=(Fn.conv2d(x.to(s.dt),A.to(s.dt)).float()-m*At[None,:,None,None])/sd+b[None,:,None,None]
        if w:                                                      # her süzgecin tepki gücünden gürültünün beklenen gücünü çıkar (Wiener düşüncesi)
            vn=(sg**2*(1/sd**2).mean((1,2,3)))[:,None]*An[None]**2;vz=z.pow(2).mean((2,3));z*=((1-vn/vz.clamp_min(1e-9)).clamp_min(0).sqrt())[:,:,None,None]
        e=s.alfa if s.gur==0 else s.alfa+s.gur*sg[:,None,None,None]*An[None,:,None,None]/sd
        o1=Fn.adaptive_avg_pool2d((z-e).clamp_min_(0),s.g);o2=Fn.adaptive_avg_pool2d(z.neg_().sub_(e).clamp_min_(0),s.g);return o1,o2
    def _f(s,x):
        sg=s.gurultu_olc(x) if s.gur or s.pay else None
        if s.olcek==1:o1,o2=s._tepki(x,s.A,s.b,s.At,s.An,sg)
        else:      # süzgeçlerin çift numaralıları tam boya, tek numaralıları yarıya küçültülmüş görüntüye bakar
            i,j=torch.arange(0,s.K,2),torch.arange(1,s.K,2);y=Fn.avg_pool2d(x,2);p=s._tepki(x,s.A[i],s.b[i],s.At[i],s.An[i],sg);q=s._tepki(y,s.A[j],s.b[j],s.At[j],s.An[j],None if sg is None else sg/2)
            o1,o2=[torch.empty(len(x),s.K,s.g,s.g) for _ in range(2)]
            for o,a,c in ((o1,p[0],q[0]),(o2,p[1],q[1])):o[:,i]=a;o[:,j]=c
        return torch.cat([o1.flatten(1),o2.flatten(1)],1)
def dene(ak,f,alt=10000,val=5000,boz=('temiz',)):
    """Eğitim altkümesiyle kur, doğrulama kümesinde ölç (test kümesine bakılmaz). Dönen: her durum için (sınıf %, görev %, lam)."""
    I=Ist(ak,f,alt=alt);W=[I.lda(l) for l in LAM];out={};en=None
    for b in boz:
        P,Y=tahmin(ak,f,I.o,W,'va',alt=val,**({} if b=='temiz' else dict(bozma=b)));s=[(round(float(100*(p==Y).mean()),1),round(oran(p,Y,ak.gorev),1),l) for p,l in zip(P,LAM)]
        if en is None:en=max(range(len(s)),key=lambda i:s[i][1])
        out[b]=s[en]
    return out,I.D
