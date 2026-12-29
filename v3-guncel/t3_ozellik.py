"""python t3_ozellik.py <veri>: bütün sistem testi için parça takımının küçük boy (K=178) özelliklerini kaydeder (float16)."""
from takim3 import *
ad=sys.argv[1];ak=Akis(ad,0);f=Takim3(ak,178,**json.load(open('sonuc/t3_tasarim.json')));OZ='/home/claude/adil/ozellik/'
for k,n in (('tr',len(ak.tr)),('te',len(ak.xt))):
    A=np.lib.format.open_memmap(f'{OZ}{ad}_t3_{k}.npy','w+',np.float16,(n,2*9*178));i=0
    for x,y in ak.parca(k,boy=1500):F=f(x);A[i:i+len(F)]=F.numpy();i+=len(F)
    A.flush();print(k,i,flush=True)
