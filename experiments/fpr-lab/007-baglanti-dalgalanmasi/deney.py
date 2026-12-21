"""007 · Aynı bağlantıyı bütün pencerelerde değiştirmenin etkisi."""
import argparse
import csv
import importlib.util
import io
from pathlib import Path
from time import perf_counter_ns
from zipfile import ZipFile

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab006", HERE.parent / "006-isik-gecisi" / "deney.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
lab, v3, veri = prev.lab, prev.v3, prev.veri
SHARED, INDEP = "ortak40", "ayri40"


def fluctuation(a, b, shared=True):
    """Örnek × pencere × kanal. Tekdüze bağlantı dağılımında tam std / ortalama."""
    assert a.shape == b.shape and a.ndim == 3
    k = a.shape[-1]
    ma, mb = a.mean(-1, keepdims=True), b.mean(-1, keepdims=True)
    expected = k * (ma * mb).sum(axis=(1, 2))
    u, v = a - ma, b - mb
    if shared:
        # Aynı permütasyon. Pencerelerin çapraz terimleri de toplama girer.
        matrix = u.transpose(0, 2, 1) @ v
        energy = (matrix * matrix).sum(axis=(1, 2))
    else:
        # Bağımsız permütasyonlar. Yalnız pencere içi varyanslar kalır.
        energy = ((u*u).sum(-1) * (v*v).sum(-1)).sum(-1)
    sd = np.sqrt(energy / (k-1))
    return np.divide(sd, expected, out=np.zeros_like(sd), where=expected > 0)


def responses(fields, shared):
    return np.column_stack([fluctuation(a, b, shared) for a, b, _ in fields])


def profile(x, shared=True):
    return np.column_stack((lab.signatures(x)["sirali28"],
                            responses(prev.optical_fields(x), shared)))


def views(x):
    fields = list(prev.optical_fields(x))
    base = lab.signatures(x)["sirali28"]
    a, b = (responses(fields, flag) for flag in (True, False))
    np.testing.assert_allclose(a[:, 2::3], b[:, 2::3], atol=1e-12, rtol=0)
    yield SHARED, 0, np.column_stack((base, a))
    yield INDEP, 0, np.column_stack((base, b))
    yield "ortak12", 0, a
    yield "ayri12", 0, b
    yield from prev.views(x)


def speech(source):
    """006'nın tüm ek indislerini de dışla. Konuşmacı yalnız bölme için."""
    x, y, g = source
    indexed = np.arange(len(x)), y, g
    old = prev.speech(indexed)
    parts = {s: lab.partition(indexed, 1, s) for s in v3.SEEDS}
    blocked = np.zeros(len(y), bool)
    for s in v3.SEEDS:
        blocked[np.concatenate((*parts[s], old[s]))] = True
    new = {}
    for s, (ref, cal, test) in parts.items():
        pool = np.isin(g, g[test]) & ~blocked
        assert not np.isin(g[pool], g[np.r_[ref, cal]]).any()
        rng = np.random.default_rng(71200+s)
        idx = np.concatenate([rng.choice(np.flatnonzero(pool & (y == i)), 4, replace=False)
                              for i in range(10)])
        assert len(np.unique(idx)) == 40 and not blocked[idx].any()
        blocked[idx] = True
        new[s] = x[idx]
    return {s: x[ix] for s, ix in old.items()}, new


def environment(root, source):
    """Önce 006'nın seçimlerini yeniden yap. Aynı özgün kaydı iki kez kullanma."""
    _, y, g = source
    with ZipFile(root / "esc.zip") as z:
        meta = next(k for k in z.namelist() if k.endswith("/meta/esc50.csv"))
        rows = list(csv.DictReader(io.StringIO(z.read(meta).decode())))
        blocked = {r["src_file"] for r in rows if r["esc10"] == "True"}
        labels = sorted({int(r["target"]) for r in rows if r["esc10"] == "False"})
        assert len(labels) == 40
        outputs = []
        for offset in (61300, 71300):
            group = {}
            counts = {label: 0 for label in labels}
            for s in v3.SEEDS:
                ref, cal, test = lab.partition((np.arange(len(y)), y, g), 4, s)
                fold, = np.unique(g[test])
                assert fold not in g[np.r_[ref, cal]]
                rng = np.random.default_rng(offset+s)
                waves = []
                # Üç sınıf-kat hücresinin tek özgün kaynağını 006 kullandı.
                rotation = {(1, 33): 48, (4, 35): 33, (5, 48): 35}
                for original in labels:
                    label = rotation.get((fold, original), original) if offset == 71300 else original
                    pool = [r for r in rows if r["esc10"] == "False"
                            and int(r["target"]) == label and int(r["fold"]) == fold
                            and r["src_file"] not in blocked]
                    assert pool, (fold, label)
                    r = pool[rng.integers(len(pool))]
                    counts[label] += 1
                    blocked.add(r["src_file"])
                    data = z.read(meta.split("/")[0]+"/audio/"+r["filename"])
                    waves.append(veri.audio_block(data))
                a = veri.spectrum(np.stack(waves))
                group[s] = a / np.maximum(a.max(axis=(1, 2), keepdims=True), 1e-15)
            assert set(counts.values()) == {5}
            outputs.append(group)
    return outputs


