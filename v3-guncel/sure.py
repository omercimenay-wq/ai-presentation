"""python sure.py: bir görüntü için karar süresi (milisaniye, 2 işlemci çekirdeği). Özellik çıkarma + sınıf puanları. 7 ölçümün ortancası.
Yalnız kendi kurduğumuz kodların süresidir, yazarların kodlarının hızı değildir."""
import sys;sys.argv=['x','cifar10','--devam']
from ortak import *
from takim3 import Takim3
from vit import ViT
TAS=json.load(open('sonuc/t3_tasarim.json'));ak=Akis('cifar10',0);x=torch.from_numpy(ak.xt[:1000].astype('f')/255);R={}
def olc(isim,f,D,S=100,x=x,n=250):
    W=torch.randn(D,S)
    with torch.inference_mode():
        f(x[:n])@W;v=[]
        for _ in range(7):
            t=time.time()
            for i in range(0,len(x),n):(f(x[i:i+n])@W).argmax(1)
            v.append(1000*(time.time()-t)/len(x))
    R[isim]=round(sorted(v)[3],3);print(isim,D,R[isim],flush=True)
olc('ncm',lambda z:z.flatten(1),3072)
olc('randumb_12576',(lambda g:lambda z:g(z))(rff(3072,12576,.01,1)),12576)
olc('ranpac_12576',(lambda g:lambda z:g(z))(relu(3072,12576,1)),12576)
olc('alti_arac_12576',lambda z:araclar(z),12576)
for K in (20,178,698):olc(f'parca_{18*K}',Takim3(ak,K,**TAS),18*K)
m=ViT();u=torch.from_numpy(ak.xt[:48])
def son(z):return m.ileri(m.hazirla(z))[:,0]
def iz(z):
    G=[];m.ileri(m.hazirla(z),lambda i,q:G.append(q[:,1:].mean(1)));return torch.cat(G,1)
olc('vit_son',son,768,x=u,n=24);olc('vit_iciz',iz,9216,x=u,n=24)
json.dump(R,open('sonuc/sure.json','w'),indent=1)
