"""009 · Bir düz geçidin kopması. Bağımsız satır karıştırmasının tam beklentisi."""
import argparse
import csv
import importlib.util
from math import comb
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab008", HERE.parent / "008-kirilgan-gecit" / "deney.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
lab, v3, IMAGES = prev.lab, prev.v3, prev.IMAGES
NEW, CTRL, NULL, PLUS = "fark40", "duz40", "beklenti40", "toplam40"
CHECKS = (CTRL, NULL, PLUS, "kayip40", "ortak40")


def straight(a):
    """Sondaki iki eksen satır ve sütun. En güçlü yoldan yedeğe düşüş."""
    best = np.partition(a.min(axis=-2), -2, axis=-1)
    return best[..., -1] - best[..., -2]


def expected(a):
    """Tüm satır permütasyonlarında beklenen tek geçit aralığı.

    t eşiği yükseldikçe hücreleri küçükten büyüğe kapat. Bir satırda r
    açık hücre varsa sabit k sütunun tümünün açık kalma olasılığı bir
    hücre kapandığında (r-k)/r ile çarpılır. Eşit eşikler sıfır genişlikli.
    """
    h, w = a.shape[-2:]
    assert h > 0 and w >= 2
    flat = np.sort(a, axis=-1).reshape(*a.shape[:-2], h*w)
    ix = np.argsort(flat, axis=-1, kind="stable")
    levels = np.take_along_axis(flat, ix, axis=-1)
    widths = np.diff(levels, axis=-1)
    # Sıralı satırdaki j. hücre kapanmadan hemen önce w-j hücre açıktır.
    r = w - ix[..., :-1] % w
    exactly_one = np.zeros(widths.shape)
    for k in range(1, w+1):
        survival = np.cumprod(np.maximum(r-k, 0) / r, axis=-1)
        exactly_one += (-1)**(k-1) * k * comb(w, k) * survival
    assert np.all((exactly_one >= -1e-10) & (exactly_one <= 1+1e-10))
    return (widths * np.clip(exactly_one, 0, 1)).sum(axis=-1)


def probes(x, null=True):
    actual, shuffled = [], []
    for m in (x, 1-x):
        for axis in (m, m.transpose(0, 2, 1)):
            for length in (4, 6, 8):
                windows = np.lib.stride_tricks.sliding_window_view(axis, length, axis=1)
                a = windows.swapaxes(-1, -2)
                actual.append(straight(a).mean(1))
                if null:
                    shuffled.append(expected(a).mean(1))
    return np.column_stack(actual), np.column_stack(shuffled) if null else None


def profile(x, subtract=True):
    d, n = probes(x, subtract)
    return np.column_stack((lab.signatures(x)["sirali28"], d-n if subtract else d))


def views(x):
    base = lab.signatures(x)["sirali28"]
    d, n = probes(x)
    for name, z in ((NEW, d-n), (CTRL, d), (NULL, n), (PLUS, d+n)):
        yield name, 0, np.column_stack((base, z))
        yield name.replace("40", "12"), 0, z
    yield from prev.views(x, prev.probes(x))


def reserve(sources, old):
    """Sınıf yalnız örnekleme için kullanılır. Harita eşitliği de dışlanır."""
    held = {s: [] for s in v3.SEEDS}
    forbidden = {a.tobytes() for split in old.values() for chunk in split for a in chunk}
    pools = {}
    for room in IMAGES:
        x, y, g = sources[room]
        idx = (np.arange(len(y)), y, g)
        used = np.unique(np.concatenate([part for s in v3.SEEDS
                                         for part in lab.partition(idx, room, s)]))
        forbidden.update(a.tobytes() for a in x[used])
        pools[room] = np.setdiff1d(np.flatnonzero(g == "t10k"), used)
    for s in v3.SEEDS:
        for room in IMAGES:
            x, y, g = sources[room]
            pool = pools[room]
            rng = np.random.default_rng(91000 + 10*s + room)
            selected = []
            for label in range(10):
                count = 0
                for i in rng.permutation(pool[y[pool] == label]):
                    key = x[i].tobytes()
                    if key in forbidden:
                        continue
                    forbidden.add(key)
                    selected.append(i)
                    count += 1
                    if count == 20:
                        break
                assert count == 20
            assert (g[selected] == "t10k").all()
            held[s].append(x[selected])
    return held