def extra(row, blocks, held):
    scores = dict(yontem=row["yontem"], esik=row["esik"],
                  **{k: v for k, v in row.items() if k.startswith("k_")})
    prev.sound_scores(scores, blocks, held)
    row.update({k.replace("ek_ses_", "yeni_ses_"): v
                for k, v in scores.items() if k.startswith("ek_ses_")})


def benchmark(seed, splits):
    batch = np.vstack([ref[:40] for ref, _, _ in splits])
    methods = {"isik40": prev.profile, SHARED: profile, INDEP: lambda x: profile(x, False)}
    for x in (splits[seed-101][0][:1], batch):
        for op in methods.values():
            op(x)
        for i in range(5):
            keys = list(methods)
            j = (seed+i) % len(keys)
            times = {}
            for key in keys[j:] + keys[:j]:
                start = perf_counter_ns()
                methods[key](x)
                times[key+"_ns"] = perf_counter_ns() - start
            yield dict(seed=seed, paket=len(x), tekrar=i+1, ilk=keys[j], **times)


def verify(rows):
    with (prev.HERE / "results.csv").open(encoding="utf8") as f:
        prior = {(int(r["seed"]), r["yontem"], int(r["oda"])): r for r in csv.DictReader(f)}
    for row in rows:
        if row["yontem"] in (SHARED, INDEP, "ortak12", "ayri12"):
            continue
        key = row["seed"], row["yontem"], row["oda"]
        for col, value in prior.pop(key).items():
            if value and col != "yontem":
                assert abs(float(value)-row[col]) < 1e-7, (key, col)
    assert not prior and len(rows) == 350
    print("006 ile 250 ortak satır doğrulandı.")


def run(root, offline, timing):
    sources = lab.load_all(root, offline)
    motion = prev.lab4.reserve(sources)
    digits, new_digits = speech(sources[1])
    sounds, new_sounds = environment(root, sources[4])
    records, times = [], []
    for seed in v3.SEEDS:
        splits = [lab.partition(src, i, seed) for i, src in enumerate(sources)]
        if timing:
            times.extend(benchmark(seed, splits))
        core = np.vstack([np.vstack(b) for b in splits])
        x = np.vstack((core, *motion[seed], digits[seed], sounds[seed],
                       new_digits[seed], new_sounds[seed]))
        assert len(x) == 2400 + 60 + 80 + 80
        for name, draw, z in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z[:2400], 6)]
            rows = v3.trajectory(seed, name, draw, blocks)
            prev.lab4.details(rows, blocks, name, z[2400:2460])
            prev.sound_scores(rows[-1], blocks, z[2460:2540])
            extra(rows[-1], blocks, z[2540:])
            records.extend(rows)
        print("Bölme", seed, "tamamlandı", flush=True)
    rows = v3.aggregate(records)
    verify(rows)
    return rows, times


def report(rows):
    def values(name, col="yeni_ses_dogru6"):
        v = {r["seed"]: r[col] for r in rows if r["yontem"] == name and r["oda"] == 6}
        return np.array([v[s] for s in v3.SEEDS])

    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name)
        print(name, a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}")
    d = values(SHARED) - values(INDEP)
    support = d.mean() > 0 and (d > 0).sum() >= 4
    keep = (support and values(SHARED).mean() > values(prev.MAIN).mean()
            and values(SHARED).mean() > values(prev.SHUFFLE).mean()
            and values(SHARED, "yeni_ses_karisma6").mean() < values(prev.MAIN, "yeni_ses_karisma6").mean()
            and values(SHARED, "dogruluk").mean() >= values(prev.MAIN, "dogruluk").mean())
    print("Ortak eksi ayrı", d.round(3), "Destek", bool(support), "Sürdür", bool(keep))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE/"results.csv")
    p.add_argument("--timing", type=Path)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows, times = run(args.data, args.offline, args.timing is not None)
    report(rows)
    v3.write(rows, args.output)
    if args.timing:
        v3.write(times, args.timing)
