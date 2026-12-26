"""Her koşunun R matrisini, adım tablolarını ve tohumlar arası özetleri üretir."""
from pathlib import Path
import json,numpy as np,pandas as pd,argparse
from itertools import product
from karisim import SEEDS

NAMES={'piksel':'Ham piksel','arac':'Operatör seçimi','sirali':'Sıralı MLP','tekrar':'Sıralı MLP + örnek','kapi':'Otokodlayıcı','toplu':'Toplu MLP','arsiv':'Geçmişle seçim'}
SCEN={'ana':'Ana deney','ayni':'Özdeş girdiler','aci45':'45°','aci30':'30°','aci15':'15°','aci5':'5°','olcek':'Ölçek','az20':'20 eğitim','az50':'50 eğitim','gurultu':'Gürültü','parlak':'Parlaklık','kayma':'Sağa kaydırma','buyuk':'28 × 28'}
METRICS=['A','F','yeni','mikro','A_akis','yeni_akis','kaynak_hata','gorev_hata','n','dogru','egitim_sn','test_sn','sure_sn','parametre','referans','arsiv','toplam','kod','kalici']
BY=['senaryo','yontem','temsil','M']
AG=BY+['t']
ID=BY+['tohum']
def write(a,path,index=False):
    path.parent.mkdir(exist_ok=True,parents=True)
    a.to_csv(path,index=index,encoding='utf-8-sig',float_format='%.8f')
def key(meth,m=8,rep='ornek'):
    if meth in ('piksel','arac','arsiv'):return (meth,rep,m)
    if meth=='tekrar':return (meth,'ornek',m)
    return (meth,'-',0)
def compact(a,b):
    return ('%.2f ± %.2f'%(a,b)).replace('.',',')
def lines(out,tag,z):
    T=len(z)
    x=np.full((T,T),np.nan)
    for j,r in enumerate(z):
        assert r['t']==j+1
        x[j,:j+1]=100*np.divide(r['isabet'],r['adet'])
    d=out/'R'/tag[0];name='_'.join(map(str,tag[1:]))
    cols=['j'+str(i+1) for i in range(T)]
    def mat(a):return pd.DataFrame(a,columns=cols,index=pd.Index(np.arange(1,T+1),name='t'))
    write(mat(x),d/(name+'.csv'),True)
    hist=np.maximum.accumulate(np.nan_to_num(x,nan=-1.),axis=0)
    a=np.nanmean(x,axis=1);u=x.diagonal()
    h=np.array([np.nan]+[(hist[i,:i]-x[i,:i]).mean() for i in range(1,T)])
    fit=ev=0;items=[]
    for i,r in enumerate(z):
        p={k:v for k,v in r.items() if k not in ('adet','isabet')}
        fit+=p['egitim_sn'];ev+=p['test_sn']
        p.update(A=a[i],F=h[i],yeni=u[i],mikro=100*r['dogru']/r['n'],A_akis=a[:i+1].mean(),yeni_akis=u[:i+1].mean(),
                 kalici=p['toplam']+p['kod'],guncelleme_sn=p['egitim_sn'],tahmin_sn=p['test_sn'],egitim_sn=fit,test_sn=ev,sure_sn=fit+ev)
        items.append(p)
    return items,x,mat

