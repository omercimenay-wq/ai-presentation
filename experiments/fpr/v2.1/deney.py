"""Görev seçimi için sabit ölçümler, doğrulamayla kombinasyon arama ve ikili karar.
Python 3.11+ ve numpy, scipy, scikit-learn, threadpoolctl kullanır.
Yalnızca görev kimliği tahmin edilir. Örnekler girişte tek tek işlenir.
"""
import argparse, csv, itertools, json, time, platform
from pathlib import Path
from collections import Counter
import numpy as np
import sklearn, scipy
from scipy import ndimage as ndi
from scipy.ndimage import label
from scipy.fft import dctn
from scipy.spatial.distance import cdist
from sklearn.datasets import load_digits
from sklearn.metrics import confusion_matrix

from sklearn.model_selection import StratifiedKFold, train_test_split
from threadpoolctl import threadpool_limits

# V1.2 referans fonksiyonları, omercimenay-wq/ai-presentation
# experiments/fpr/v1.2/FPR_deney_v1_2.py • İlk GitHub blob 5321e2f5b5537038408127f8e9e0c83826a79774
def profile(images):
    """(n, yükseklik, genişlik) -> (n, 4). Her örnek tek başına işlenir."""
    u = np.abs(np.asarray(images, dtype=float))
    x = u.reshape(len(u), -1)
    active = x > 0
    count = active.sum(axis=1)
    denom = np.maximum(count, 1)

    # P1. İki sıkıştırma arasındaki ortalama fark. Sıfırların katkısı sıfır.
    r1 = (np.tanh(3 * x) - np.tanh(x)).sum(axis=1) / denom

    # P2. Satır sonunu sonraki satırın başına bağlama.
    # Sadece iki ucu da dolu yatay ve düşey komşuların RMS farkı.
    energy, pairs = np.zeros(len(x)), np.zeros(len(x))
    for a, b in [(u[:, :, 1:], u[:, :, :-1]), (u[:, 1:], u[:, :-1])]:
        valid = (a > 0) & (b > 0)
        energy += ((a - b) ** 2 * valid).sum(axis=(1, 2))
        pairs += valid.sum(axis=(1, 2))
    r2 = np.sqrt(energy / np.maximum(pairs, 1))

    # P3. En büyük ceil(n/5) bileşen bastırılınca kaybolan enerji payı.
    k = (count + 4) // 5
    sq = np.sort(x * x, axis=1)[:, ::-1]
    lost = (sq * (np.arange(x.shape[1]) < k[:, None])).sum(axis=1)
    total = sq.sum(axis=1)
    r3 = np.divide(lost, total, out=np.zeros_like(lost), where=total > 0)

    # P4. Dolu piksellerin kendi medyanlarından ortalama karesel sapması.
    med = np.ma.median(np.ma.array(x, mask=~active), axis=1).filled(0)
    r4 = (((x - med[:, None]) ** 2) * active).sum(axis=1) / denom
    return np.column_stack([r1, r2, r3, r4])



def extra(images):
    """P5 ile P7 arasındaki tepkiler. Hiçbirinin öğrenilen parametresi yok."""
    x = np.abs(images)
    energy = (x * x).sum(axis=(1, 2))
    safe = np.where(energy > 0, energy, 1.0)

    # P5. Her adımda kütlenin yarısı kalır, dört komşuya 1/8'er gider.
    # Her tur bir hücrelik pay eklemek, kenardan taşan enerjiyi de sayar.
    u = x
    for _ in range(3):
        pad = np.pad(u, ((0, 0), (2, 2), (2, 2)))
        u = 0.5 * pad[:, 1:-1, 1:-1] + 0.125 * (
            pad[:, 2:, 1:-1] + pad[:, :-2, 1:-1]
            + pad[:, 1:-1, 2:] + pad[:, 1:-1, :-2]
        )
    p5 = (u * u).sum(axis=(1, 2)) / safe

    # P6. Yarı tepe eşiğini geçen parlak alanın ne kadarı tek parça?
    # label yalnızca yatay/düşey bağlantıyı sayar, sınıf bilgisi kullanmaz.
    bright = (x > 0) & (x >= 0.5 * x.max(axis=(1, 2), keepdims=True))
    p6 = np.zeros(len(x))
    for i, mask in enumerate(bright):
        groups, n = label(mask)
        if n:
            sizes = np.bincount(groups.ravel())[1:]
            p6[i] = sizes.max() / sizes.sum()

    # P7. Düşey enerji merkezi. Üst -1, alt +1. Dönüşte işaret değişir.
    axis = np.linspace(-1, 1, x.shape[1])[None, :, None]
    p7 = (axis * x * x).sum(axis=(1, 2)) / safe
    return np.column_stack([p5, p6, p7])


