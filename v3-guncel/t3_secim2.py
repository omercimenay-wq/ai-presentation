"""Takım-3 tasarım kararları, ikinci tur (gürültü ölçer, iki ölçek): yalnız CIFAR-10 eğitim/doğrulama bölmesi."""
import sys;from takim3 import *
torch.set_num_threads(2);ak=Akis('cifar10',0);B=('temiz','gurultu','parlak','kayma');b=dict(sozluk='gabor',beyaz='sabit')
V={'sabit':b,'sabit-gur1':dict(b,gur=1.),'sabit-gur2':dict(b,gur=2.),'sabit-e2.5-gur1':dict(b,e2=.5,gur=1.),'sabit-olcek2':dict(b,olcek=2),'sabit-olcek2-gur1':dict(b,olcek=2,gur=1.),'sabit-olcek2-e2.5-gur1':dict(b,olcek=2,e2=.5,gur=1.),
'e2.3-olcek2-gur1.5':dict(b,olcek=2,e2=.3,gur=1.5),'sabit-kok-olcek2-gur1':dict(b,olcek=2,gur=1.,kok=True)}
for a in (sys.argv[1:] or V):
    t=time.time();k=dict(V[a]);K=k.pop('K',400);r,D=dene(ak,Takim3(ak,K,**k),boz=B);print(a,D,r,'%.0f sn'%(time.time()-t),flush=True)
