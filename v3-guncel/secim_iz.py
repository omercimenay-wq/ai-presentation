"""İç iz takımı: hangi katmanlar, hangi istatistik? Yalnız eğitim/doğrulama. (test kümesi açılmaz)"""
from hazir_ortak import *
import gc
ad=sys.argv[1];o=Oz(ad);va_g=lambda p:ortak.oran(p,o.y['va'],o.gorev[0]);acc=lambda p:100*float((p==o.y['va']).mean());bl=lambda k,a:[(i-1,j) for i in k for j in a];YOL=f'sonuc/secim_iz_{ad}.json';C=json.load(open(YOL)) if os.path.exists(YOL) else {}
A={'son CLS':['son'],'ort 12':bl([12],[1]),'ort 10':bl([10],[1]),'CLS 7-12':bl(range(7,12),[0])+['son'],'CLS 5-12':bl(range(5,12),[0])+['son'],'ort 7-12':bl(range(7,13),[1]),'ort 5-12':bl(range(5,13),[1]),'ort 3-12':bl(range(3,13),[1]),'ort 5-12 + son CLS':bl(range(5,13),[1])+['son'],'ort 7-12 + sapma 7-12':bl(range(7,13),[1,2]),'ort 9-12 + kenar 9-12':bl(range(9,13),[1,3,4]),'ort 1-12':bl(range(1,13),[1])}
for a in (sys.argv[2:] or A):
    if a in C:continue
    b=A[a];t=time.time();f=lambda k,j:o.al(k,b,j);S=say_kur(o,f,boy=2048);r=[]
    for l in (1e-3,1e-2,1e-1):W=S.lda(l);p=skorla(o,f,S,[W],'va')[0].argmax(1).numpy();r.append((round(acc(p),2),round(va_g(p),2)));del W;gc.collect()
    C[a]=dict(D=S.D,sinif_gorev=r);json.dump(C,open(YOL,'w'),indent=1,ensure_ascii=False);print(a,S.D,r,'%.0f sn'%(time.time()-t),flush=True);del S;gc.collect()
