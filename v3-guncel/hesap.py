"""Slayt örnekleri için iki küçük hesap: (1) ham pikselde en yakın komşu, (2) altı işlemle kırmızı araba örneğinin sınıf özetlerine uzaklığı"""
import sys,os,time,json;sys.path.insert(0,'/home/claude/adil');os.chdir('/home/claude/adil');sys.argv=['x','cifar10']
from ortak import *
from PIL import Image
O='sonuc/';ak=Akis('cifar10',0);t0=time.time()
X=torch.from_numpy(ak.x.astype('f')/255).flatten(1);T=torch.from_numpy(ak.xt.astype('f')/255).flatten(1);n2=(X*X).sum(1);en=[]
for i in range(0,len(T),500):
    q=T[i:i+500];en.append((n2[None]-2*q@X.T).argmin(1))
en=torch.cat(en).numpy();y,yt=ak.y,ak.yt;ay=(y[en]==yt);g=ak.gorev;ag=(g[y[en]]==g[yt])
R=dict(ayni_sinif=100*float(ay.mean()),ayni_gorev=100*float(ag.mean()));json.dump(R,open('sonuc/komsu.json','w'));np.save('sonuc/komsu.npy',en);print(R,round(time.time()-t0),flush=True)
# yanlış komşu örnekleri: en küçük uzaklıklılar arasından
d=((T-X[en])**2).sum(1).sqrt().numpy();im=Image.new('RGB',(14*76,10*150),'white');sec=[]
for c in range(10):
    a=np.where((yt==c)&~ay&~ag)[0];a=a[np.argsort(d[a])][20:90:5]
    for k,i in enumerate(a[:14]):
        im.paste(Image.fromarray(ak.xt[i].transpose(1,2,0)).resize((70,70),Image.NEAREST),(k*76,c*150));im.paste(Image.fromarray(ak.x[en[i]].transpose(1,2,0)).resize((70,70),Image.NEAREST),(k*76,c*150+72));sec.append((c,k,int(i),int(y[en[i]])))
im.save(O+'_komsu_aday.png');json.dump(sec,open('sonuc/komsu_aday.json','w'));del X,T
f=araclar;I=Ist(ak,f);print('istatistik',round(time.time()-t0),flush=True)
M=I.T/I.n[:,None];C=I.G-(M*I.n[:,None]).T@M;C/=I.n.sum();lam=json.load(open('sonuc/cifar10.json'))['bizim_buyuk']['0'].get('lam',1e-2);print('lam',lam,flush=True);C.diagonal().add_(lam*C.diagonal().mean().item());L=torch.linalg.cholesky(C);del C
ix=[int(np.where(yt==1)[0][4])]+[int(q) for c in range(10) for q in np.where(yt==c)[0][:8]];F=(f(torch.from_numpy(ak.xt[ix].astype('f')/255))-I.o).double()
Z=torch.linalg.solve_triangular(L,torch.cat([F,M]).T,upper=False);z,m=Z[:,:len(ix)],Z[:,len(ix):];U=((z[:,:,None]-m[:,None])**2).sum(0).numpy()
json.dump(dict(ix=ix,y=[int(yt[i]) for i in ix],uzaklik=U.tolist(),lam=lam),open('sonuc/uzaklik.json','w'));p=U.argmin(1);print('araba',U[0].round(1),'tahmin',p[0],'dogru',(p[1:]==yt[ix[1:]]).mean(),round(time.time()-t0),flush=True)
