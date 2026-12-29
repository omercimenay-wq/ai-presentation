"""Bağımsız doğrulama. (1) Parça takımının özelliğini düz döngüyle, tanımından yeniden hesapla. (2) LDA kararını scikit-learn ile tekrarla.
(3) Kaydedilen tahminlerden doğrulukları yeniden say."""
from takim3 import *
import scipy.linalg as sl
torch.set_num_threads(1)
ak=Akis('cifar10',0);T=json.load(open('sonuc/t3_tasarim.json'));f=Takim3(ak,12,**T,dt=torch.float32);x=next(ak.parca('te',boy=3))[0]
W=gabor(12,6,3,1).numpy().astype('f8');W=W-W.mean(1,keepdims=True);W/=np.linalg.norm(W,axis=1,keepdims=True)
# beyazlatma: bilinen komşuluk benzerliği .95^uzaklık, renk .9
q=np.array([(a,b) for a in range(6) for b in range(6)],float);S=.95**np.sqrt(((q[:,None]-q[None])**2).sum(-1));C=np.kron(np.full((3,3),.9)+.1*np.eye(3),S);J=np.eye(108)-1/108;C=J@C@J;C/=np.diag(C).mean();l,U=np.linalg.eigh(C);Z=U@np.diag(1/np.sqrt(l+T['e2']))@U.T;A=W@Z
def elle(im):
    h=np.array([[1.,-2,1],[-2,4,-2],[1,-2,1]])/6;r=np.array([[[abs((im[c,i:i+3,j:j+3]*h).sum()) for j in range(30)] for i in range(30)] for c in range(3)]);r=np.sort(r.ravel());sg=r[(r.size-1)//2]/.6745
    z=np.zeros((12,27,27));isd=np.zeros((27,27))
    for i in range(27):
        for j in range(27):p=im[:,i:i+6,j:j+6].ravel();m=p.mean();v=max(max((p*p).mean()-m*m,0)-sg**2,0);sd=np.sqrt(v+.01);z[:,i,j]=A@((p-m)/sd);isd[i,j]=1/sd**2
    for k in range(12):vn=sg**2*isd.mean()*(A[k]**2).sum();z[k]*=np.sqrt(max(1-vn/max((z[k]**2).mean(),1e-9),0))
    o=[]
    for s in (1,-1):
        for k in range(12):
            t=np.maximum(s*z[k]-T['alfa'],0)
            for a in range(3):
                for b in range(3):o.append(t[a*9:(a+1)*9,b*9:(b+1)*9].mean())
    return np.array(o)
B=np.stack([elle(i.astype('f8')) for i in x.numpy()]);G=f(x).numpy();print('ozellik: en büyük fark',np.abs(B-G).max(),'ortalama büyüklük',np.abs(B).mean())
# sklearn LDA, 360 özellik
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as L
OZ='/home/claude/adil/ozellik/';ix=np.concatenate([np.arange(180),178*9+np.arange(180)]);X=np.load(OZ+'cifar10_t3_tr.npy',mmap_mode='r')[:,ix].astype('f8');Xt=np.load(OZ+'cifar10_t3_te.npy',mmap_mode='r')[:,ix].astype('f8');y=ak.y[ak.tr]
m=L(solver='lsqr',shrinkage=.001,priors=np.full(10,.1)).fit(X,y);p=m.predict(Xt);print('sklearn 360: sınıf %.2f görev %.2f'%(100*(p==ak.yt).mean(),oran(p,ak.yt,ak.gorev)))
R=json.load(open('sonuc/t3_cifar10.json'))['360'];print('bizim   360: sınıf %.2f görev %.2f'%(R['sinif'],R['temiz']))
P=np.load('sonuc/t3_cifar10.npz');print('kayıttan 12564: sınıf %.2f görev %.2f gürültü %.2f'%(100*(P['12564_temiz']==ak.yt).mean(),oran(P['12564_temiz'],ak.yt,ak.gorev),oran(P['12564_gurultu'],ak.yt,ak.gorev)))