def benchmark(s, splits):
    ops = {NEW: profile, CTRL: lambda x: profile(x, False),
           "ortak40": prev.old.profile, "kayip40": lambda x: prev.profile(x, 2)}
    for batch in (splits[s-101][0][:1], np.vstack([r[:40] for r, _, _ in splits])):
        for f in ops.values():
            f(batch)
        for k in range(5):
            j = (k+s) % len(ops)
            keys = list(ops)
            record = dict(seed=s, n=len(batch), tekrar=k+1)
            for name in keys[j:] + keys[:j]:
                t = perf_counter_ns()
                ops[name](batch)
                record[name+"_ns"] = perf_counter_ns() - t
            yield record


def verify(rows):
    with (prev.HERE / "results.csv").open(encoding="utf8") as f:
        prior = {(int(r["seed"]), r["yontem"], int(r["oda"])): r for r in csv.DictReader(f)}
    seen = 0
    for row in rows:
        key = row["seed"], row["yontem"], row["oda"]
        if key not in prior:
            continue
        old = prior.pop(key)
        for col, value in old.items():
            if not value or col == "yontem" or col.startswith(("parlak_", "kazanc_", "kayip_")):
                continue
            field = "eski_"+col if col.startswith("ek_") else col
            assert abs(float(value)-row[field]) < 1e-7, (key, col)
        seen += 1
    assert not prior and seen == 325 and len(rows) == 525
    print("008'in 325 satırında ortak metrikler eşleşti.")


def run(root, offline, timing):
    sources = lab.load_all(root, offline)
    old = prev.reserve(sources)
    held = reserve(sources, old)
    records, times = [], []
    for s in v3.SEEDS:
        splits = [lab.partition(src, i, s) for i, src in enumerate(sources)]
        if timing:
            times.extend(benchmark(s, splits))
        order = np.random.default_rng(92000+s).permutation(400)
        truth = np.repeat(IMAGES, 200)[order]
        x = np.vstack([*(np.vstack(b) for b in splits), np.vstack(old[s])[order],
                       np.vstack(held[s])[order]])
        assert x.shape == (3200, 8, 8)
        hits = {}
        for name, draw, z in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(a, [240, 320]) for a in np.split(z[:2400], 6)]
            rows = v3.trajectory(s, name, draw, blocks)
            row = rows[-1]
            prior = dict(yontem=name, esik=row["esik"])
            prev.extra(prior, blocks, z[2400:2800], truth)
            row.update({"eski_"+k: v for k, v in prior.items() if k.startswith("ek_")})
            hit = prev.extra(row, blocks, z[2800:], truth)
            if name in (NEW, *CHECKS):
                hits[name] = hit
            if name == NEW:
                candidate = row
            records.extend(rows)
        for name in CHECKS:
            candidate["kazanc_"+name] = int((hits[NEW] & ~hits[name]).sum())
            candidate["kayip_"+name] = int((~hits[NEW] & hits[name]).sum())
        print("Bölme", s, flush=True)
    rows = v3.aggregate(records)
    verify(rows)
    return rows, times


def decide(a, b, n, plus):
    delta = a-b
    return bool(delta.mean() > 0 and (delta > 0).sum() >= 4
                and a.mean() > max(n.mean(), plus.mean()))


def report(rows):
    def values(name, key="ek_dogru"):
        return np.array([r[key] for r in rows if r["oda"] == 6 and r["yontem"] == name])
    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name)
        print(name, a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}")
    support = decide(*(values(m) for m in (NEW, CTRL, NULL, PLUS)))
    keep = (support and all(values(NEW).mean() > values(m).mean()
                            for m in ("ortak40", "kayip40"))
            and values(NEW, "dogruluk").mean() >= values("ortak40", "dogruluk").mean())
    print("Fark", values(NEW)-values(CTRL), "Destek", support, "Sürdür", bool(keep))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE/"results.csv")
    parser.add_argument("--timing", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        scores, timings = run(args.data, args.offline, args.timing is not None)
    report(scores)
    v3.write(scores, args.output)
    if args.timing:
        v3.write(timings, args.timing)
