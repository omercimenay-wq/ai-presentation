"""004 · Ek yankının tekli müdahalelere göre konumunu ölç."""
import argparse
import csv
import importlib.util
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab003", HERE.parent / "003-cift-susturma" / "deney.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
lab, v3 = prev.lab, prev.v3
SLOTS = (2, 5)
N_DRAW = 32


def reserve(sources):
    """Eski bölüm indekslerini ve HAR'da bunlara komşu pencereleri engelle."""
    blocked, folds = {}, {}
    for i in SLOTS:
        _, y, g = sources[i]
        folds[i] = {s: lab.partition((np.arange(len(y)), y, g), i, s) for s in v3.SEEDS}
        used = np.zeros(len(y), bool)
        for parts in folds[i].values():
            used[np.concatenate(parts)] = True
        blocked[i] = used.copy()
        if i == 2:
            blocked[i][1:] |= used[:-1]
            blocked[i][:-1] |= used[1:]

    held = {}
    for seed in v3.SEEDS:
        chosen = {i: [] for i in SLOTS}
        for action in range(3):
            pools = {}
            for i in SLOTS:
                _, y, g = sources[i]
                ref, cal, test = folds[i][seed]
                ok = ~blocked[i] & (y == action) & np.isin(g, np.unique(g[test]))
                rng = np.random.default_rng(40000 + 100*seed + 10*action + i)
                pool = []
                for k in rng.permutation(np.flatnonzero(ok)):
                    if i == 2 and any(abs(k - j) <= 1 for j in pool):
                        continue
                    pool.append(k)
                    if len(pool) == 10:
                        break
                assert not np.isin(g[pool], g[np.r_[ref, cal]]).any()
                pools[i] = pool
            n = min(map(len, pools.values()))
            for i in SLOTS:
                ix = pools[i][:n]
                assert not blocked[i][ix].any()
                chosen[i].extend(ix)
                for j in ix:
                    r = int(i == 2)
                    blocked[i][max(0, j-r):j+r+1] = True
        assert len(chosen[2]) == len(chosen[5]) > 0
        held[seed] = tuple(sources[i][0][chosen[i]] for i in SLOTS)
    return held


def weights(energy, input_energy):
    total = energy.sum(axis=1, keepdims=True)
    return np.divide(energy, total, out=np.zeros_like(energy),
                     where=total > 1e-24 * input_energy[:, None])


def positions(gap):
    return np.arange(8-gap, dtype=float) + gap / 2 - 3.5


def probe(x):
    """Her çiftin enerjisini ayrı tut. Merkez hesabından önce alanları çıkar."""
    size = np.sum(x*x, axis=(1, 2))
    scale = np.maximum(np.sqrt(size), 1e-15)
    fields, original, extra, singles = [], [], [], []
    for limit in lab.LIMITS:
        ref = prev.echo(x, limit)
        for axis in (1, 2):
            one = [prev.echo(prev.mute(x, axis, i), limit) - ref for i in range(8)]
            for gap in (1, 2):
                e, s = [], []
                for i in range(8-gap):
                    j = i + gap
                    t = one[i] + one[j]
                    b = prev.echo(prev.mute(x, axis, i, j), limit) - ref
                    e.append(np.sum((b-t)**2, axis=(1, 2)))
                    s.append(np.sum(t**2, axis=(1, 2)))
                original.append(np.sqrt(sum(e) / (8-gap)) / scale)
                ew = weights(np.column_stack(e), size)
                sw = weights(np.column_stack(s), size)
                p = positions(gap)
                extra.append(ew @ p)
                singles.append(sw @ p)
                fields.append((gap, ew - sw))
    return np.column_stack(original), np.column_stack(extra), np.column_stack(singles), fields


