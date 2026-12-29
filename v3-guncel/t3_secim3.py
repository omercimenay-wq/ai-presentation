"""Takım-3 tasarım kararları, üçüncü tur: beyazlatma gücü, gürültü eşiği, karekök. Yalnız CIFAR-10 eğitim/doğrulama."""
import sys;from takim3 import *
torch.set_num_threads(2);ak=Akis('cifar10',0);B=('temiz','gurultu','parlak','kayma');b=dict(sozluk='gabor',beyaz='sabit')
for a in sys.argv[1:]:
    t=time.time();k=dict(b);K=400
    for p in a.split(','):
        q,v=p.split('=')
        if q=='K':K=int(v)
        elif q in('sozluk','beyaz'):k[q]=v
        elif q in('kok','pay'):k[q]=v=='1'
        elif q in('kare','olcek','izgara'):k[q]=int(v)
        else:k[q]=float(v)
    r,D=dene(ak,Takim3(ak,K,**k),boz=B);print(a,D,r,'%.0f sn'%(time.time()-t),flush=True)