def full_profile(x):
    return np.column_stack((profile(x), extra(x)))


def local_profile(x):
    h=x.shape[1]//2
    return np.column_stack([
        full_profile(x[:, i:i + h, j:j + h]) for i in (0, h) for j in (0, h)
    ])



def operations(x):
    """Her x, kare, aralığı [0,1] olan görüntü. 30 sabit ölçüm, öğrenilen filtre yok."""
    x=np.asarray(x,dtype='float64')
    h=x.shape[1]//2
    assert x.shape[1:]==(2*h,2*h)
    def smooth(a,s=.72):return ndi.gaussian_filter(a,(0,s,s),mode='reflect')
    def grad(a):return np.hypot(*np.gradient(a,axis=(1,2)))
    def lap(a):return sum(ndi.convolve1d(a,[1.,-2.,1.],axis=i,mode='reflect') for i in (1,2))
    def grow(a):return ndi.maximum_filter(a,(1,3,3))
    def erode(a):return ndi.minimum_filter(a,(1,3,3))
    def freq(a):return np.log1p(np.abs(np.fft.rfft2(a,axes=(-2,-1))))
    def norm(a):return a/(np.sqrt((a*a).sum((1,2),keepdims=True))+1e-8)
    def centered(a):
        center=ndi.center_of_mass
        return np.stack([ndi.shift(t,np.array([h-.5,h-.5])-center(t),order=1,mode='grid-constant') if t.sum()>1e-10 else t for t in a])
    def hog(a):
        dy,dx=np.gradient(a,axis=(1,2))
        theta=np.arctan2(dy,dx)%np.pi
        b=(theta*8/np.pi).astype(int)%8
        mag=np.hypot(dx,dy)
        return np.stack([((b==i)*mag).reshape(-1,2,h,2,h).sum((2,4)) for i in range(8)],1)
    a=smooth(x);g=grad(x);c=centered(x);k=(x>.45).astype(float)
    sv=np.linalg.svd(x,compute_uv=False)
    yield 'Piksel',x
    yield 'FPR-V2',local_profile(x)
    yield 'Difüzyon',a
    yield 'Yayılım farkı',smooth(x,.5)-smooth(x,1.4)
    yield 'Gradyan',g
    yield 'Laplace',lap(x)
    yield 'Fourier',freq(x)
    yield 'DCT genliği',np.abs(dctn(x,axes=(1,2),norm='ortho'))
    yield 'SVD değerleri',sv
    yield 'Erozyon',erode(x)
    yield 'Genişletme',grow(x)
    yield 'Açma',grow(erode(x))
    yield 'Kapama',erode(grow(x))
    yield 'Morfolojik sınır',grow(x)-erode(x)
    yield 'Eşik',k
    yield 'Yön histogramı',hog(x)
    yield 'Kütle merkezine kaydır',c
    yield 'Enerji normu',norm(x)
    yield 'Yatay simetri farkı',np.abs(x-x[:,:,::-1])
    yield 'Düşey simetri farkı',np.abs(x-x[:,::-1,:])
    yield 'Satır ve sütun',np.hstack((x.sum(1),x.sum(2)))
    yield 'Difüzyon → gradyan',grad(a)
    yield 'Gradyan → difüzyon',smooth(g)
    yield 'Difüzyon → Laplace',lap(a)
    yield 'Gradyan → Fourier',freq(g)
    yield 'Eşik → difüzyon',smooth(k)
    yield 'Kaydır → difüzyon',smooth(c)
    yield 'Kaydır → gradyan',grad(c)
    yield 'Kaydır → yön histogramı',hog(c)
    yield 'Yerel kontrast', (x-a)/np.sqrt(np.maximum(smooth(x*x)-a*a,0)+.01)

