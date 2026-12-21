"""010 · Katlar arası takas. Rastgele yerleşimin tam beklenen tek geçit kaybı."""
import argparse
import csv
import importlib.util
from functools import lru_cache
from math import comb
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("lab009", HERE.parent / "009-tek-gecit" / "deney.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
lab, v3, IMAGES = old.lab, old.v3, old.IMAGES
S, P, G = old.NULL, "pencere40", "havuz40"
Q, B = "yuzdelik40", "sirali28"
LENGTHS = (4, 6, 8)


@lru_cache(None)
def weights(n, h, w):
    """r açık hücre arasından tam bir dolu sütun. Havuzda n-h*w dış hücre de olabilir."""
    assert h >= 1 and w >= 2 and n >= h*w
    out = []
    for r in range(n-1, 0, -1):
        # k tam sütun belirle, kalan r-h*k açık yeri serbest seç.
        ways = sum((-1)**(k-1) * k * comb(w, k) * comb(n-h*k, r-h*k)
                   for k in range(1, min(w, r//h)+1))
        assert 0 <= ways <= comb(n, r)
        out.append(ways / comb(n, r))
    return np.array(out)


def expected(pool, h, w):
    """Son eksendeki değerleri geri koymadan dağıt. Eşit eşiklerin aralığı sıfır."""
    gaps = np.diff(np.sort(pool, axis=-1), axis=-1)
    return gaps @ weights(pool.shape[-1], h, w)


def window(x):
    """P. Bir pencerenin içindeki bütün hücreler takas edilebilir."""
    cols = []
    for m in (x, 1-x):
        for axis in (m, m.transpose(0, 2, 1)):
            for h in LENGTHS:
                a = np.lib.stride_tricks.sliding_window_view(axis, h, axis=1)
                cols.append(expected(a.reshape(len(x), 9-h, 8*h), h, 8).mean(1))
    return np.column_stack(cols)


def global_pool(x, repeat=True):
    """G. Tüm pencereler eş dağılımlı. Her iki yönün beklenen değeri aynı."""
    gaps = np.diff(np.sort(x.reshape(len(x), 64), axis=1), axis=1)
    table = np.column_stack([weights(64, h, 8) for h in LENGTHS])
    # 1-x'in sıralı boşlukları ters sırada.
    pos, neg = gaps @ table, gaps[:, ::-1] @ table
    return np.column_stack((pos, pos, neg, neg) if repeat else (pos, neg))


def quantiles(x):
    return np.quantile(x.reshape(len(x), 64), (np.arange(12)+.5)/12, axis=1).T


def views(x):
    base = lab.signatures(x)[B]
    for name, z in ((P, window(x)), (G, global_pool(x))):
        yield name, 0, np.column_stack((base, z))
        yield name.replace("40", "12"), 0, z
    yield "havuz34", 0, np.column_stack((base, global_pool(x, False)))
    yield Q, 0, np.column_stack((base, quantiles(x)))
    yield from old.views(x)


def reserve(sources, a, b):
    """008, 009 ve tüm eski bölmelerdeki görüntülerden ayrık üçüncü grup."""
    held = {s: [] for s in v3.SEEDS}
    blocked = {z.tobytes() for batch in (a, b) for split in batch.values()
               for chunk in split for z in chunk}
    for room in IMAGES:
        x, y, g = sources[room]
        ids = np.arange(len(x)), y, g
        for s in v3.SEEDS:
            for part in lab.partition(ids, room, s):
                blocked.update(z.tobytes() for z in x[part])
    before = len(blocked)
    for s in v3.SEEDS:
        for room in IMAGES:
            x, y, g = sources[room]
            rng = np.random.default_rng(101000 + 10*s + room)
            ix = []
            for label in range(10):
                pool = np.flatnonzero((g == "t10k") & (y == label))
                for i in rng.permutation(pool):
                    key = x[i].tobytes()
                    if key in blocked:
                        continue
                    blocked.add(key)
                    ix.append(i)
                    if len(ix) == 20*(label+1):
                        break
                assert len(ix) == 20*(label+1)
            assert np.all(g[ix] == "t10k") and np.all(np.bincount(y[ix]) == 20)
            held[s].append(x[ix])
    assert len(blocked) == before + 2000
    return held


def benchmark(seed, splits):
    ops = {S: lambda x: old.probes(x)[1], P: window, G: global_pool, Q: quantiles}
    for x in (splits[seed-101][0][:1], np.vstack([r[:40] for r, _, _ in splits])):
        def measure(name):
            return np.column_stack((lab.signatures(x)[B], ops[name](x)))
        for name in ops:
            measure(name)
        for repeat in range(5):
            keys = list(ops)
            j = (seed+repeat) % len(keys)
            r = dict(seed=seed, n=len(x), tekrar=repeat+1)
            for name in keys[j:]+keys[:j]:
                start = perf_counter_ns()
                measure(name)
                r[name+"_ns"] = perf_counter_ns()-start
            yield r


def verify(rows):
    with (old.HERE / "results.csv").open(encoding="utf8") as f:
        prev = {(int(r["seed"]), r["yontem"], int(r["oda"])): r for r in csv.DictReader(f)}
    assert len(prev) == 525 and len(rows) == 675
    for r in rows:
        key = r["seed"], r["yontem"], r["oda"]
        if key not in prev:
            continue
        for col, val in prev.pop(key).items():
            if not val or col == "yontem" or col.startswith(("kazanc_", "kayip_", "eski_")):
                continue
            field = "onceki_"+col if col.startswith("ek_") else col
            assert abs(float(val)-r[field]) < 1e-7, (key, col)
    assert not prev


def run(root, offline, timing):
    sources = lab.load_all(root, offline)
    a = old.prev.reserve(sources)
    b = old.reserve(sources, a)
    fresh = reserve(sources, a, b)
    records, times = [], []
    for s in v3.SEEDS:
        splits = [lab.partition(src, i, s) for i, src in enumerate(sources)]
        if timing:
            times.extend(benchmark(s, splits))
        order = np.random.default_rng(102000+s).permutation(400)
        truth = np.repeat(IMAGES, 200)[order]
        x = np.vstack([*(np.vstack(split) for split in splits),
                       np.vstack(b[s])[order], np.vstack(fresh[s])[order]])
        assert x.shape == (3200, 8, 8)
        hits = {}
        for name, draw, z in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(chunk, [240, 320]) for chunk in np.split(z[:2400], 6)]
            rows = v3.trajectory(s, name, draw, blocks)
            row = rows[-1]
            check = dict(yontem=name, esik=row["esik"])
            old.prev.extra(check, blocks, z[2400:2800], truth)
            row.update({"onceki_"+k: v for k, v in check.items() if k.startswith("ek_")})
            hit = old.prev.extra(row, blocks, z[2800:], truth)
            if name in (S, P, G, Q, B):
                hits[name] = hit
            if name == S:
                focus = row
            records.extend(rows)
        for other in (P, G, Q, B):
            focus["kazanc_"+other] = int((hits[S] & ~hits[other]).sum())
            focus["kayip_"+other] = int((~hits[S] & hits[other]).sum())
        print("Bölme", s, flush=True)
    rows = v3.aggregate(records)
    verify(rows)
    return rows, times


def decision(s, p, g, b, q, old_s, old_b):
    joint = int(((s > p) & (s > g)).sum())
    ok = s.mean() > max(p.mean(), g.mean()) and joint >= 4
    keep = ok and s.mean() > max(b.mean(), q.mean()) and old_s.mean() >= old_b.mean()
    return joint, bool(ok), bool(keep)


def report(rows):
    def values(m, k="ek_dogru"):
        return np.array([r[k] for r in rows if r["yontem"] == m and r["oda"] == 6])
    for m in dict.fromkeys(r["yontem"] for r in rows):
        a = values(m)
        print(m, a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}")
    print("Birlikte, destek, sürdür", decision(*(values(m) for m in (S, P, G, B, Q)),
                                              values(S, "dogruluk"), values(B, "dogruluk")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE/"results.csv")
    parser.add_argument("--timing", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        scores, times = run(args.data, args.offline, args.timing is not None)
    report(scores)
    v3.write(scores, args.output)
    if args.timing:
        v3.write(times, args.timing)
