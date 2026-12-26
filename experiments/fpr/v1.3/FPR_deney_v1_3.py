"""V1.3. Sabit yankı imzasıyla altı bağımsız kaynak arasında artımlı oda seçimi.

Depo kökünde:
    python -B experiments/fpr/v1.3/FPR_deney_v1_3.py --data data_fpr
Arşivler zaten mevcutsa --offline eklenebilir. CPU, Python 3.12.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.2"))
import FPR_deney_v1_2 as v2
from veri import NAMES, SIZES, load_all, partition

SEEDS = range(101, 106)
METHODS = ("harita64", "sirali64", "fpr4", "fpr7", "bolgesel16", "bolgesel28",
           "karisik28", "rastgele28")
PAIRS = ("goruntu", "ses", "hareket")


def views(x):
    """Her dönüşüm tek örnek üzerinde uygulanır. Toplu işleme yalnızca hız içindir."""
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat
    yield "sirali64", 0, np.sort(flat, axis=1)
    yield "fpr4", 0, v2.profile(x)
    yield "fpr7", 0, v2.full_profile(x)
    yield "bolgesel16", 0, v2.regional(x)
    yield "bolgesel28", 0, v2.local_profile(x)
    # Aynı permütasyon bütün öğrenme ve test örneklerinde sabit kalır.
    for draw in range(5):
        perm = np.random.default_rng(5300 + draw).permutation(64)
        yield "karisik28", draw, v2.local_profile(flat[:, perm].reshape(-1, 8, 8))
    for draw in range(32):
        W = np.random.default_rng(7000 + draw).normal(size=(64, 28)) / np.sqrt(28)
        yield "rastgele28", draw, flat @ W


class Bank:
    """Her odadan bir merkez. Ayrıca yalnızca görülmüş örneklerin toplam ve kare toplamı."""
    def __init__(self, dim, standard):
        self.centers = []
        self.sums = np.zeros(dim)
        self.squares = np.zeros(dim)
        self.n = 0
        self.standard = standard

    def add(self, x):
        self.centers.append(x.mean(axis=0))
        self.n += len(x)
        self.sums += x.sum(axis=0)
        self.squares += (x ** 2).sum(axis=0)

    def distances(self, x):
        std = np.sqrt(np.maximum(0, self.squares / self.n - (self.sums / self.n) ** 2))
        scale = np.where(std > 1e-12, std, 1.) if self.standard else 1.
        return np.linalg.norm((x[:, None, :] - np.asarray(self.centers)) / scale, axis=-1)


def gap(dist):
    a, b = np.sort(dist, axis=1)[:, :2].T
    return (b - a) / np.maximum(a + b, 1e-15)


def pct(mask):
    return 100 * np.mean(mask)


def trajectory(seed, method, draw, blocks):
    """Her adımda yalnız gelen odanın eğitim bölümünü ekler. Etiketler puanlama içindir."""
    width = blocks[0][0].shape[1]
    bank = Bank(width, method not in ("harita64", "sirali64"))
    rows = []
    for count, (train, _, _) in enumerate(blocks, 1):
        bank.add(train)
        if count < 2:
            continue
        # Sadece çevrimdışı ölçüm için doğrulama ve test bölümlerini birleştir.
        val = np.vstack([b[1] for b in blocks[:count]])
        threshold = np.quantile(gap(bank.distances(val)), .1)
        x = np.vstack([b[2] for b in blocks[:count]])
        order = np.random.default_rng(4000 + seed * 10 + count).permutation(len(x))
        dist = bank.distances(x[order])
        pred = dist.argmin(axis=1)
        keep = gap(dist) > threshold
        truth = np.repeat(np.arange(count), SIZES[2])[order]
        hit = pred == truth
        row = dict(seed=seed, yontem=method, cekilis=draw, oda=count, n=len(x),
                   boyut=width, dogruluk=pct(hit),
                   makro_F1=100 * f1_score(truth, pred, average="macro", zero_division=0),
                   aski=pct(~keep), kabul=pct(hit[keep]) if keep.any() else np.nan,
                   ilk_uc=pct(hit[truth < 3]) if count >= 3 else None,
                   tur=pct(pred % 3 == truth % 3), esik=threshold)
        if count == 5:
            # Sonraki kaynak henüz eklenmedi. Tahmin değişmez, yeniden ayar yapılmaz.
            unseen = bank.distances(blocks[5][2])
            row.update(yeni_HAR=pct(unseen.argmin(axis=1) == 2),
                       yeni_aski=pct(gap(unseen) <= threshold))
        if count == 6:
            # Bu üç çiftte yalnızca teşhis için doğru türü bildiğimizi varsayıyoruz.
            for i, key in enumerate(PAIRS):
                mask = truth % 3 == i
                choices = np.array([i, i + 3])
                best = choices[dist[mask][:, choices].argmin(axis=1)]
                row[key] = pct(best == truth[mask])
            cm = confusion_matrix(truth, pred, labels=np.arange(6))
            row.update({f"k_{i}_{j}": cm[i, j] for i in range(6) for j in range(6)})
        rows.append(row)
    return rows


def run(sources):
    rows = []
    for seed in SEEDS:
        splits = [partition(src, i, seed) for i, src in enumerate(sources)]
        joint = np.vstack([np.vstack(s) for s in splits])
        for name, draw, feature in views(joint):
            # Her blok ayrı oda. Dönüşümler ne etiketleri ne diğer örnekleri kullanır.
            assert np.isfinite(feature).all()
            blocks = [np.split(a, np.cumsum(SIZES)[:-1]) for a in np.split(feature, 6)]
            rows.extend(trajectory(seed, name, draw, blocks))
        print("Tamamlandı", seed, flush=True)
    return rows


def aggregate(rows):
    # Bir bölmedeki çekilişlerin ortalamasını al. Rastgele matrisler oy kullanmaz.
    grouped = {}
    for row in rows:
        k = (row["seed"], row["yontem"], row["oda"])
        grouped.setdefault(k, []).append(row)
    out = []
    for (seed, method, count), rr in grouped.items():
        a = dict(seed=seed, yontem=method, oda=count, cekilis_sayisi=len(rr),
                 n=rr[0]["n"], boyut=rr[0]["boyut"])
        for col in rr[0]:
            if col not in a and col != "cekilis" and rr[0][col] is not None:
                a[col] = np.mean([r[col] for r in rr])
        out.append(a)
    return out


def report(rows):
    for name in METHODS:
        a = [r for r in rows if r["yontem"] == name]
        def values(col, stage=6):
            return np.array([r[col] for r in a if r["oda"] == stage])
        print(name, end=" ")
        for field in ("dogruluk", "makro_F1", "aski", "kabul", "tur", *PAIRS):
            x = values(field)
            print(f"{field} {x.mean():.2f}±{x.std(ddof=1):.2f}", end=" ")
        old = values("ilk_uc") - values("ilk_uc", 3)
        print(f"ilk 3 fark {old.mean():+.2f} yeni→HAR {values('yeni_HAR', 5).mean():.2f}")


def write(rows, path):
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.8f}" if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE / "FPR_sonuclar_v1_3.csv")
    p.add_argument("--draws", type=Path, help="İsteğe bağlı tüm çekilişlerin CSV yolu")
    args = p.parse_args()
    raw = run(load_all(args.data, args.offline))
    results = aggregate(raw)
    report(results)
    write(results, args.output)
    if args.draws:
        write(raw, args.draws)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