def features(x):
    ops={name:np.ascontiguousarray(a.reshape(len(x),-1)) for name,a in operations(x)}
    assert len(ops)==30 and all(np.isfinite(v).all() for v in ops.values())
    return ops



import hashlib, warnings
HERE=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
TR_SHA='e1b683cc211604fe8fd8c4417e6a69f31380e0c61d4af22e93cc21e9257ffedd'

def digits():
    f=HERE/'optdigits.tra'
    if not f.exists():
        import urllib.request,io,zipfile
        url='https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip'
        buf=urllib.request.urlopen(url,timeout=90).read()
        with zipfile.ZipFile(io.BytesIO(buf)) as z:
            data=z.read(next(s for s in z.namelist() if s.endswith('optdigits.tra')))
        if hashlib.sha256(data).hexdigest()!=TR_SHA: raise ValueError("Eğitim dosyası beklenen sürüm değil.")
        f.write_bytes(data)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==TR_SHA
    a=np.loadtxt(f,delimiter=',')
    d=load_digits()
    assert a.shape==(3823,65) and len(d.target)==1797
    x=np.concatenate((a[:,:64],d.data))
    assert not (set(map(tuple,x[:3823]))&set(map(tuple,x[3823:])))
    return x.reshape(-1,8,8)/16.,np.r_[a[:,-1].astype(int),d.target],3823

def bank(x):
    h=x.shape[1]
    f=features(x)
    def add(key,z):f[key]=np.ascontiguousarray(z.reshape(len(x),-1))
    def norm(z):return z/np.maximum(1.e-9,np.linalg.norm(z,axis=(1,2),keepdims=True))
    add('Hellinger',norm(np.sqrt(np.maximum(x,0.))))
    add('Merkezli kosinüs',norm(x-x.mean((1,2),keepdims=True)))
    a,b,c,d=x[:,::2,::2],x[:,::2,1::2],x[:,1::2,::2],x[:,1::2,1::2]
    add('Haar ayrıntıları',np.stack([a+b-c-d,a-b+c-d,a-b-c+d],1)/2)
    add('Çapraz izdüşüm',np.stack([np.diagonal(u,i,1,2).sum(1) for u in (x,x[:,:,::-1]) for i in range(1-h,h)],1))
    add('Yerel aralık',ndi.maximum_filter(x,(1,3,3))-ndi.minimum_filter(x,(1,3,3)))
    ft=np.fft.fft2(norm(x))
    add('Özilinti',np.fft.ifft2(abs(ft)**2).real)
    gx=ndi.convolve1d(ndi.convolve1d(x,[1.,2.,1.],axis=1),[1.,0.,-1.],axis=2)
    gy=ndi.convolve1d(ndi.convolve1d(x,[1.,2.,1.],axis=2),[1.,0.,-1.],axis=1)
    add('Sobel bileşenleri',np.stack([gx,gy],axis=1))
    add('Mutlak Laplace',abs(f['Laplace']))
    add('Düşük frekanslı DCT',dctn(x,axes=(1,2),norm='ortho')[:,:5,:5].reshape(len(x),25)[:,1:])
    add('Yerel sıra',sum(x>np.pad(x,((0,0),(1,1),(1,1)),mode='edge')[:,i:i+h,j:j+h] for i in range(3) for j in range(3) if (i,j)!=(1,1)).astype(float))
    assert len(f)==40 and all(np.isfinite(q).all() for q in f.values())
    return list(f),list(f.values())



