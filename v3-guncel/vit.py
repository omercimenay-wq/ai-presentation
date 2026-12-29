"""ViT-B/16 (ImageNet-21k), donmuş. Yalnızca ileri geçiş; hiçbir ağırlık değişmez.
Ağırlık: github.com/huggingface/pytorch-image-models/releases (v0.1-vitjx, jx_vit_base_patch16_224_in21k-e5005f0a.pth)"""
import torch,torch.nn.functional as F,math
class ViT:
    def __init__(s,yol='/home/claude/model/vit_b16_in21k.pth',dt=torch.bfloat16,boy=224):
        w=torch.load(yol,map_location='cpu',weights_only=True);s.w=w;s.dt=dt;s.boy=boy;s.L=12;s.h=12
        p=w['pos_embed'].float();g=boy//16
        if g!=14:
            q=F.interpolate(p[:,1:].reshape(1,14,14,768).permute(0,3,1,2),size=(g,g),mode='bicubic',align_corners=False).permute(0,2,3,1).reshape(1,g*g,768);p=torch.cat([p[:,:1],q],1)
        s.pos=p;s.g=g
        s.B=[{k:w[f'blocks.{i}.{k}'].to(dt) if 'norm' not in k else w[f'blocks.{i}.{k}'].float() for k in ('norm1.weight','norm1.bias','attn.qkv.weight','attn.qkv.bias','attn.proj.weight','attn.proj.bias','norm2.weight','norm2.bias','mlp.fc1.weight','mlp.fc1.bias','mlp.fc2.weight','mlp.fc2.bias')} for i in range(12)]
    @torch.inference_mode()
    def hazirla(s,u8):
        x=u8.float()/255;x=F.interpolate(x,size=(s.boy,s.boy),mode='bicubic',align_corners=False,antialias=False).clamp_(0,1);return (x-.5)/.5
    @torch.inference_mode()
    def ileri(s,x,geri=None):
        """x: B×3×H×W normalize. Her blok çıktısı için geri(i, belirteçler f32) çağrılır. Dönen: son normlu belirteçler"""
        w=s.w;B=len(x);z=F.conv2d(x.to(s.dt),w['patch_embed.proj.weight'].to(s.dt),w['patch_embed.proj.bias'].to(s.dt),stride=16).flatten(2).transpose(1,2).float()
        z=torch.cat([w['cls_token'].expand(B,-1,-1),z],1)+s.pos;N=z.shape[1]
        for i,b in enumerate(s.B):
            u=F.layer_norm(z,(768,),b['norm1.weight'],b['norm1.bias'],1e-6).to(s.dt)
            q=F.linear(u,b['attn.qkv.weight'],b['attn.qkv.bias']).reshape(B,N,3,s.h,64).permute(2,0,3,1,4)
            a=F.scaled_dot_product_attention(q[0],q[1],q[2]).transpose(1,2).reshape(B,N,768)
            z=z+F.linear(a,b['attn.proj.weight'],b['attn.proj.bias']).float()
            u=F.layer_norm(z,(768,),b['norm2.weight'],b['norm2.bias'],1e-6).to(s.dt)
            z=z+F.linear(F.gelu(F.linear(u,b['mlp.fc1.weight'],b['mlp.fc1.bias'])),b['mlp.fc2.weight'],b['mlp.fc2.bias']).float()
            if geri:geri(i,z)
        return F.layer_norm(z,(768,),w['norm.weight'],w['norm.bias'],1e-6)
