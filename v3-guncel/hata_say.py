"""CIFAR-10 testinde hangi sınıf hangi sınıf sanıldı (kayıtlı tahminlerden sayılır, yeni deney yok)."""
import sys,json;sys.path.insert(0,'/home/claude/adil');import os;os.chdir('/home/claude/adil')
from ortak import *
AD=['uçak','otomobil','kuş','kedi','geyik','köpek','kurbağa','at','gemi','kamyon']
ak=Akis('cifar10',0);Y=np.concatenate([np.asarray(y) for x,y in ak.parca('te')])
z=np.load('sonuc/cifar10_tahmin.npz');t=np.load('sonuc/t3_cifar10.npz');h=np.load('sonuc/hazir_cifar10.npz')
R={}
for ad,p in (('alti',z['bizim_buyuk_0']),('randumb',z['randumb_buyuk_0']),('yerel',t['12564_temiz']),('katman',h['iciz_r_te']),('ncm1',z['ncm_buyuk_0']),('ncm2',h['ncm_te'])):
    p=p.astype(int);R[ad]={f'{a}>{b}':int(((Y==AD.index(a))&(p==AD.index(b))).sum()) for a in AD for b in AD if a!=b};R[ad]['gorev']=100*float((ak.gorev[p]==ak.gorev[Y]).mean())
    L=sorted(((v,k) for k,v in R[ad].items() if k!='gorev' and ak.gorev[AD.index(k.split('>')[0])]!=ak.gorev[AD.index(k.split('>')[1])]),reverse=True)[:6];print(ad,round(R[ad]['gorev'],1),L)
json.dump(R,open('sonuc/hata.json','w'),ensure_ascii=False)