def single(x,j):
    """Her x, kare, aralığı [0,1] olan görüntü. 30 sabit ölçüm, öğrenilen filtre yok."""
    x=np.asarray(x,dtype='float64')
    h=x.shape[1]//2
    assert x.shape[1:]==(2*h,2*h)
    def smooth(a,s=.72):return ndi.gaussian_filter(a,(0,s,s),mode='reflect')
    def grad(a):return np.hypot(*np.gradient(a,axis=(1,2)))
    def lap(a):return sum(ndi.convolve1d(a,[1.,-2.,1.],axis=i,mode='reflect') for i in (1,2))
    def grow(a):return ndi.maximum_filter(a,(1,3,3))
    def erode(a):return ndi.minimum_filter(a,(1,3,3))
    def freq(a):return np.log1p(np.abs(np.fft.rfft2(a,axes=(-2,-1))))
    def norm(a):return a/(np.sqrt((a*a).sum((1,2),keepdims=True))+1e-8)
    def centered(a):
        center=ndi.center_of_mass
        return np.stack([ndi.shift(t,np.array([h-.5,h-.5])-center(t),order=1,mode='grid-constant') if t.sum()>1e-10 else t for t in a])
    def hog(a):
        dy,dx=np.gradient(a,axis=(1,2))
        theta=np.arctan2(dy,dx)%np.pi
        b=(theta*8/np.pi).astype(int)%8
        mag=np.hypot(dx,dy)
        return np.stack([((b==i)*mag).reshape(-1,2,h,2,h).sum((2,4)) for i in range(8)],1)
    H=x.shape[1]
    def norm2(z):return z/np.maximum(1.e-9,np.linalg.norm(z,axis=(1,2),keepdims=True))
    if j==0:
        return x
    if j==1:
        return local_profile(x)
    if j==2:
        a=smooth(x)
        return a
    if j==3:
        return smooth(x,.5)-smooth(x,1.4)
    if j==4:
        g=grad(x)
        return g
    if j==5:
        return lap(x)
    if j==6:
        return freq(x)
    if j==7:
        return np.abs(dctn(x,axes=(1,2),norm='ortho'))
    if j==8:
        sv=np.linalg.svd(x,compute_uv=False)
        return sv
    if j==9:
        return erode(x)
    if j==10:
        return grow(x)
    if j==11:
        return grow(erode(x))
    if j==12:
        return erode(grow(x))
    if j==13:
        return grow(x)-erode(x)
    if j==14:
        k=(x>.45).astype(float)
        return k
    if j==15:
        return hog(x)
    if j==16:
        c=centered(x)
        return c
    if j==17:
        return norm(x)
    if j==18:
        return np.abs(x-x[:,:,::-1])
    if j==19:
        return np.abs(x-x[:,::-1,:])
    if j==20:
        return np.hstack((x.sum(1),x.sum(2)))
    if j==21:
        a=smooth(x)
        return grad(a)
    if j==22:
        g=grad(x)
        return smooth(g)
    if j==23:
        a=smooth(x)
        return lap(a)
    if j==24:
        g=grad(x)
        return freq(g)
    if j==25:
        k=(x>.45).astype(float)
        return smooth(k)
    if j==26:
        c=centered(x)
        return smooth(c)
    if j==27:
        c=centered(x)
        return grad(c)
    if j==28:
        c=centered(x)
        return hog(c)
    if j==29:
        a=smooth(x)
        return  (x-a)/np.sqrt(np.maximum(smooth(x*x)-a*a,0)+.01)

    if j==30:return norm2(np.sqrt(np.maximum(x,0.)))
    if j==31:return norm2(x-x.mean((1,2),keepdims=True))
    if j==32:
        a,b,c,d=x[:,::2,::2],x[:,::2,1::2],x[:,1::2,::2],x[:,1::2,1::2]
        return np.stack([a+b-c-d,a-b+c-d,a-b-c+d],1)/2
    if j==33:return np.stack([np.diagonal(u,i,1,2).sum(1) for u in (x,x[:,:,::-1]) for i in range(1-H,H)],1)
    if j==34:return grow(x)-erode(x)
    if j==35:return np.fft.ifft2(abs(np.fft.fft2(norm2(x)))**2).real
    if j==36:
        gx=ndi.convolve1d(ndi.convolve1d(x,[1.,2.,1.],axis=1),[1.,0.,-1.],axis=2)
        gy=ndi.convolve1d(ndi.convolve1d(x,[1.,2.,1.],axis=2),[1.,0.,-1.],axis=1)
        return np.stack([gx,gy],axis=1)
    if j==37:return abs(lap(x))
    if j==38:return dctn(x,axes=(1,2),norm='ortho')[:,:5,:5].reshape(len(x),25)[:,1:]
    if j==39:return sum(x>np.pad(x,((0,0),(1,1),(1,1)),mode='edge')[:,i:i+H,k:k+H] for i in range(3) for k in range(3) if (i,k)!=(1,1)).astype(float)
    raise ValueError(j)