def views(x):
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat
    yield "bolgesel28", 0, v3.v2.local_profile(x)
    base = lab.signatures(x)["sirali28"]
    yield "sirali28", 0, base
    strength, e, s, fields = probe(x)
    yield "kayma12", 0, e - s
    for name, z in (("fark40", strength), ("etki40", e), ("tek40", s),
                    ("toplam40", e+s), ("kayma40", e-s)):
        yield name, 0, np.column_stack((base, z))
    for draw in range(N_DRAW):
        rng = np.random.default_rng(44000 + draw)
        p = {gap: rng.permutation(positions(gap)) for gap in (1, 2)}
        z = np.column_stack([mass @ p[gap] for gap, mass in fields])
        yield "karisik40", draw, np.column_stack((base, z))
        w = np.random.default_rng(7000 + draw).normal(size=(64, 40)) / np.sqrt(40)
        yield "rastgele40", draw, flat @ w


def details(rows, blocks, name, held):
    """Tüm seçimler altı adaydan. Gerçek etiket yalnız sonradan sayımda."""
    prev.diagnose(blocks, name, rows)
    last = rows[-1]
    n = 2 * lab.SIZES[2]
    last["hareket_dogru6"] = 100 * (last["k_2_2"] + last["k_5_5"]) / n
    last["hareket_karisma6"] = 100 * (last["k_2_5"] + last["k_5_2"]) / n
    last["hareket_diger6"] = 100 - last["hareket_dogru6"] - last["hareket_karisma6"]

    bank = v3.Bank(held.shape[1], name != "harita64")
    for ref, _, _ in blocks:
        bank.add(ref)
    d = bank.distances(held)
    pred = d.argmin(axis=1)
    y = np.repeat(SLOTS, len(held)//2)
    last.update(ek_n=len(y), ek_dogru6=v3.pct(pred == y),
                ek_karisma6=v3.pct(pred == 7-y), ek_aski=v3.pct(v3.gap(d) <= last["esik"]))
    last.update({f"ek_{i}_{j}": int(np.sum((y == i) & (pred == j)))
                 for i in SLOTS for j in range(6)})


def check_reference(rows):
    with (prev.HERE / "results.csv").open(encoding="utf8") as f:
        saved = {(int(a["seed"]), a["yontem"], int(a["oda"])): a for a in csv.DictReader(f)}
    checked = 0
    for r in rows:
        old = saved.get((r["seed"], r["yontem"], r["oda"]))
        if old is None:
            continue
        for k in (r.keys() & old.keys()) - {"yontem"}:
            assert abs(float(old[k])-r[k]) < 1e-7, (r["seed"], r["yontem"], k)
        checked += 1
    assert checked == 5 * 5 * 5


def run(sources):
    more = reserve(sources)
    out = []
    for seed in v3.SEEDS:
        splits = [lab.partition(s, i, seed) for i, s in enumerate(sources)]
        core = np.vstack([np.vstack(part) for part in splits])
        x = np.vstack((core, *more[seed]))
        for name, draw, z in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z[:len(core)], 6)]
            rows = v3.trajectory(seed, name, draw, blocks)
            details(rows, blocks, name, z[len(core):])
            out.extend(rows)
        print(seed, "ek hareket", len(x) - len(core), flush=True)
    rows = v3.aggregate(out)
    check_reference(rows)
    return rows


def report(rows):
    def values(name, key):
        v = {r["seed"]: r[key] for r in rows if r["yontem"] == name and r["oda"] == 6}
        return np.array([v[s] for s in v3.SEEDS])

    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name, "hareket_dogru6")
        print(name, "hareket", a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}",
              "altı oda", round(values(name, "dogruluk").mean(), 3))
    def delta(ref, key):
        return values("kayma40", key) - values(ref, key)

    supported = delta("fark40", "hareket_karisma6").mean() < 0
    for ref in ("fark40", "toplam40", "karisik40"):
        d = delta(ref, "hareket_dogru6")
        print("Kayma eksi", ref, d.round(3), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}")
        supported = supported and d.mean() > 0 and sum(d > 1e-10) >= 4
    keep = supported and delta("sirali28", "dogruluk").mean() >= 0 and delta("fark40", "ek_dogru6").mean() > 0
    print("Destek", bool(supported), "Sürdür", bool(keep))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE / "results.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        results = run(lab.load_all(args.data, args.offline))
    report(results)
    v3.write(results, args.output)
