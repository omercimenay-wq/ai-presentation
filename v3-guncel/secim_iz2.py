"""İç iz takımı, ikinci tur: karar formülü (LDA / ridge) ve sapma eklemek. Yalnız eğitim/doğrulama."""
from hazir_ortak import *
import gc
ad='cifar100';o=Oz(ad);va_g=lambda p:ortak.oran(p,o.y['va'],o.gorev[0]);acc=lambda p:100*float((p==o.y['va']).mean());bl=lambda k,a:[(i-1,j) for i in k for j in a];YOL=f'sonuc/secim_iz2_{ad}.json';C=json.load(open(YOL)) if os.path.exists(YOL) else {}
A={'ort 1-12':bl(range(1,13),[1]),'ort+sapma cift':bl(range(2,13,2),[1,2]),'ort 3-12 + sapma 8,10,12':bl(range(3,13),[1])+bl([8,10,12],[2]),'ort 5-12 + CLS 9-12':bl(range(5,13),[1])+bl(range(9,12),[0])+['son'],'ort 1-12 + sapma 9-12':bl(range(1,13),[1])+bl(range(9,13),[2])}
for a in (sys.argv[1:] or A):
    if a in C:continue
    b=A[a];t=time.time();f=lambda k,j:o.al(k,b,j);S=say_kur(o,f,boy=2048);r={}
    for ty,L in (('lda',(1e-3,)),('ridge',(1e-4,1e-3,1e-2))):
        for l in L:W=getattr(S,ty)(l);p=skorla(o,f,S,[W],'va')[0].argmax(1).numpy();r[f'{ty}{l:g}']=(round(acc(p),2),round(va_g(p),2));del W;gc.collect()
    C[a]=dict(D=S.D,r=r);json.dump(C,open(YOL,'w'),indent=1,ensure_ascii=False);print(a,S.D,r,'%.0f sn'%(time.time()-t),flush=True);del S;gc.collect()
