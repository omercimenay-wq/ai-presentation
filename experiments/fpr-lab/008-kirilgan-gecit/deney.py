"""008 · Tek hücrelik kesintilerin komşuluğuyla kaynak seçimi."""
import argparse
import csv
import importlib.util
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab007", HERE.parent / "007-baglanti-dalgalanmasi" / "deney.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
lab, v3 = old.lab, old.v3
IMAGES = (0, 3)
NEW, CTRL = "komsu40", "sirasiz40"
PREVIOUS = ("ortak40", "ayri40", "isik40", "sirali28",
            "bolgesel28", "harita64", "rastgele40")


def forward(a):
    """Son iki eksen katman ve en. Her son hücreye en güçlü erişim."""
    out = np.empty_like(a)
    out[..., 0, :] = a[..., 0, :]
    for i in range(1, a.shape[-2]):
        p = out[..., i-1, :]
        reach = p.copy()
        np.maximum(reach[..., 1:], p[..., :-1], out=reach[..., 1:])
        np.maximum(reach[..., :-1], p[..., 1:], out=reach[..., :-1])
        out[..., i, :] = np.minimum(a[..., i, :], reach)
    return out


def damage(a):
    """Her yol bir katmanda yalnız bir hücre kullanır. İkinci en iyi hücre yedektir."""
    through = np.minimum(forward(a), forward(a[..., ::-1, :])[..., ::-1, :])
    top = np.partition(through, -2, axis=-1)[..., -2:]
    return top[..., 0, 1], top[..., 1] - top[..., 0]


def products(d):
    n = d.shape[-1]
    adjacent = (d[..., 1:] * d[..., :-1]).mean(axis=-1)
    random_order = (d.sum(-1)**2 - (d*d).sum(-1)) / (n * (n-1))
    return adjacent, np.maximum(0., random_order)


def probes(x):
    """Her sütun bir kutup, yön ve uzunluğa aittir. İlk altısı parlak."""
    columns = []
    for m in (x, 1-x):
        for axis in (m, m.transpose(0, 2, 1)):
            for length in (4, 6, 8):
                a = np.lib.stride_tricks.sliding_window_view(axis, length, axis=1)
                strength, d = damage(a.swapaxes(-1, -2))
                columns.append([v.mean(1) for v in (*products(d), d.mean(-1), strength)])
    return np.asarray(columns).transpose(1, 2, 0)


def profile(x, mode=0):
    """Tek profil zamanlaması. Ortak geçiş ve hasar hesabı iki okumada da aynı."""
    return np.column_stack((lab.signatures(x)["sirali28"], probes(x)[mode]))


def views(x, p):
    base = lab.signatures(x)["sirali28"]
    for name, z in zip((NEW, CTRL, "kayip40", "gecit40"), p, strict=True):
        yield name, 0, np.column_stack((base, z))
    yield "komsu12", 0, p[0]
    yield "sirasiz12", 0, p[1]
    for name, draw, z in old.views(x):
        if name in PREVIOUS:
            yield name, draw, z


def reserve(sources):
    """Sınıf yalnız örnekleme için kullanılır. Harita eşitliği de dışlanır."""
    held = {s: [] for s in v3.SEEDS}
    forbidden = set()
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
            rng = np.random.default_rng(81000 + 10*s + room)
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


def extra(row, blocks, z, truth):
    bank = v3.Bank(z.shape[1], row["yontem"] != "harita64")
    for ref, _, _ in blocks:
        bank.add(ref)
    dist = bank.distances(z)
    pred = dist.argmin(1)
    keep = v3.gap(dist) > row["esik"]
    hit = pred == truth
    row.update(ek_dogru=v3.pct(hit), ek_aski=v3.pct(~keep),
               ek_kabul=v3.pct(hit[keep]) if keep.any() else np.nan)
    for i in IMAGES:
        for j in range(6):
            row[f"ek_{i}_{j}"] = int(((truth == i) & (pred == j)).sum())
    return hit


def benchmark(s, splits):
    ops = {NEW: profile, CTRL: lambda x: profile(x, 1),
           "ortak40": old.profile, "sirali28": lambda x: lab.signatures(x)["sirali28"]}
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
    with (old.HERE / "results.csv").open(encoding="utf8") as f:
        previous = {(int(r["seed"]), r["yontem"], int(r["oda"])): r
                    for r in csv.DictReader(f) if r["yontem"] in PREVIOUS}
    assert len(previous) == 175 and len(rows) == 325
    for row in rows:
        if row["yontem"] in PREVIOUS:
            ref = previous.pop((row["seed"], row["yontem"], row["oda"]))
            for key, value in row.items():
                if key != "yontem" and not key.startswith("ek_"):
                    assert abs(float(ref[key])-value) < 1e-7, (key, value, ref[key])
    assert not previous


def run(root, offline, timing):
    sources = lab.load_all(root, offline)
    held = reserve(sources)
    records, times = [], []
    for s in v3.SEEDS:
        splits = [lab.partition(src, i, s) for i, src in enumerate(sources)]
        if timing:
            times.extend(benchmark(s, splits))
        order = np.random.default_rng(82000+s).permutation(400)
        truth = np.repeat(IMAGES, 200)[order]
        x = np.vstack([*(np.vstack(b) for b in splits), np.vstack(held[s])[order]])
        assert x.shape == (2800, 8, 8)
        p = probes(x)
        hits = {}
        for name, draw, z in views(x, p):
            assert np.isfinite(z).all()
            blocks = [np.split(a, [240, 320]) for a in np.split(z[:2400], 6)]
            rows = v3.trajectory(s, name, draw, blocks)
            hit = extra(rows[-1], blocks, z[2400:], truth)
            if draw == 0:
                hits[name] = hit
            if name == NEW:
                final = rows[-1]
                for i in IMAGES:
                    final[f"parlak_{i}"] = p[0, 2400:, :6][truth == i].mean()
            records.extend(rows)
        for control in (CTRL, "ortak40", "kayip40", "gecit40"):
            final["kazanc_"+control] = int((hits[NEW] & ~hits[control]).sum())
            final["kayip_"+control] = int((~hits[NEW] & hits[control]).sum())
        print("Bölme", s, "tamamlandı", flush=True)
    rows = v3.aggregate(records)
    verify(rows)
    return rows, times


def report(rows):
    def values(name, key="ek_dogru"):
        return np.array([r[key] for r in rows if r["oda"] == 6 and r["yontem"] == name])
    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name)
        print(name, a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}")
    d = values(NEW)-values(CTRL)
    support = d.mean() > 0 and (d > 0).sum() >= 4
    keep = (support and all(values(NEW).mean() > values(m).mean()
                            for m in ("ortak40", "gecit40", "kayip40"))
            and values(NEW, "dogruluk").mean() >= values("ortak40", "dogruluk").mean())
    print("Fark", d, "Destek", bool(support), "Sürdür", bool(keep))
    print("Parlak, Fashion ve Kuzushiji", values(NEW, "parlak_0"), values(NEW, "parlak_3"))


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
