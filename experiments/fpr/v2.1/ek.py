from deney import *
import gzip
import urllib.request

def cached(path,url,sha):
    if not path.is_file():
        path.parent.mkdir(parents=True,exist_ok=True)
        try:data=urllib.request.urlopen(url,timeout=100).read()
        except OSError:
            if 'cvdf-datasets/mnist/' not in url:raise
            data=urllib.request.urlopen('https://raw.githubusercontent.com/fgnt/mnist/master/'+path.name,timeout=100).read()
        assert hashlib.sha256(data).hexdigest()==sha
        import tempfile,os
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name,path)
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==sha
    return data

def mnist(root,fashion=False,high=False):
    parts=[]
    for tag,sha in [('images-idx3','8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6'),
                    ('labels-idx1','f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6')]:
        name='t10k-'+tag+'-ubyte.gz'
        if fashion:
            sha=['346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073','67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5'][len(parts)]
            data=cached(root/'fashion'/name,'https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/'+name,sha)
        else:
            data=cached(root/name,'https://storage.googleapis.com/cvdf-datasets/mnist/'+name,sha)
        parts.append(gzip.decompress(data))
    x=np.frombuffer(parts[0],dtype=np.uint8,offset=16).reshape(-1,28,28)/255.
    f=np.frombuffer(parts[1],dtype=np.uint8,offset=8).astype(int)
    edges=np.arange(9)*3.5
    z=np.arange(28)
    a=np.maximum(0,np.minimum(edges[1:,None],z[None,:]+1)-np.maximum(edges[:-1,None],z[None,:]))/3.5
    if not high:x=a@x@a.T
    tr,te=train_test_split(np.arange(len(x)),test_size=.2,stratify=f,random_state=310)
    ids=np.r_[tr,te]
    assert not (set(map(tuple,x[tr].reshape(len(tr),-1)))&set(map(tuple,x[te].reshape(len(te),-1))))
    return x[ids],f[ids],len(tr)

def small(x):
    z=np.arange(28)
    e=np.arange(9)*3.5
    a=np.maximum(0,np.minimum(e[1:,None],z[None,:]+1)-np.maximum(e[:-1,None],z[None,:]))/3.5
    return a@x@a.T

def more(root):
    base='https://raw.githubusercontent.com/Mediotaku/Kanji-Recognition/master/'
    for name,sha in [('kmnist-test-imgs.npz','692d824896bec8f3c357ebf7a0fe904ed67ac632ce953d0b58f7fbef7bb27d87'),('kmnist-test-labels.npz','660f13a4705431ea2a6391c41ecbe384cd0d932c595a101ec4f3b8989e785046')]:
        cached(root/name,base+name,sha)
    a=np.load(root/'kmnist-test-imgs.npz')['arr_0']
    b=np.load(root/'kmnist-test-labels.npz')['arr_0'].astype(int)
    assert a.shape==(10000,28,28) and (np.bincount(b)==1000).all()
    yield small(a/255.),b
    url='https://raw.githubusercontent.com/unamlegend/cnnArtificialNeuralNetwork/83d8ca3bcfd4130e0277d0e1468e1886c3ae77d4/emnist-letters-test-'
    out=[]
    for part,sha,skip in [('images-idx3','50f0e93d75b99b463e9760b8345866f22587fa2c2fba472730a5ba09c693412d',16),('labels-idx1','924955c31fe7fd809b7303b5c0141282955f4b8390c74cdfd5d80435e0f4b4cb',8)]:
        z=cached(root/('letters-'+part+'.gz'),url+part+'-ubyte.gz',sha)
        out.append(np.frombuffer(gzip.decompress(z),np.uint8,offset=skip))
    a=out[0].reshape(-1,28,28).transpose(0,2,1)
    b=out[1].astype(int)-1
    assert len(b)==20800 and (np.bincount(b)==800).all()
    yield small(a/255.),b

