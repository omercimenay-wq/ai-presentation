"""001 – Yatay ve düşey darbelerin sırasını ters çevirerek oda tanıma.

Depo kökünden: python -B experiments/fpr-lab/001-darbe-sirasi/deney.py
Hazır arşivlerle: aynı komuta --data data_fpr --offline ekleyin.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "fpr" / "v3"))
import FPR_deney_v3 as v3
from veri import SIZES, load_all, partition

LIMITS = (1/16, 1/8, 1/4)
METHODS = ("harita64", "rastgele28", "bolgesel28", "yalniz_sira12",
           "ortak16", "bagimsiz28", "sirali28")


def tap(x, axis, limit):
    """Tek eksende aynı anda, iki uçta eşit ve zıt aktarım. Kenardan akış yok."""
    a = np.moveaxis(x, axis, -1)
    flow = np.clip(np.diff(a, axis=-1), -limit, limit) / 4
    b = a.copy()
    b[..., :-1] += flow
    b[..., 1:] -= flow
    return np.moveaxis(b, -1, axis)


def paths(x, limit):
    h = tap(x, 2, limit)
    v = tap(x, 1, limit)
    return h, v, tap(h, 1, limit), tap(v, 2, limit)


def quadrants(x):
    """Darbe tüm haritada uygulanır. Dört bölge yalnız okumada ayrılır."""
    q = x.reshape(len(x), 2, 4, 2, 4)
    return np.sqrt((q ** 2).sum(axis=(2, 4))).reshape(len(x), 4)


def signatures(x):
    x = np.asarray(x, dtype=float)
    scale = np.maximum(np.sqrt((x ** 2).sum(axis=(1, 2)))[:, None], 1e-15)
    shared = [quadrants(x) / scale]
    order, independent = [], []
    for limit in LIMITS:
        h, v, hv, vh = paths(x, limit)
        shared.append(quadrants((hv + vh) / 2 - x) / scale)
        order.append(quadrants(hv - vh) / scale)
        independent.append(quadrants(h - v) / scale)
    common = np.column_stack(shared)
    delta = np.column_stack(order)
    return {
        "yalniz_sira12": delta,
        "ortak16": common,
        "bagimsiz28": np.column_stack([common, *independent]),
        "sirali28": np.column_stack([common, delta]),
    }


def views(x):
    raw = x.reshape(len(x), 64)
    yield "harita64", 0, raw
    for draw in range(32):
        matrix = np.random.default_rng(7000 + draw).normal(size=(64, 28)) / np.sqrt(28)
        yield "rastgele28", draw, raw @ matrix
    yield "bolgesel28", 0, v3.v2.local_profile(x)
    for method, z in signatures(x).items():
        yield method, 0, z


def run(sources):
    records = []
    linear_error = 0.
    for seed in v3.SEEDS:
        splits = [partition(s, i, seed) for i, s in enumerate(sources)]
        images = np.vstack([np.vstack(b) for b in splits])
        # İşlemler örnek bazlı. İstatistikler sadece o ana kadarki eğitimden gelir.
        _, _, a, b = paths(images, 1.)
        linear_error = max(linear_error, np.max(np.abs(a - b)))
        assert linear_error < 1e-12
        for name, draw, z in views(images):
            assert np.isfinite(z).all()
            blocks = [np.split(t, np.cumsum(SIZES)[:-1]) for t in np.split(z, 6)]
            records.extend(v3.trajectory(seed, name, draw, blocks))
    print(f"Sınırsız aktarımda en büyük sıra farkı: {linear_error:.3g}")
    return v3.aggregate(records)


def report(rows):
    def values(name, field="dogruluk", step=6):
        s = {r["seed"]: r[field] for r in rows if r["yontem"] == name and r["oda"] == step}
        return np.array([s[k] for k in v3.SEEDS])

    print("Yöntem | Oda ± ss | Makro-F1 | Askı | Kabul | Tür | İlk 3 oda farkı")
    for name in METHODS:
        acc = values(name)
        old = values(name, "ilk_uc") - values(name, "ilk_uc", 3)
        aux = [values(name, k).mean() for k in ("makro_F1", "aski", "kabul", "tur")]
        print(f"{name:16} {acc.mean():.2f} ± {acc.std(ddof=1):.2f}",
              *[f"{m:.2f}" for m in aux], f"{old.mean():+.2f}")
    for ref in ("bagimsiz28", "ortak16", "bolgesel28", "harita64", "rastgele28"):
        delta = values("sirali28") - values(ref)
        print(f"Sıralı eksi {ref}: {delta.mean():+.2f} ± {delta.std(ddof=1):.2f}",
              f"({sum(delta > 0)}/5), tohumlar:", delta.round(3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE / "results.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        results = run(load_all(args.data, args.offline))
    report(results)
    v3.write(results, args.output)
