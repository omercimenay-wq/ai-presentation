"""Ana deney, açı ve ölçek eğrileri. Gölgeler üç tohumun örnek standart sapmasıdır."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from pathlib import Path
from rapor import key,NAMES
import argparse
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':'#18354b','axes.labelcolor':'#334e63','xtick.color':'#50677a','ytick.color':'#50677a','legend.fontsize':9,'axes.titleweight':'bold','axes.titlecolor':'#163247','savefig.facecolor':'white'})
style={'piksel':('#9562b2','^',':'),'arac':('#00756d','o','-'),'sirali':('#b44831','v','--'),'tekrar':('#2769b9','s','-'),'kapi':('#ba7605','D','-.'),'toplu':('#18334a','P','--'),'arsiv':('#9f5b71','*',':')}
def subset(df,method,m,rep):
    met,kind,M=key(method,m,rep)
    return df[(df.yontem==met)&(df.temsil==kind)&(df.M==M)]
def draw(df,dest,sc='ana',m=8,rep='ornek',extra=False):
    angle=sc=='aci'
    fig,ax=plt.subplots(figsize=(10.4,5.6))
    fig.subplots_adjust(left=.083,bottom=.235,top=.87,right=.973)
    xlab='Görülen görev sayısı' if not angle else 'İki görev arasındaki açı farkı'
    x=np.arange(1,16) if sc=='ana' else np.arange(1,51) if sc=='olcek' else np.arange(4)
    if sc in ['ana','olcek']:
        ax.set_xticks(x if sc=='ana' else [1,5,10,15,20,25,30,35,40,45,50])
        for z in ([5.5,10.5] if sc=='ana' else [5.5,10.5,15.5,25.5]):
            ax.axvline(z,color='#dce4e9',lw=.85)
    if angle:
        ax.set_xticks(x,labels=['45°','30°','15°','5°'])
        ax.axhline(50,color='#516776',ls=':',lw=1)
    for method in ['arac','piksel','tekrar','sirali','kapi','toplu']+(['arsiv'] if extra else []):
        f=subset(df,method,m,rep)
        if not angle:z=f[f.senaryo==sc].sort_values('t')
        else:z=f[f.senaryo.str.startswith('aci')&(f.t==2)].set_index('senaryo').loc[['aci45','aci30','aci15','aci5']]
        mu=z.A_ort.to_numpy();sd=z.A_ss.to_numpy()
        color,mark,dash=style[method]
        ax.fill_between(x,np.maximum(0,mu-sd),np.minimum(100,mu+sd),color=color,alpha=.095,linewidth=0)
        ax.plot(x,mu,ls=dash,lw=2.45 if method=='arac' else 1.7,color=color,marker=mark,markersize=5 if sc!='olcek' else 3,
                markevery=1 if sc!='olcek' else 3,label=NAMES[method],zorder=8 if method=='arac' else 4)
    ax.set_ylim((0,103) if not angle else (35,103))
    ax.set_yticks(np.arange(0 if not angle else 40,101,10 if angle else 20))
    ax.set_xlim(x[0]-.03*len(x),x[-1]+.03*len(x));ax.set_axisbelow(True)
    ax.grid(axis='y',lw=.7,color='#d7e0e7')
    ax.tick_params(length=0,pad=6)
    ax.set_ylabel('Görev ortalaması (%)',labelpad=11);ax.set_xlabel(xlab,labelpad=8)
    title={'ana':'Görevler sırayla eklendiğinde doğru yönlendirme','olcek':'Beş kaynaktan 50 göreve doğru yönlendirme','aci':'Döndürülmüş MNIST’te doğru yönlendirme'}[sc]
    fig.text(.055,.946,title,fontsize=14,weight='bold')
    fig.text(.055,.903,('Rastgele örnek' if rep=='ornek' else 'K-ortalama merkezi')+f'  •  M = {m}  •  Gölgeler ±1 standart sapma  •  3 tohum'+('  •  Şans %50' if angle else ''),fontsize=9.5,color='#466177')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.18),frameon=False,ncol=3 if not extra else 4,handlelength=3,columnspacing=2.3)
    fig.savefig(dest,dpi=190);plt.close(fig)
def heat(df,dest):
    fig,axes=plt.subplots(1,2,figsize=(10,4.9))
    fig.subplots_adjust(left=.075,right=.91,bottom=.16,top=.82,wspace=.25)
    for ax,met in zip(axes,['arac','tekrar']):
        a=pd.read_csv(df/'R'/'ana'/f'{met}_ornek_8_ortalama.csv',index_col=0).to_numpy()
        im=ax.imshow(a,vmin=0,vmax=100,cmap='viridis',interpolation='nearest')
        ax.set_title(NAMES[met],fontsize=11,pad=8)
        ax.set_xticks(np.arange(15),labels=np.arange(1,16));ax.set_yticks(np.arange(15),labels=np.arange(1,16))
        ax.tick_params(length=0,labelsize=8)
        ax.set_xlabel('Test görevi j');ax.set_ylabel('Son eklenen görev t')
    fig.text(.06,.949,'Her görevde doğru yönlendirme oranı (%)',fontsize=14,weight='bold')
    fig.text(.06,.899,'M = 8  •  Üç tohumun ortalaması  •  Beyaz hücrelerde görev henüz görülmedi',fontsize=9.5)
    fig.colorbar(im,cax=fig.add_axes([.935,.18,.014,.60]))
    fig.savefig(dest,dpi=185);plt.close(fig)
def charts(path,partial=False):
    d=pd.read_csv(path/'adim_ozet.csv')
    dst=path/'grafikler';dst.mkdir(exist_ok=True)
    for r in ['ornek','merkez']:
        for m in [8,20]:
            for s in (['ana'] if partial else ['ana','aci','olcek']):
                draw(d,dst/f'{s}_{r}_{m}.png',s,m,r)
    draw(d,dst/'ana_arsiv_dahil.png',extra=True)
    heat(path,dst/'matris.png')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('sonuc'));p.add_argument('--kismi',action='store_true')
    a=p.parse_args();charts(a.out,a.kismi)
