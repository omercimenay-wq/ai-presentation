"""006 · Işığı ortada dağıtmanın etkisiyle eğitimsiz oda seçimi."""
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
    "lab005", HERE.parent / "005-kodlu-seritler" / "deney.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
lab, v3, lab4 = old.lab, old.v3, old.prev
import veri  # 001 üzerinden V3'ün sabit veri hazırlığı

MAIN, NATURAL, MIXED, SHUFFLE = "isik40", "gecis40", "daginik40", "karisik40"
N_DRAW = 32
SOUND = (1, 4)


def spread(v):
    """Kenarın dışına gidecek payı yerinde bırak. Toplam ışık değişmez."""
    out = v * .5
    out[..., 1:] += .25 * v[..., :-1]
    out[..., :-1] += .25 * v[..., 1:]
    out[..., 0] += .25 * v[..., 0]
    out[..., -1] += .25 * v[..., -1]
    return out


def halves(x, length):
    """x boyutları örnek × katman × kanal. Her başlangıç için iki yarıyı işle."""
    n = x.shape[1] - length + 1
    front = x[:, :n]
    back = x[:, length-1:]
    for i in range(1, length//2):
        front = spread(front) * x[:, i:i+n]
        j = length - 1 - i
        back = spread(back) * x[:, j:j+n]
    # Yayılım simetrik. Arka yarıyı ters okumak toplam çıkışı aynen verir.
    return spread(front), back


def optical_fields(x):
    x = np.asarray(x, dtype=float)
    assert x.shape[1:] == (8, 8) and np.all((0 <= x) & (x <= 1))
    for layers in (x, x.transpose(0, 2, 1)):
        for material in (layers, 1-layers):
            for length in (2, 4, 8):
                a, b = halves(material, length)
                mixed = (a.mean(axis=2) * b.mean(axis=2)).mean(axis=1)
                yield a, b, mixed


def read(fields, permutation=None):
    """A ve B, pencere başına ortalama. Toplamlarla aynı orana sahiptir."""
    normal, mixed = [], []
    for a, b, baseline in fields:
        if permutation is not None:
            a = a[..., permutation]
        normal.append((a*b).mean(axis=(1, 2)))
        mixed.append(baseline)
    x, y = np.column_stack(normal), np.column_stack(mixed)
    ratio = np.divide(x-y, x+y, out=np.zeros_like(x), where=(x+y) > 0)
    return ratio, x, y


def profile(x):
    base = lab.signatures(x)["sirali28"]
    return np.column_stack((base, read(optical_fields(x))[0]))


def views(x):
    base = lab.signatures(x)["sirali28"]
    fields = list(optical_fields(x))
    ratio, a, b = read(fields)
    yield MAIN, 0, np.column_stack((base, ratio))
    yield NATURAL, 0, np.column_stack((base, a))
    yield MIXED, 0, np.column_stack((base, b))
    yield "isik12", 0, ratio
    yield "sirali28", 0, base
    z, _, calls = old.profile(x, old.CODE)
    assert calls == 39
    np.testing.assert_allclose(z[:, :28], base, rtol=0, atol=1e-12)
    yield old.CODE, 0, z
    yield "bolgesel28", 0, v3.v2.local_profile(x)
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat
    for draw in range(N_DRAW):
        order = np.random.default_rng(60600 + draw).permutation(8)
        permuted = read(fields, order)[0]
        yield SHUFFLE, draw, np.column_stack((base, permuted))
        w = np.random.default_rng(7000 + draw).normal(size=(64, 40)) / np.sqrt(40)
        yield "rastgele40", draw, flat @ w


def speech(source):
    """Beş tohumun tüm FSDD bölümlerini dışla. Yalnız test konuşmacısını kullan."""
    x, labels, groups = source
    indexed = np.arange(len(x)), labels, groups
    splits = {s: lab.partition(indexed, 1, s) for s in v3.SEEDS}
    blocked = np.zeros(len(x), bool)
    for triple in splits.values():
        blocked[np.concatenate(triple)] = True
    extra = {}
    for seed, (ref, cal, test) in splits.items():
        pool = np.isin(groups, groups[test]) & ~blocked
        assert not np.isin(groups[pool], groups[np.r_[ref, cal]]).any()
        rng = np.random.default_rng(61200 + seed)
        ix = np.concatenate([rng.choice(np.flatnonzero(pool & (labels == k)), 4, replace=False)
                             for k in range(10)])
        assert len(np.unique(ix)) == 40 and not blocked[ix].any()
        blocked[ix] = True
        extra[seed] = x[ix]
    return extra


def environment(root, source):
    """Her test katından ESC-10 dışı 40 sınıf. Özgün kayıt bir kez kullanılır."""
    result = {}
    with ZipFile(root / "esc.zip") as z:
        meta = next(k for k in z.namelist() if k.endswith("/meta/esc50.csv"))
        rows = list(csv.DictReader(io.StringIO(z.read(meta).decode())))
        blocked = {r["src_file"] for r in rows if r["esc10"] == "True"}
        labels = sorted({int(r["target"]) for r in rows if r["esc10"] == "False"})
        assert len(labels) == 40
        _, y, g = source
        for seed in v3.SEEDS:
            ref, cal, test = lab.partition((np.arange(len(y)), y, g), 4, seed)
            fold, = np.unique(g[test])
            assert fold not in g[np.r_[ref, cal]]
            rng = np.random.default_rng(61300 + seed)
            waves = []
            for k in labels:
                pool = [r for r in rows if r["esc10"] == "False" and int(r["target"]) == k
                        and int(r["fold"]) == fold and r["src_file"] not in blocked]
                r = pool[rng.integers(len(pool))]
                blocked.add(r["src_file"])
                data = z.read(meta.split("/")[0]+"/audio/"+r["filename"])
                waves.append(veri.audio_block(data))
            maps = veri.spectrum(np.stack(waves))
            result[seed] = maps / np.maximum(maps.max(axis=(1, 2), keepdims=True), 1e-15)
    return result


def sound_scores(row, blocks, held):
    """Gerçek kaynak yalnız sonradan puanlamada. Altı oda açık."""
    n = 2 * lab.SIZES[2]
    correct = row["k_1_1"] + row["k_4_4"]
    crossed = row["k_1_4"] + row["k_4_1"]
    row.update(ses_dogru6=100*correct/n, ses_karisma6=100*crossed/n,
               ses_diger6=100*(n-correct-crossed)/n)
    bank = v3.Bank(held.shape[1], row["yontem"] != "harita64")
    for ref, _, _ in blocks:
        bank.add(ref)
    d = bank.distances(held)
    pred = d.argmin(axis=1)
    keep = v3.gap(d) > row["esik"]
    truth = np.repeat(SOUND, len(held)//2)
    hit = pred == truth
    row.update(ek_ses_n=len(held), ek_ses_dogru6=v3.pct(hit),
               ek_ses_karisma6=v3.pct(pred == 5-truth), ek_ses_aski=v3.pct(~keep),
               ek_ses_kabul=v3.pct(hit[keep]) if keep.any() else np.nan)
    row.update({f"ek_ses_{i}_{j}": int(np.sum((truth == i) & (pred == j)))
                for i in SOUND for j in range(6)})


def verify(rows):
    """005'in ortak beş kuralının tüm ortak ölçümlerini denetle."""
    with (old.HERE / "results.csv").open(encoding="utf8") as file:
        prior = {(int(r["seed"]), r["yontem"], int(r["oda"])): r for r in csv.DictReader(file)}
    checked = set()
    for row in rows:
        key = row["seed"], row["yontem"], row["oda"]
        if key not in prior:
            continue
        saved = prior[key]
        for col in (row.keys() & saved.keys()) - {"yontem"}:
            assert abs(float(saved[col]) - row[col]) < 1e-7, (key, col)
        checked.add(key)
    assert len(checked) == 5 * 5 * 5
    print("005 ile eşleşen satır", len(checked))


def benchmark(seed, splits):
    batch = np.vstack([ref[:40] for ref, _, _ in splits])
    methods = {old.CODE: lambda x: old.profile(x, old.CODE)[0], MAIN: profile}
    for x in (splits[seed-101][0][:1], batch):
        for op in methods.values():
            op(x)
        for i in range(5):
            names = list(methods)[::1 if (seed+i) % 2 else -1]
            times = {}
            for name in names:
                t0 = perf_counter_ns()
                methods[name](x)
                times[name] = perf_counter_ns() - t0
            yield dict(seed=seed, paket=len(x), tekrar=i+1, ilk=names[0],
                       kod40_ns=times[old.CODE], isik40_ns=times[MAIN])


def run(root, offline, timing):
    sources = lab.load_all(root, offline)
    motion = lab4.reserve(sources)
    digits = speech(sources[1])
    sounds = environment(root, sources[4])
    records, times = [], []
    for seed in v3.SEEDS:
        splits = [lab.partition(src, i, seed) for i, src in enumerate(sources)]
        if timing:
            times.extend(benchmark(seed, splits))
        core = np.vstack([np.vstack(b) for b in splits])
        x = np.vstack((core, *motion[seed], digits[seed], sounds[seed]))
        assert len(x) == 2400 + 60 + 80
        for name, draw, z in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z[:len(core)], 6)]
            rows = v3.trajectory(seed, name, draw, blocks)
            lab4.details(rows, blocks, name, z[len(core):-80])
            sound_scores(rows[-1], blocks, z[-80:])
            records.extend(rows)
        print("Bölme", seed, "tamamlandı", flush=True)
    rows = v3.aggregate(records)
    verify(rows)
    return rows, times