def generate(raw,out,partial=False):
    from collections import defaultdict
    rec=defaultdict(list)
    for file in sorted(raw.glob('*.json')):
        for r in json.loads(file.read_text()):
            rec[tuple(r[k] for k in ID)].append(r)
    # Betimleyici ek analiz. Gerçek kaynak yalnız ölçüm tarafında belirlenir.
    group=[]
    for (sc,method,rep,m,seed),rows0 in rec.items():
        if sc not in ('ana','buyuk','az20','az50','gurultu','parlak','kayma'):continue
        r=max(rows0,key=lambda r:r['t'])
        for j,src in enumerate(['Optdigits','MNIST','Fashion-MNIST']):
            a=slice(j*5,j*5+5)
            group.append(dict(senaryo=sc,yontem=method,temsil=rep,M=m,tohum=seed,kaynak=src,
                         A=100*np.mean(np.divide(r['isabet'][a],r['adet'][a])),secim=r['secim']))
    if group:
        bysrc=pd.DataFrame(group).sort_values(ID+['kaynak'])
        write(bysrc,out/'kaynak_tohum.csv')
        group_rows=[]
        for k,g in bysrc[bysrc.yontem.isin(['arac','piksel'])].groupby(['senaryo','M','temsil','kaynak']):
            pivot=g.pivot(index='tohum',columns='yontem',values='A')
            if not {'arac','piksel'}<=set(pivot.columns) or len(pivot)!=3:continue
            diff=pivot.arac-pivot.piksel
            group_rows.append(dict(senaryo=k[0],M=k[1],temsil=k[2],kaynak=k[3],piksel=pivot.piksel.mean(),
                      arac=pivot.arac.mean(),**{f'fark_{i}':diff.loc[i] for i in SEEDS},fark_ort=diff.mean(),fark_ss=diff.std(ddof=1)))
        if group_rows:write(pd.DataFrame(group_rows),out/'kaynak_fark.csv')
    series=[];matrices=defaultdict(list)
    for tag,z in rec.items():
        a,x,frame=lines(out,tag,sorted(z,key=lambda r:r['t']))
        series+=a;matrices[tag[:-1]].append(x)
    for tag,g in matrices.items():
        if len(g)!=3:
            if partial:continue
            raise AssertionError(tag)
        x=np.stack(g);n=x.shape[1]
        idx=pd.Index(np.arange(1,n+1),name='t')
        for method,calc in [('ortalama',x.mean(0)),('ss',x.std(0,ddof=1))]:
            f=pd.DataFrame(calc,columns=['j'+str(i+1) for i in range(n)],index=idx)
            write(f,out/'R'/tag[0]/('_'.join(map(str,tag[1:]))+'_'+method+'.csv'),True)
    z=pd.DataFrame(series).sort_values(ID+['t'])
    write(z,out/'adim_tohum.csv')
    mem=z[['senaryo','t','yontem','temsil','M','tohum','parametre','referans','arsiv','toplam','kod','kalici']].copy()
    mem['arsiv_gercek']=np.where(mem.yontem=='arsiv',mem.arsiv//64*2282,mem.arsiv)
    mem['etiket_dizisi']=np.where(mem.yontem=='toplu',mem.arsiv//np.where(mem.senaryo=='buyuk',784,64),0)
    mem['uygulama_sayilari']=mem.kalici-mem.arsiv+mem.arsiv_gercek+mem.etiket_dizisi
    write(mem,out/'bellek.csv')
    mm=mem.groupby(AG)[['toplam','kod','kalici','uygulama_sayilari']].agg(['mean','std'])
    mm.columns=[k+'_'+('ort' if j=='mean' else 'ss') for k,j in mm.columns]
    write(mm.reset_index(),out/'bellek_ozet.csv')
    summary=z.groupby(AG)[METRICS].agg(['mean','std'])
    summary.columns=[k+'_'+('ort' if j=='mean' else 'ss') for k,j in summary.columns]
    a=summary.reset_index()
    write(a,out/'adim_ozet.csv')
    end=a[a.t==a.groupby(BY).t.transform('max')]
    write(end,out/'son_ozet.csv')
    sub=a[(a.senaryo=='olcek')&a.t.isin([15,30])]
    allend=pd.concat([end,sub]).sort_values(AG)
    df=allend.set_index(AG)
    rows=[];diffs=[]
    for sc,t in sorted(set(zip(allend.senaryo,allend.t))):
        for m in [8,20]:
            for rep in ['ornek','merkez']:
                for method in NAMES:
                    ky=(sc,*key(method,m,rep),int(t))
                    if ky not in df.index:continue
                    r=df.loc[ky]
                    entry=dict(senaryo=SCEN[sc],gorev=t,butce=m,kol=rep,yontem=NAMES[method],yontem_temsili=ky[2])
                    for field in ['A','F','yeni','A_akis','yeni_akis','mikro','kaynak_hata','gorev_hata','egitim_sn','test_sn','sure_sn','kalici']:
                        entry[field]=compact(r[field+'_ort'],r[field+'_ss'])
                    entry['parametre_ve_veri']=int(r.toplam_ort)
                    rows.append(entry)
            base=z[(z.senaryo==sc)&(z.t==t)]
            def arr(what,which='ornek'):
                k,s,b=key(what,m,which)
                return base[(base.yontem==k)&(base.temsil==s)&(base.M==b)].sort_values('tohum').A.to_numpy()
            for k1,g1,k2,g2 in [('arac','ornek',i,'ornek') for i in ['piksel','sirali','tekrar','kapi','toplu','arsiv']]+[('arac','merkez','arac','ornek'),('arac','merkez','piksel','merkez'),('arac','merkez','tekrar','ornek')]:
                x=arr(k1,g1);y=arr(k2,g2)
                if len(x)!=3 or len(y)!=3:continue
                delta=x-y
                diffs.append(dict(senaryo=sc,t=t,M=m,sol=k1+'_'+g1,sag=k2+'_'+g2 if k2 in ('arac','arsiv','piksel','tekrar') else k2,
                     **{f'tohum_{j}':v for j,v in zip(SEEDS,delta)},ortalama=delta.mean(),ss=delta.std(ddof=1)))
    text=pd.DataFrame(rows)
    write(text,out/'tablo_tum.csv')
    write(text[(text.senaryo=='Ana deney')&(text.kol=='ornek')&(text.butce==8)&(text.yontem!=NAMES['arsiv'])],out/'ana_tablo.csv')
    write(text[(text.yontem==NAMES['arac'])|(text.yontem==NAMES['piksel'])],out/'temsil.csv')
    write(pd.DataFrame(diffs),out/'eslesmis_fark.csv')
    for label,g in text.groupby('senaryo'):
        code=next(i for i,l in SCEN.items() if label==l)
        write(g.drop_duplicates(['yontem','yontem_temsili','butce','gorev']),out/'tablolar'/f'{code}.csv')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ham',type=Path,default=Path('ham'))
    p.add_argument('--out',type=Path,default=Path('sonuc'))
    p.add_argument('--kismi',action='store_true')
    args=p.parse_args()
    generate(args.ham,args.out,args.kismi)
