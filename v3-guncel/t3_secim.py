"""Takım-3 tasarım kararları: yalnız CIFAR-10 eğitim/doğrulama bölmesi, test kümesine bakılmaz."""
import sys;from takim3 import *
torch.set_num_threads(2);ak=Akis('cifar10',0);B=('temiz','gurultu','parlak','kayma')
V={'gabor-ilk':dict(sozluk='gabor'),'gabor-sabit':dict(sozluk='gabor',beyaz='sabit'),'gauss-sabit':dict(sozluk='gauss',beyaz='sabit'),
'gabor-sabit-kok':dict(sozluk='gabor',beyaz='sabit',kok=True),'gabor-yok':dict(sozluk='gabor',beyaz='yok'),
'gabor-sabit-g3':dict(sozluk='gabor',beyaz='sabit',K=178,izgara=3),'gabor-sabit-e2':dict(sozluk='gabor',beyaz='sabit',e2=.5),
'gabor-sabit-a0':dict(sozluk='gabor',beyaz='sabit',alfa=0.),'gabor-sabit-a5':dict(sozluk='gabor',beyaz='sabit',alfa=.5),
'gabor-sabit-kare8':dict(sozluk='gabor',beyaz='sabit',kare=8),'gabor-sabit-kare5':dict(sozluk='gabor',beyaz='sabit',kare=5)}
for a in (sys.argv[1:] or V):
    t=time.time();k=dict(V[a]);K=k.pop('K',400);r,D=dene(ak,Takim3(ak,K,**k),boz=B);print(a,D,r,'%.0f sn'%(time.time()-t),flush=True)
