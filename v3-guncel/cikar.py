"""python cikar.py <veri> <işçi> <toplam>   Donmuş ViT-B/16'nın her katmanından sabit istatistikler. Eğitim yok.
Kaydedilen: (N,12,5,768) float16 : cls, parça ortalaması, parça std, yatay ve düşey gradyan enerjisi; ayrıca son normlu cls."""
import sys,os,time;sys.path.insert(0,'/home/claude/adil')
from ortak import *
import torch.nn.functional as F
torch.set_num_threads(1)
ad,w,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);bf=torch.bfloat16;YOL=f'/home/claude/adil/ozellik/{ad}'
ak=Akis(ad,0);x,y,xt,yt=ak.x,ak.y,ak.xt,ak.yt
# sıra: önce resmî test, sonra karışık sırayla eğitim, sonra bozulmuş test altkümesi
r=np.random.default_rng(11);trs=r.permutation(len(x));alt=np.sort(r.permutation(len(xt))[:2500])
def boz(z,tur):
    r=np.random.default_rng(9000)
    if tur=='gurultu':return np.clip(z+r.normal(0,.1,z.shape).astype('f'),0,1)
    if tur=='parlak':return np.clip(z+.1,0,1)
    o=np.zeros_like(z);d=r.integers(0,4,len(z));h=32
    for q,(a,b) in enumerate(((0,2),(0,-2),(2,0),(-2,0))):
        m=d==q;o[m,:,max(a,0):h+min(a,0),max(b,0):h+min(b,0)]=z[m][:,:,max(-a,0):h+min(-a,0),max(-b,0):h+min(-b,0)]
    return o
KUME=[('te',None,len(xt)),('tr',None,len(x) if ad=='cifar100' else 20000)]+([(b,None,len(alt)) for b in ('gurultu','parlak','kayma')] if ad=='cifar100' else [])
def al(kume,j):
    if kume=='te':return torch.from_numpy(xt[j].astype('f')/255)
    if kume=='tr':return torch.from_numpy(x[trs[j]].astype('f')/255)
    return torch.from_numpy(boz(xt[alt].astype('f')/255,kume)[j])
if w==0:
    np.savez(YOL+'_sira.npz',trs=trs,alt=alt)
    for k,_,n in KUME:
        for s,sh in (('ic',(n,12,5,768)),('son',(n,768))):
            f=f'{YOL}_{k}_{s}.npy'
            if not os.path.exists(f):np.lib.format.open_memmap(f,'w+',np.float16,sh).flush()
    open(YOL+'.hazir','w').write('1')
while not os.path.exists(YOL+'.hazir'):time.sleep(1)
M=torch.load('/home/claude/model/vit_b16_in21k.pth',map_location='cpu',weights_only=True);Wt={k:v.to(bf) for k,v in M.items() if 'head' not in k and 'pre_logits' not in k};NW,NB=M['norm.weight'].float(),M['norm.bias'].float()
@torch.inference_mode()
def ileri(im):
    z=F.interpolate(im,size=(224,224),mode='bicubic',align_corners=False).clamp_(0,1);z=((z-.5)/.5).to(bf);B=len(z)
    z=F.conv2d(z,Wt['patch_embed.proj.weight'],Wt['patch_embed.proj.bias'],stride=16).flatten(2).transpose(1,2);z=torch.cat([Wt['cls_token'].expand(B,-1,-1),z],1)+Wt['pos_embed'];O=[]
    for i in range(12):
        b=lambda k:Wt[f'blocks.{i}.{k}']
        u=F.layer_norm(z,(768,),b('norm1.weight'),b('norm1.bias'),1e-6);q=F.linear(u,b('attn.qkv.weight'),b('attn.qkv.bias')).reshape(B,197,3,12,64).permute(2,0,3,1,4)
        z=z+F.linear(F.scaled_dot_product_attention(q[0],q[1],q[2]).transpose(1,2).reshape(B,197,768),b('attn.proj.weight'),b('attn.proj.bias'))
        u=F.layer_norm(z,(768,),b('norm2.weight'),b('norm2.bias'),1e-6);z=z+F.linear(F.gelu(F.linear(u,b('mlp.fc1.weight'),b('mlp.fc1.bias'))),b('mlp.fc2.weight'),b('mlp.fc2.bias'))
        t=z.float();p=t[:,1:];m=p.mean(1);s=(p-m[:,None]).pow(2).mean(1).sqrt();g=p.reshape(B,14,14,768);O.append(torch.stack([t[:,0],m,s,(g[:,:,1:]-g[:,:,:-1]).abs().mean((1,2)),(g[:,1:]-g[:,:-1]).abs().mean((1,2))],1))
    return torch.stack(O,1),F.layer_norm(z[:,0].float(),(768,),NW,NB,1e-6)
t0=time.time();n0=0;BOY=32;SURE=f'{YOL}.ilerleme{w}';bas=json.load(open(SURE)) if os.path.exists(SURE) else {}
for k,_,n in KUME:
    A=np.load(f'{YOL}_{k}_ic.npy',mmap_mode='r+');S=np.load(f'{YOL}_{k}_son.npy',mmap_mode='r+')
    for q,i in enumerate(range(0,n,BOY)):
        if q%W!=w or q<bas.get(k,0):continue
        j=np.arange(i,min(i+BOY,n));a,s=ileri(al(k,j));A[j]=a.numpy().astype(np.float16);S[j]=s.numpy().astype(np.float16);n0+=len(j);bas[k]=q+1
        if n0%640<BOY:json.dump(bas,open(SURE,'w'));print(k,i,n,'%.1f/sn'%(n0/(time.time()-t0)),flush=True)
    A.flush();S.flush();json.dump(bas,open(SURE,'w'))
open(f'{YOL}.bitti{w}','w').write('1');print('bitti',time.time()-t0)
