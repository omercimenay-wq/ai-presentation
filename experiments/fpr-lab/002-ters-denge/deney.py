"""FPR Lab 002. Aynı dört köşede iki tutarlı aktarımın çatışmasını ölç."""
import argparse
import csv
import importlib.util
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "001-darbe-sirasi"
spec = importlib.util.spec_from_file_location("lab001", PREV / "deney.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
v3 = lab.v3
GAPS = ((1, 1), (1, 2), (2, 1))
METHODS = ("harita64", "rastgele40", "bolgesel28", "sirali28", "ortak28",
           "yalniz12", "bagimsiz40", "mutlak40", "ters40")


def transfers(a, b, c, d):
    """Köşeler üstte a,b altta c,d. Son durum (a-t,b+t,c+t,d-t)."""
    additive = np.clip(((a + d) - (b + c)) / 4, -np.minimum(b, c), np.minimum(a, d))
    total = (a + d) + (b + c)
    product = np.divide(a*d - b*c, total, out=np.zeros_like(total, dtype=float),
                        where=total > 0)
    return additive, product


def moments(t, u):
    """Son eksen aynı bölgedeki dikdörtgenlerin konumlarıdır."""
    def avg(v):
        return v.mean(axis=-1)
    # Bölgedeki konumların tüm sıralı eşleştirmeleri (kendisiyle eşleşme dahil).
    # Pozitif/negatif kısımlar sayesinde karesel bir döngüye gerek kalmaz.
    cross = (avg(np.maximum(t, 0)) * avg(np.maximum(-u, 0)) +
             avg(np.maximum(-t, 0)) * avg(np.maximum(u, 0)))
    return (np.sqrt(avg(t*t)), np.sqrt(avg(u*u)), np.sqrt(cross),
            np.sqrt(avg(np.abs(t*u))), np.sqrt(avg(np.maximum(-t*u, 0))))


def profiles(x):
    x = np.asarray(x, dtype=float)
    assert x.ndim == 3 and x.shape[1:] == (8, 8) and np.min(x) >= 0
    scale = np.sqrt(np.mean(x*x, axis=(1, 2)))[:, None]
    q = x.reshape(len(x), 2, 4, 2, 4).transpose(0, 1, 3, 2, 4).reshape(-1, 4, 4, 4)
    base = [np.sqrt(np.mean(q*q, axis=(2, 3)))]
    independent, absolute, opposite = [], [], []
    for h, w in GAPS:
        a, b = q[:, :, :-h, :-w], q[:, :, :-h, w:]
        c, d = q[:, :, h:, :-w], q[:, :, h:, w:]
        t, u = transfers(a, b, c, d)
        m, n, cross, mag, rev = moments(t.reshape(len(x), 4, -1), u.reshape(len(x), 4, -1))
        base.extend((m, n))
        independent.append(cross)
        absolute.append(mag)
        opposite.append(rev)

    def join(parts):
        return np.column_stack(parts) / np.where(scale > 0, scale, 1.)
    return {"ortak28": join(base), "yalniz12": join(opposite),
            "bagimsiz40": join(base + independent), "mutlak40": join(base + absolute),
            "ters40": join(base + opposite)}


def views(x):
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat
    for draw in range(32):
        w = np.random.default_rng(7000 + draw).normal(size=(64, 40)) / np.sqrt(40)
        yield "rastgele40", draw, flat @ w
    yield "bolgesel28", 0, v3.v2.local_profile(x)
    yield "sirali28", 0, lab.signatures(x)["sirali28"]
    for name, z in profiles(x).items():
        yield name, 0, z


def diagnose(blocks, name, rows):
    """Önce yeni adaylar gelir, sonra ölçek güncellenir. Yalnız raporlama."""
    bank = v3.Bank(blocks[0][0].shape[1], name != "harita64")
    for train, _, _ in blocks[:3]:
        bank.add(train)
    test = np.vstack([b[2] for b in blocks[:3]])
    old = bank.distances(test)
    bank.centers.extend(b[0].mean(axis=0) for b in blocks[3:])
    fixed = bank.distances(test)
    np.testing.assert_allclose(old, fixed[:, :3], rtol=0, atol=1e-12)
    truth = np.repeat(np.arange(3), lab.SIZES[2])
    before = v3.pct(old.argmin(axis=1) == truth)
    frozen = v3.pct(fixed.argmin(axis=1) == truth)
    assert frozen <= before and np.isclose(before, rows[1]["ilk_uc"])
    rows[-1].update(sabit_ilk_uc=frozen, aday_farki=frozen - before,
                    olcek_farki=rows[-1]["ilk_uc"] - frozen)


def run(sources):
    all_rows = []
    for seed in v3.SEEDS:
        splits = [lab.partition(src, i, seed) for i, src in enumerate(sources)]
        maps = np.vstack([np.vstack(b) for b in splits])
        for name, draw, z in views(maps):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z, 6)]
            rows = v3.trajectory(seed, name, draw, blocks)
            diagnose(blocks, name, rows)
            all_rows.extend(rows)
        print("Bölme", seed, flush=True)
    return v3.aggregate(all_rows)


def reference_check(sources, path):
    """Sonradan eklenen betimleyici kontrol. Yalnız 240 referansı kullanır."""
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["seed", "kaynak", "n", "yontem", "sifir_ek_profil", "etkin_bilesen", "toplam_bilesen"])
        for seed in v3.SEEDS:
            for i, src in enumerate(sources):
                x = lab.partition(src, i, seed)[0]
                z = profiles(x)
                for method in ("ters40", "bagimsiz40"):
                    extra = z[method][:, 28:]
                    writer.writerow([seed, v3.NAMES[i], len(x), method, (extra == 0).all(axis=1).sum(),
                                     np.count_nonzero(extra), extra.size])


def report(rows):
    def scores(method, field):
        lookup = {r["seed"]: r[field] for r in rows if r["oda"] == 6 and r["yontem"] == method}
        return np.array([lookup[s] for s in v3.SEEDS])

    print("Yöntem, doğruluk ± ss, F1, askı, kabul, aday ve ölçek değişimi")
    for name in METHODS:
        a = scores(name, "dogruluk")
        extra = [scores(name, k).mean() for k in ("makro_F1", "aski", "kabul",
                                                "aday_farki", "olcek_farki")]
        print(f"{name:14s} {a.mean():.2f} ± {a.std(ddof=1):.2f}", *(f"{m:.2f}" for m in extra))
        if name != "ters40":
            delta = scores("ters40", "dogruluk") - a
            print(f"  ters40 farkı {delta.mean():+.2f} ± {delta.std(ddof=1):.2f}",
                  f"({sum(delta > 0)}/5)", np.round(delta, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "results.csv")
    parser.add_argument("--reference-check", type=Path, help="İsteğe bağlı referans tanısı CSV yolu")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        sources = lab.load_all(args.data, args.offline)
        results = run(sources)
        if args.reference_check:
            reference_check(sources, args.reference_check)
    report(results)
    v3.write(results, args.output)