def report(rows):
    def values(name, col):
        series = {r["seed"]: r[col] for r in rows if r["yontem"] == name and r["oda"] == 6}
        return np.array([series[s] for s in v3.SEEDS])

    def delta(other, col):
        return values(MAIN, col) - values(other, col)

    supported = True
    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name, "ses_dogru6")
        d = delta(name, "ses_dogru6")
        print(name, a.round(3), f"{a.mean():.3f} ± {a.std(ddof=1):.3f}",
              "006 farkı", d.round(3), "genel", round(values(name, "dogruluk").mean(), 3))
        if name in (NATURAL, MIXED, SHUFFLE):
            supported = supported and d.mean() > 0 and sum(d > 0) >= 4
    keep = (supported and delta(old.CODE, "ses_dogru6").mean() > 0
            and delta(old.CODE, "ses_karisma6").mean() < 0
            and delta(old.CODE, "dogruluk").mean() >= 0
            and delta(old.CODE, "ek_ses_dogru6").mean() > 0)
    print("Destek", bool(supported), "Sürdür", bool(keep))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE / "results.csv")
    p.add_argument("--timing", type=Path, help="İsteğe bağlı süre CSV'si")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows, times = run(args.data, args.offline, args.timing is not None)
    report(rows)
    v3.write(rows, args.output)
    if args.timing:
        v3.write(times, args.timing)
