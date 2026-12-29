"""(1) ViT özelliklerini timm kütüphanesinin kendi modeliyle karşılaştır. (2) ridge kararını scikit-learn ile tekrarla. (3) bütün tahminlerden doğrulukları yeniden say."""
from hazir_ortak import *
import timm,torch.nn.functional as F
torch.set_num_threads(1);o=Oz('cifar100')
M=torch.load('/home/claude/model/vit_b16_in21k.pth',map_location='cpu',weights_only=True);m=timm.create_model('vit_base_patch16_224',pretrained=False,num_classes=0);k=m.load_state_dict({a:b for a,b in M.items() if 'head' not in a and 'pre_logits' not in a},strict=False);print('eksik/fazla agirlik',k);m.eval()
x=torch.from_numpy(o.ak.xt[:24].astype('f')/255);x=(F.interpolate(x,size=(224,224),mode='bicubic',align_corners=False).clamp(0,1)-.5)/.5
with torch.inference_mode():z=m.forward_features(x)
a=o.al('te',['son'],np.arange(24));c=F.cosine_similarity(z[:,0],a).numpy();print('son çıktı benzerliği en az %.5f'%c.min())
H=[];hk=m.blocks[9].register_forward_hook(lambda q,i,y:H.append(y[:,1:].mean(1)))
with torch.inference_mode():m.forward_features(x)
print('10. katman parça ortalaması benzerliği en az %.5f'%F.cosine_similarity(H[0],o.al('te',[(9,1)],np.arange(24))).min())
from sklearn.linear_model import Ridge
X,y=o.al('tr',['son']).numpy().astype('f8'),o.y['tr'];S=((X-X.mean(0))**2).sum(0).mean();r=Ridge(alpha=1e-6*S,solver='cholesky').fit(X,np.eye(100)[y]);p=r.predict(o.al('te',['son']).numpy().astype('f8')).argmax(1);print('sklearn ridge(son): %.2f'%(100*(p==o.y['te']).mean()))
for ad in ('cifar100','cifar10'):
    R=json.load(open(f'sonuc/hazir_{ad}.json'));P=np.load(f'sonuc/hazir_{ad}.npz');q=Oz(ad);bad=0;n=0
    for k,v in R.items():
        if isinstance(v,dict) and 'te' in v and 'sinif' in v['te']:
            t=P[k+'_te'].astype(int);n+=1;bad+=abs(100*(t==q.y['te']).mean()-v['te']['sinif'])>1e-6 or abs(ortak.oran(t,q.y['te'],q.gorev[0])-v['te']['gorev'][0])>1e-6
    print(ad,n,'yöntem yeniden sayıldı, uyuşmayan:',bad)
