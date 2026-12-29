"""python t3_temiz.py sec: 1. ligde önce temizle (temizle.py'deki iki adımlı DCT), sonra bak. Küçük boy, CIFAR-10 doğrulaması. RanDumb'a da aynı temizleme verilir."""
import sys;sys.argv=['x']+sys.argv[1:]
from takim3 import *
src=open('/home/claude/adil/temizle.py').read();src=src[:src.index("M=torch.load(")].replace("from hazir_ortak import *","");exec(src)
Y_T=lambda x:uygula(x,'iki-renk1.5')[0]
if __name__=='__main__' and sys.argv[1]=='sec':
    ak=Akis('cifar10',0);f=Takim3(ak,178,**json.load(open('sonuc/t3_tasarim.json')));OZ='/home/claude/adil/ozellik/';X=torch.from_numpy(np.array(np.load(OZ+'cifar10_t3_tr.npy',mmap_mode='r'),dtype='f'));y=torch.as_tensor(ak.y[ak.tr]);o=X.mean(0);X-=o;G=X.T@X;n=torch.bincount(y,minlength=10).float();T=torch.zeros(10,X.shape[1]).index_add_(0,y,X);M=T/n[:,None];C=G-(M*n[:,None]).T@M;C/=n.sum();C.diagonal().add_(1e-3*C.diagonal().mean().item());W=torch.linalg.solve(C,M.T);b=-.5*(M.T*W).sum(0)
    def ol(on,boz):
        p,Y=[],[]
        for x,yy in ak.parca('va',boz,boy=500,alt=2500):p.append(((f(on(x))-o)@W+b).argmax(1).numpy());Y.append(yy)
        p,Y=np.concatenate(p),np.concatenate(Y);return round(oran(p,Y,ak.gorev),1),round(100*float((p==Y).mean()),1)
    t=time.time()
    for ad_,on in (('ham',lambda x:x),('önce temizle',Y_T)):print('parça takımı',ad_,'temiz',ol(on,None),'gürültü',ol(on,'gurultu'),'%.0f sn'%(time.time()-t),flush=True)
