"""python bolum.py <veri> [n]: (N,12,5,768) dosyasını blok blok ayrı dosyalara böler; kaldığı yerden sürer (yalnız bitmiş satırlar)."""
import numpy as np,sys,os,json
ad=sys.argv[1];OZ='/home/claude/adil/ozellik/';lim=int(sys.argv[2]) if len(sys.argv)>2 else None;SF=f'{OZ}{ad}.bolum.json';D=json.load(open(SF)) if os.path.exists(SF) else {}
for k in ('te','tr','gurultu','parlak','kayma'):
    f=f'{OZ}{ad}_{k}_ic.npy'
    if not os.path.exists(f):continue
    A=np.load(f,mmap_mode='r');n=len(A) if lim is None or k=='te' else min(lim,len(A)) if k=='tr' else 0;s0=D.get(k,0)
    if n<=s0:continue
    M={}
    for i in range(12):
        for j in range(5):
            g=f'{OZ}{ad}_{k}_b{i}_{j}.npy';M[i,j]=np.lib.format.open_memmap(g,'r+' if os.path.exists(g) else 'w+',np.float16,(len(A),768)) if not os.path.exists(g) else np.load(g,mmap_mode='r+')
    for s in range(s0,n,1000):
        z=np.array(A[s:min(s+1000,n)])
        for (i,j),m in M.items():m[s:s+len(z)]=z[:,i,j]
    for m in M.values():m.flush()
    D[k]=n;json.dump(D,open(SF,'w'));print(k,s0,n,flush=True)
