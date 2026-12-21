"""005 · Şeritleri aynı anda sustur, 004'ün yerel yankılarını geri oku."""
import argparse
import csv
import importlib.util
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab004", HERE.parent / "004-yanki-kaymasi" / "deney.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
lab, v3, mute = prev.lab, prev.v3, prev.prev.mute
TOL = 1e-12
DIRECT, CODE, PERIOD, SHIFT = "kayma40", "kod40", "uc40", "faz40"
TARGETS = ([(i,) for i in range(8)] +
           [(i, i+gap) for gap in (1, 2) for i in range(8-gap)])


def layout(words, offset=0):
    """Dışarıdaki sanal bitler sadece tablo için. Haritanın uçları bağlanmaz."""
    cycles = [(word, phase) for word in words for phase in range(len(word))]

    def bit(k, i):
        word, phase = cycles[k]
        return word[(phase+i) % len(word)] == '1'

    masks = [tuple(i for i in range(8) if bit(k, i)) for k in range(len(cycles))]
    rows = {target: [] for target in TARGETS}
    for r in range(8):
        window = range(r-1, r+2)
        lookup = {tuple(bit(k, i) for i in window): k for k in range(6)}
        assert len(lookup) == 6 and all(1 <= sum(t) <= 2 for t in lookup)
        for target in TARGETS:
            triple = tuple(i in target for i in window)
            if any(triple):
                rows[target].append((r, (lookup[triple] + offset) % 6))
    return masks, rows


TABLES = {CODE: layout(["001011"]), PERIOD: layout(["100", "011"]),
          SHIFT: layout(["001011"], offset=1)}


def responses(x, axis, ref, echo, method):
    """Aynı konumdan satır/sütun kopyala. Yankıları doğrusal olarak toplama."""
    if method == DIRECT:
        for target in TARGETS:
            yield target, echo(mute(x, axis, *target))
        return
    masks, rows = TABLES[method]
    fields = [echo(mute(x, axis, *mask)) for mask in masks]
    for target, choices in rows.items():
        result = ref.copy()
        for r, k in choices:
            if axis == 1:
                result[:, r, :] = fields[k][:, r, :]
            else:
                result[:, :, r] = fields[k][:, :, r]
        yield target, result


def profile(x, method, audit=None):
    """004'ün 40 bileşeni. İki yolda da maskesiz sonuç bir kez hesaplanır."""
    x = np.asarray(x, dtype=float)
    assert x.shape[1:] == (8, 8)
    size = (x*x).sum(axis=(1, 2))
    scale = np.maximum(np.sqrt(size), 1e-15)
    shared = [lab.quadrants(x) / scale[:, None]]
    order, shifts, strength = [], [], []
    calls = 0
    for limit in lab.LIMITS:
        _, _, hv, vh = lab.paths(x, limit)
        calls += 1
        ref = hv - vh
        shared.append(lab.quadrants((hv + vh) / 2 - x) / scale[:, None])
        order.append(lab.quadrants(ref) / scale[:, None])

        def echo(masked):
            nonlocal calls
            calls += 1
            return prev.prev.echo(masked, limit)

        for axis in (1, 2):
            single, pairs = [], {1: ([], []), 2: ([], [])}
            for target, field in responses(x, axis, ref, echo, method):
                if audit is not None:
                    audit((limit, axis, target), field)
                if len(target) == 1:
                    single.append(field - ref)
                    continue
                i, j = target
                t = single[i] + single[j]
                e, s = pairs[j-i]
                e.append(np.sum(((field-ref)-t)**2, axis=(1, 2)))
                s.append(np.sum(t*t, axis=(1, 2)))
            for gap, (e, s) in pairs.items():
                p = prev.positions(gap)
                a = prev.weights(np.column_stack(e), size) @ p
                b = prev.weights(np.column_stack(s), size) @ p
                shifts.append(a-b)
                strength.append(np.sqrt(sum(e) / (8-gap)) / scale)
    base = np.column_stack(shared + order)
    return np.column_stack([base, *shifts]), np.column_stack(strength), calls


def wide_error():
    """HHVV ve VVHH ile etki yarıçapını büyüt. Kod çözücü sabit."""
    x = np.random.default_rng(505).random((64, 8, 8))
    worst = 0.
    for limit in lab.LIMITS:
        def path(z, axes):
            for axis in axes:
                z = lab.tap(z, axis, limit)
            return z

        def echo(z):
            return path(z, (2, 2, 1, 1)) - path(z, (1, 1, 2, 2))

        ref = echo(x)
        for axis in (1, 2):
            for target, field in responses(x, axis, ref, echo, CODE):
                exact = echo(mute(x, axis, *target))
                worst = max(worst, float(np.max(np.abs(field - exact))))
    return worst


def views(x):
    # Yalnız sayısal denetim için geçici doğrudan alanlar. Karara girdi olmaz.
    truth = {}
    z, power, count = profile(x, DIRECT, truth.__setitem__)
    assert len(truth) == 126 and count == 129
    base = z[:, :28]
    yield DIRECT, 0, z, dict(yayilim=count, alan_fark=0., profil_fark=0.)
    for method in (CODE, PERIOD, SHIFT):
        errors = []

        def compare(key, field):
            errors.append(float(np.max(np.abs(field-truth[key]))))

        coded, _, calls = profile(x, method, compare)
        assert len(errors) == len(truth) and calls == 39
        yield method, 0, coded, dict(yayilim=calls, alan_fark=max(errors),
                                     profil_fark=float(np.max(np.abs(z-coded))))
    del truth
    yield "fark40", 0, np.column_stack((base, power)), {}
    yield "sirali28", 0, base, {}
    yield "bolgesel28", 0, v3.v2.local_profile(x), {}
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat, {}
    for draw in range(prev.N_DRAW):
        w = np.random.default_rng(7000 + draw).normal(size=(64, 40)) / np.sqrt(40)
        yield "rastgele40", draw, flat @ w, {}


