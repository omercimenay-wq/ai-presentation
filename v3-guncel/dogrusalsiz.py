"""Yalnız doğrulama: öğe bazlı sabit eğriler ve ridge/LDA farkı (768 boyutlu tek katman)."""
from hazir_ortak import *
o=Oz('cifar100');va_g=lambda p:ortak.oran(p,o.y['va'],o.gorev[0]);acc=lambda p:100*float((p==o.y['va']).mean())
F={b:{k:o.al(k,[b]) for k in ('tr','va')} for b in ((9,1),)}
ilk=torch.from_numpy(o.gorev[0][o.y['tr']]==0)
for b,G in F.items():
    m,s=G['tr'][ilk].mean(0),G['tr'][ilk].std(0)
    T={'x':lambda x:x,'karekok':lambda x:x.sign()*x.abs().sqrt(),'tanh':lambda x:torch.tanh((x-m)/s),'x,|x-m|':lambda x:torch.cat([x,(x-m).abs()/s],1),'x,relu':lambda x:torch.cat([x,((x-m)/s).clamp_min(0)],1),'x,x^2':lambda x:torch.cat([x,((x-m)/s)**2],1),'cos,sin':lambda x:torch.cat([torch.cos((x-m)/s),torch.sin((x-m)/s)],1),'x,relu-,relu+':lambda x:torch.cat([x,((x-m)/s-.5).clamp_min(0),(-(x-m)/s-.5).clamp_min(0)],1)}
    for a,h in T.items():
        f=lambda k,j:h(G[k][j]);S=say_kur(o,f);r={}
        for l in (1e-3,1e-2,1e-1):p=skorla(o,f,S,[S.lda(l)],'va')[0].argmax(1).numpy();r['lda%g'%l]=(round(acc(p),2),round(va_g(p),2))
        for l in (1e-4,1e-3,1e-2):p=skorla(o,f,S,[S.ridge(l)],'va')[0].argmax(1).numpy();r['rid%g'%l]=(round(acc(p),2),round(va_g(p),2))
        print(b,a,S.D,r,flush=True)
