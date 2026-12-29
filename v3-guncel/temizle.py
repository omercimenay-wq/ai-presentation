"""Gürültü ölçer hazır modelli ligde: görüntünün kendi gürültüsünü ölç, yalnız gürültülüyse temizle, sonra donmuş ağa ver.
python temizle.py sec   : temizleme yöntemini eğitim kümesinin doğrulama bölümünden 600 görüntüyle seçer (test açılmaz)
python temizle.py test  : seçilen yöntemi resmî testte ölçer (gürültülü 2.500 görüntü ve eşiği aşan temiz görüntüler)"""
import sys,os,time,json;sys.path.insert(0,'/home/claude/adil')
from hazir_ortak import *
import torch.nn.functional as F,scipy.ndimage as nd
import types
torch.set_num_threads(2);bf=torch.bfloat16
def olcer(x):
    h=torch.tensor([[1.,-2,1],[-2,4,-2],[1,-2,1]]).expand(3,1,3,3)/6;return F.conv2d(x,h,groups=3).abs().flatten(1).median(1)[0]/.6745
def wiener(x,s,k=5):      # yerel Wiener: her noktada komşuluk ortalaması ile ham değer arasında, sinyal payına göre
    w=torch.ones(3,1,k,k)/k**2;p=lambda a:F.conv2d(F.pad(a,(k//2,)*4,'reflect'),w,groups=3);m=p(x);v=(p(x*x)-m*m).clamp_min(0);g=((v-s[:,None,None,None]**2).clamp_min(0)/v.clamp_min(1e-9));return m+g*(x-m)
def nlm(x,s,t=5,q=3,h=.8):   # yerel olmayan ortalama: benzer küçük parçaların ortalaması
    B,C,H,W=x.shape;r=t//2;P=F.pad(x,(r,)*4,'reflect');ag=torch.zeros(B,1,H,W);top=torch.zeros_like(x);k=torch.ones(1,1,q,q)/q**2
    for a in range(t):
        for b in range(t):
            y=P[:,:,a:a+H,b:b+W];d=((x-y)**2).mean(1,keepdim=True);d=F.conv2d(F.pad(d,(q//2,)*4,'reflect'),k);w=torch.exp(-((d-2*s[:,None,None,None]**2).clamp_min(0))/(h*s[:,None,None,None])**2);ag+=w;top+=w*y
    return top/ag
def gaus(x,s,sg=.7):g=torch.from_numpy(nd.gaussian_filter1d(np.eye(5),sg)[2].astype('f'));k=(g[:,None]*g[None]).expand(3,1,5,5);return F.conv2d(F.pad(x,(2,)*4,'reflect'),k,groups=3)
def dct(x,s,c=2.7,b=8):      # kayan pencereli DCT eşikleme: küçük parçayı frekanslara ayır, gürültü düzeyinin altındakileri sil
    import scipy.fft as sf
    D=torch.from_numpy(sf.dct(np.eye(b),norm='ortho',axis=0).astype('f'));M=torch.tensor([[1,1,1.],[1,0,-1],[1,-2,1]]);M=M/M.norm(dim=1,keepdim=True);z=torch.einsum('ij,bjhw->bihw',M,x);z=F.pad(z,(b-1,)*4,'reflect');B,C,H,W=z.shape
    u=F.unfold(z,b).transpose(1,2).reshape(B,-1,C,b,b);f=D@u@D.T;e=c*s[:,None,None,None,None];g=torch.where(f.abs()>e,f,torch.zeros(()));g[...,0,0]=f[...,0,0];w=1/(1+(g!=0).sum((-1,-2),keepdim=True).float());g=(D.T@g@D)*w
    top=F.fold(g.reshape(B,-1,C*b*b).transpose(1,2),(H,W),b);ag=F.fold(w.expand_as(g).reshape(B,-1,C*b*b).transpose(1,2),(H,W),b);z=(top/ag)[:,:,b-1:-(b-1),b-1:-(b-1)];return torch.einsum('ji,bjhw->bihw',M,z)
def dct2a(x,s,c=2.7,ck=1.,son=0.,b=8):   # iki adımlı DCT: önce eşikle, sonra ilk tahmine göre Wiener payı uygula. ck: renk kanallarında eşik katsayısı
    import scipy.fft as sf
    D=torch.from_numpy(sf.dct(np.eye(b),norm='ortho',axis=0).astype('f'));M=torch.tensor([[1,1,1.],[1,0,-1],[1,-2,1]]);M=M/M.norm(dim=1,keepdim=True);z=torch.einsum('ij,bjhw->bihw',M,x);B,C,H,W=z.shape;p=lambda a:F.pad(a,(b-1,)*4,'reflect');h,w_=H+2*b-2,W+2*b-2
    u=lambda a:D@F.unfold(p(a),b).transpose(1,2).reshape(B,-1,C,b,b)@D.T
    def topla(g,w):g=(D.T@g@D)*w;f=lambda q:F.fold(q.reshape(B,-1,C*b*b).transpose(1,2),(h,w_),b);return (f(g)/f(w.expand_as(g)))[:,:,b-1:-(b-1),b-1:-(b-1)]
    f=u(z);e=c*s[:,None,None,None,None]*torch.tensor([1.,ck,ck])[None,None,:,None,None];g=torch.where(f.abs()>e,f,torch.zeros(()));g[...,0,0]=f[...,0,0];z1=topla(g,1/(1+(g!=0).sum((-1,-2),keepdim=True).float()))
    f1=u(z1);k=f1**2/(f1**2+s[:,None,None,None,None]**2);k[...,0,0]=1;z2=topla(k*f,1/(k**2).sum((-1,-2),keepdim=True).clamp_min(1e-6));y=torch.einsum('ji,bjhw->bihw',M,z2);return gaus(y,s,son) if son else y
Y_={'iki':dct2a,'iki-renk1.5':lambda x,s:dct2a(x,s,2.7,1.5),'iki-gauss.5':lambda x,s:dct2a(x,s,2.7,1.,.5),'dct2.7-gauss.5':lambda x,s:gaus(dct(x,s),s,.5),'yok':lambda x,s:x,'gauss.7':gaus,'gauss1':lambda x,s:gaus(x,s,1.),'wiener5':wiener,'wiener3':lambda x,s:wiener(x,s,3),'nlm':nlm,'dct2.7':dct,'dct2':lambda x,s:dct(x,s,2.),'dct3.5':lambda x,s:dct(x,s,3.5)}
ESIK=.04
def uygula(x,ad):
    s=olcer(x);j=s>ESIK;o=x.clone()
    ix=torch.where(j)[0]
    for q in ix.split(64):o[q]=Y_[ad](x[q],s[q]).clamp(0,1)
    return o,j
M=torch.load('/home/claude/model/vit_b16_in21k.pth',map_location='cpu',weights_only=True);Wt={k:v.to(bf) for k,v in M.items() if 'head' not in k and 'pre_logits' not in k};NW,NB=M['norm.weight'].float(),M['norm.bias'].float()
@torch.inference_mode()
def ileri(im):
    z=F.interpolate(im,size=(224,224),mode='bicubic',align_corners=False).clamp_(0,1);z=((z-.5)/.5).to(bf);B=len(z);z=F.conv2d(z,Wt['patch_embed.proj.weight'],Wt['patch_embed.proj.bias'],stride=16).flatten(2).transpose(1,2);z=torch.cat([Wt['cls_token'].expand(B,-1,-1),z],1)+Wt['pos_embed'];O=[];K=[]
    for i in range(12):
        b=lambda k:Wt[f'blocks.{i}.{k}'];u=F.layer_norm(z,(768,),b('norm1.weight'),b('norm1.bias'),1e-6);q=F.linear(u,b('attn.qkv.weight'),b('attn.qkv.bias')).reshape(B,197,3,12,64).permute(2,0,3,1,4);z=z+F.linear(F.scaled_dot_product_attention(q[0],q[1],q[2]).transpose(1,2).reshape(B,197,768),b('attn.proj.weight'),b('attn.proj.bias'))
        u=F.layer_norm(z,(768,),b('norm2.weight'),b('norm2.bias'),1e-6);z=z+F.linear(F.gelu(F.linear(u,b('mlp.fc1.weight'),b('mlp.fc1.bias'))),b('mlp.fc2.weight'),b('mlp.fc2.bias'));t=z.float();K.append(t[:,0]);O.append(t[:,1:].mean(1))
    return torch.cat(O,1),torch.cat(K[6:11]+[F.layer_norm(z[:,0].float(),(768,),NW,NB,1e-6)],1)      # iz (12x768), LayUP girdisi (6x768, sonuncusu son çıktı)
def hepsi(x,B=32):a=[ileri(q) for q in x.split(B)];return torch.cat([q[0] for q in a]),torch.cat([q[1] for q in a])
if __name__=='__main__':
    o=Oz('cifar100');B=lambda k,a:[(i-1,a) for i in k];IZB,LB=B(range(1,13),1),B(range(7,12),0)+['son'];WF='sonuc/temizle_W.pt';t0=time.time()
    if not os.path.exists(WF):
        D={}
        for ad_,bl,lam in (('iz',IZB,1e-5),('layup',LB,1e-3)):f=lambda k,j:o.al(k,bl,j);S=say_kur(o,f);W,b=S.ridge(lam);D[ad_]=(W,b,S.o);del S
        torch.save(D,WF)
    D=torch.load(WF);sinif=lambda F,a:((F-D[a][2])@D[a][0]+D[a][1]).argmax(1).numpy();print('W hazir %.0f'%(time.time()-t0),flush=True)
    if sys.argv[1]=='sec':
        va=np.sort(np.random.default_rng(4).permutation(o.ak.va)[:600]);x=o.ak.x[va].astype('f')/255;y=o.ak.y[va];r=np.random.default_rng(77);xn=torch.from_numpy(np.clip(x+r.normal(0,.1,x.shape).astype('f'),0,1));x=torch.from_numpy(x);R={}
        print('temiz görüntüde ölçülen düzey',np.quantile(olcer(x),[.5,.9,.95,.99]).round(3),'eşiği aşan %.1f%%'%(100*(olcer(x)>ESIK).float().mean()),'gürültülü',np.quantile(olcer(xn),[.01,.5,.99]).round(3),flush=True)
        a,b=hepsi(x);R['temiz']=[100*(sinif(a,'iz')==y).mean(),100*(sinif(b,'layup')==y).mean()];print('temiz',np.round(R['temiz'],1),flush=True)
        for q in (sys.argv[2:] or Y_):
            z,j=uygula(xn,q);a,b=hepsi(z);R[q]=[100*(sinif(a,'iz')==y).mean(),100*(sinif(b,'layup')==y).mean()];print('%4.0f'%(time.time()-t0),q,'iz %.1f layup %.1f'%tuple(R[q]),'piksel hatası %.4f'%((z-x)**2).mean().sqrt().item(),flush=True)
        json.dump({k:[float(q) for q in v] for k,v in R.items()},open('sonuc/temizle_sec.json','w'),indent=1)
    if sys.argv[1]=='test':
        SEC='iki-renk1.5';xt=o.ak.xt;alt=o.alt;z=xt[alt].astype('f')/255;r=np.random.default_rng(9000);xn=np.clip(z+r.normal(0,.1,z.shape).astype('f'),0,1)      # cikar.py'deki gürültülü kümenin aynısı
        T,j=uygula(torch.from_numpy(xn),SEC);print('gürültülüde temizlenen %.1f%%'%(100*j.float().mean()),flush=True)
        O=[[],[]]
        for i in range(0,len(T),32):
            a,b=ileri(T[i:i+32]);O[0].append(a.half());O[1].append(b.half())
            if i%640==0:print(i,'%.0f sn'%(time.time()-t0),flush=True)
        a,b=torch.cat(O[0]).numpy(),torch.cat(O[1]).numpy();p=OZ+'cifar100_gurultem_'
        for i in range(12):np.save(f'{p}b{i}_1.npy',a[:,i*768:(i+1)*768])
        for q,i in enumerate(range(6,11)):np.save(f'{p}b{i}_0.npy',b[:,q*768:(q+1)*768])
        np.save(p+'son.npy',b[:,5*768:]);y=o.ak.yt[alt];print('son doğruluk iz %.2f layup %.2f'%(100*(sinif(torch.from_numpy(a).float(),'iz')==y).mean(),100*(sinif(torch.from_numpy(b).float(),'layup')==y).mean()),flush=True)
        # temiz test: eşiği aşan (yanlışlıkla temizlenen) görüntülerin etkisi
        s=torch.cat([olcer(torch.from_numpy(xt[i:i+1000].astype('f')/255)) for i in range(0,10000,1000)]);k=torch.where(s>ESIK)[0].numpy();q=torch.from_numpy(xt[k].astype('f')/255);tz,_=uygula(q,SEC);a,b=hepsi(tz);F=o.al('te',IZB);p0=sinif(F,'iz');p1=p0.copy();p1[k]=sinif(a,'iz');yt=o.ak.yt
        print('temiz testte temizlenen',len(k),'görüntü; iz son doğruluk %.2f -> %.2f'%(100*(p0==yt).mean(),100*(p1==yt).mean()));json.dump(dict(secilen=SEC,esik=ESIK,temizde_temizlenen=len(k),temiz_once=100*float((p0==yt).mean()),temiz_sonra=100*float((p1==yt).mean())),open('sonuc/temizle_test.json','w'),indent=1)