def decisions(blocks, held):
    """Oda ve askı kararlarını örnek örnek, gerçek etiketi almadan kaydet."""
    bank = v3.Bank(40, True)
    result = []
    for n, (ref, _, _) in enumerate(blocks, 1):
        bank.add(ref)
        if n < 2:
            continue
        cal = np.vstack([b[1] for b in blocks[:n]])
        threshold = np.quantile(v3.gap(bank.distances(cal)), .1)
        test = np.vstack([b[2] for b in blocks[:n]])
        if n == 6:
            test = np.vstack((test, held))
        d = bank.distances(test)
        result.append(np.column_stack((d.argmin(axis=1), v3.gap(d) <= threshold)))
    return result


def benchmark(seed, splits):
    batch = np.vstack([ref[:40] for ref, _, _ in splits])
    for x in (splits[seed-101][0][:1], batch):
        methods = [DIRECT, CODE]
        for method in methods:
            profile(x, method)
        for rep in range(5):
            times = {}
            order = methods[::1 if (rep+seed) % 2 else -1]
            for method in order:
                start = perf_counter_ns()
                profile(x, method)
                times[method] = perf_counter_ns() - start
            yield dict(seed=seed, paket=len(x), tekrar=rep+1, ilk=order[0],
                       dogrudan_ns=times[DIRECT], kod_ns=times[CODE])


def check_reference(rows):
    """Yayımlanan 004 ile ortak altı yöntemin tüm ölçümlerini doğrula."""
    with (prev.HERE / "results.csv").open(encoding="utf8") as f:
        saved = {(int(a["seed"]), a["yontem"], int(a["oda"])): a for a in csv.DictReader(f)}
    checked = 0
    for r in rows:
        old = saved.get((r["seed"], r["yontem"], r["oda"]))
        if old is None:
            continue
        for k, value in old.items():
            if k != "yontem" and value != "":
                assert abs(float(value) - r[k]) < 1e-7, (r["seed"], r["yontem"], k)
        checked += 1
    assert checked == 6 * 5 * 5
    print("004 ile eşleşen satır", checked)


def run(sources, timing):
    extra = prev.reserve(sources)
    wide = wide_error()
    out, times = [], []
    for seed in v3.SEEDS:
        splits = [lab.partition(s, i, seed) for i, s in enumerate(sources)]
        if timing:
            times.extend(benchmark(seed, splits))
        core = np.vstack([np.vstack(part) for part in splits])
        x = np.vstack((core, *extra[seed]))
        assert len(x) == 2460
        original = None
        for name, draw, z, audit in views(x):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z[:len(core)], 6)]
            held = z[len(core):]
            rows = v3.trajectory(seed, name, draw, blocks)
            prev.details(rows, blocks, name, held)
            if audit:
                current = decisions(blocks, held)
                if name == DIRECT:
                    original = current
                for row, a, b in zip(rows, current, original, strict=True):
                    n = row["n"]
                    changed = np.sum(a[:n] != b[:n], axis=0)
                    row.update(oda_degisen=changed[0], aski_degisen=changed[1])
                    if row["oda"] == 6:
                        more = np.sum(a[n:] != b[n:], axis=0)
                        row.update(ek_oda_degisen=more[0], ek_aski_degisen=more[1],
                                   harita_n=len(x), **audit)
                        if name == CODE:
                            row["genis_fark"] = wide
            out.extend(rows)
        print("Bölme", seed, "tamamlandı", flush=True)
    rows = v3.aggregate(out)
    check_reference(rows)
    return rows, times


def report(rows, times):
    for name in dict.fromkeys(r["yontem"] for r in rows):
        rr = [r for r in rows if r["yontem"] == name]
        last = [r for r in rr if r["oda"] == 6]
        acc = np.array([r["dogruluk"] for r in last])
        print(name, f"{acc.mean():.3f} ± {acc.std(ddof=1):.3f}", acc.round(3))
        if name in (CODE, PERIOD, SHIFT):
            error = max(max(r["alan_fark"], r["profil_fark"]) for r in last)
            count = sum(r.get(k, 0) for r in rr for k in
                        ("oda_degisen", "aski_degisen", "ek_oda_degisen", "ek_aski_degisen"))
            print("En büyük hata", error, "değişen karar bayrakları", int(count),
                  "tam eşdeğerlik", bool(error <= TOL and count == 0))
    print("Geniş yayılımda en büyük fark", next(r["genis_fark"] for r in rows if "genis_fark" in r))
    if times:
        for n in (1, 240):
            ratios = []
            for seed in v3.SEEDS:
                group = [r for r in times if r["seed"] == seed and r["paket"] == n]
                a, b = (np.median([r[k] for r in group]) for k in ("dogrudan_ns", "kod_ns"))
                ratios.append(a/b)
            print("Paket", n, "hız oranları", np.round(ratios, 3),
                  "hız ölçütü", sum(x > 1 for x in ratios) >= 4)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE / "results.csv")
    p.add_argument("--timing", type=Path, help="Süreleri ayrı CSV dosyasına yaz")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        results, costs = run(lab.load_all(args.data, args.offline), args.timing is not None)
    report(results, costs)
    v3.write(results, args.output)
    if args.timing:
        v3.write(costs, args.timing)
