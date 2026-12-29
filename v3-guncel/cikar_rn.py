"""python cikar_rn.py <işçi> <toplam>: ikinci hazır ağ. ResNet-50 (ImageNet-1K, timm a1), donuk. Her bloğun çıktısında konum ortalaması + son çıktı. Eğitim yok."""
import sys,os,time;sys.path.insert(0,'/home/claude/adil')
from ortak import *
import torch.nn.functional as F,timm
torch.set_num_threads(1);w,W=int(sys.argv[1]),int(sys.argv[2]);YOL='/home/claude/adil/ozellik/rn50';ak=Akis('cifar100',0);z=np.load('/home/claude/adil/ozellik/cifar100_sira.npz');trs=z['trs']
m=timm.create_model('resnet50',pretrained=False);m.load_state_dict(torch.load('/home/claude/model2/resnet50_a1_0-14fe96d1.pth',map_location='cpu',weights_only=True));m.eval()
bl=[b for l in (m.layer1,m.layer2,m.layer3,m.layer4) for b in l];boy=[256]*3+[512]*4+[1024]*6+[2048]*3;H=[]
for b in bl:b.register_forward_hook(lambda q,i,o:H.append(o.float().mean((2,3))))
m=m.to(torch.bfloat16).to(memory_format=torch.channels_last);MU,SD=torch.tensor([.485,.456,.406])[None,:,None,None],torch.tensor([.229,.224,.225])[None,:,None,None]
KU=[('te',10000),('tr',30000)]
if w==0:
    for k,n in KU:np.lib.format.open_memmap(f'{YOL}_{k}.npy','w+',np.float16,(n,sum(boy))).flush()
    open(YOL+'.hazir','w').write('1')
while not os.path.exists(YOL+'.hazir'):time.sleep(1)
t0=time.time();n0=0
with torch.inference_mode():
    for k,n in KU:
        A=np.load(f'{YOL}_{k}.npy',mmap_mode='r+')
        for q,i in enumerate(range(0,n,32)):
            if q%W!=w:continue
            j=np.arange(i,min(i+32,n));x=torch.from_numpy((ak.xt[j] if k=='te' else ak.x[trs[j]]).astype('f')/255);x=F.interpolate(x,size=(224,224),mode='bicubic',align_corners=False).clamp(0,1);x=((x-MU)/SD).to(torch.bfloat16).to(memory_format=torch.channels_last);H.clear();m.forward_features(x);A[j]=torch.cat(H,1).numpy().astype(np.float16);n0+=len(j)
            if q%40==w:print(k,i,n,'%.1f/sn'%(n0/(time.time()-t0)),flush=True)
        A.flush()
open(f'{YOL}.bitti{w}','w').write('1');print('bitti')
