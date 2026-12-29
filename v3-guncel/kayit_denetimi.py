"""Kayıtlı tahminleri yeniden sayar. Ağ, ağırlık veya eğitim verisi gerekmez."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import pickle
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent / "sonuc"
FILES = {
    10: ('test_batch', 'f53d8d457504f7cff4ea9e021afcf0e0ad8e24a91f3fc42091b8adef61157831'),
    100: ('test', '4b67687d9933c4db8f0831104447f15b93774f4f464bd0516f0f0f2ac83b7864'),
}


def labels(base, c):
    name, expected = FILES[c]
    data = (base / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'{name} özgün CIFAR test dosyasıyla eşleşmiyor')
    # Yalnız yukarıdaki özeti doğrulanan özgün CIFAR Python dosyasını oku.
    raw = pickle.loads(data, encoding='bytes')
    y = np.asarray(raw[b'labels' if c == 10 else b'fine_labels'])
    if not np.array_equal(np.bincount(y), np.full(c, 10000 // c)):
        raise ValueError('Test sınıf sayıları uyuşmuyor')
    return y


def grouping(c, i):
    labels = np.arange(c)
    order = np.random.default_rng(500 + i).permutation(c) if i else labels
    out = np.empty_like(order)
    out[order] = labels // (2 if c == 10 else 10)
    return out


def read(name):
    return json.loads((ROOT / (name + '.json')).read_text(encoding='utf-8'))


def measure(rows, name, key, c, y, p, scores, acc=None):
    if y.shape != p.shape or p.dtype.kind not in 'iu' or p.min() < 0 or p.max() >= c:
        raise ValueError((name, key, p.shape))
    hits = int((y == p).sum())
    if acc is not None and abs(100 * hits / len(y) - acc) > 1e-6:
        raise ValueError(('sınıf', name, key, hits, acc))
    for i, target in scores.items():
        g = grouping(c, i)
        truth, pred = g[y], g[p]
        correct = truth == pred
        per_task = np.bincount(truth[correct], minlength=g.max()+1) / np.bincount(truth)
        score = float(100 * per_task.mean())
        if abs(score - target) > 1e-6:
            raise ValueError(('görev', name, key, i, score, target))
        rows.append([name, key, i, len(y), hits, int(correct.sum()), f'{score:.6f}'])


def recount(base):
    rows = []
    for c in (10, 100):
        y = labels(base, c)
        ad = f'cifar{c}'
        d = read(ad)
        with np.load(ROOT / (ad+'_tahmin.npz'), allow_pickle=False) as z:
            for k in sorted(z.files):
                method, seed = k.rsplit('_', 1)
                r = d[method][seed]
                scores = {int(seed): r['temiz']}
                if 'diger_dagilim' in r:
                    scores.update(enumerate(r['diger_dagilim'], 1))
                measure(rows, ad+'_tahmin', k, c, y, z[k], scores, r['sinif'])
        for path in sorted(ROOT.glob(f't3_{ad}*.npz')):
            if path.stem.split('_')[1] != ad:
                continue
            d = read(path.stem)
            with np.load(path, allow_pickle=False) as z:
                for k in sorted(z.files):
                    dim, cond = k.split('_')
                    r = d[dim]
                    scores, acc = {0:r[cond]}, None
                    if cond == 'temiz':
                        scores.update(enumerate(r['gorevler']))
                        acc = r['sinif']
                    measure(rows, path.stem, k, c, y, z[k], scores, acc)
        rng = np.random.default_rng(11)
        rng.permutation(50000)
        idx = np.sort(rng.permutation(10000)[:2500])
        for name in (['hazir_'+ad] + (['hazir_'+ad+'_tem'] if c == 100 else [])):
            d = read(name)
            with np.load(ROOT / (name+'.npz'), allow_pickle=False) as z:
                for k in sorted(z.files):
                    method, cond = k.rsplit('_', 1)
                    r = d[method][cond]
                    measure(rows, name, k, c, y if cond == 'te' else y[idx], z[k],
                            dict(enumerate(r['gorev'])), r['sinif'])
        if c == 100:
            for method, r in read('yazar_kod').items():
                name = 'yazar_'+method
                with np.load(ROOT / (name+'.npz'), allow_pickle=False) as z:
                    measure(rows, name, 'p', c, y, z['p'], dict(enumerate(r['gorev'])), r['sinif'])
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('klasor', type=Path, help='test_batch ve test dosyalarının dizini')
    args = parser.parse_args()
    result = recount(args.klasor)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['dosya', 'tahmin', 'bolme', 'n', 'sinif_dogru', 'gorev_dogru', 'gorev_makro_yuzde'])
    out.writerows(result)
    print(f'{len(result)} karşılaştırma doğrulandı.', file=sys.stderr)
