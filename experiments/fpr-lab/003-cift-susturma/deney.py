"""003 · Yakın iki şeridi susturmanın ortak yankısıyla oda seçimi."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "lab001", HERE.parent / "001-darbe-sirasi" / "deney.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
v3 = lab.v3
CONTROLS = ("sirali28", "arti40", "birlikte40", "tekler40")


def mute(x, axis, *indices):
    """Şeritler maske öncesindeki ölçeği koruyan ayrı bir kopyada sıfırlanır."""
    y = x.copy()
    np.moveaxis(y, axis, 1)[:, list(indices), :] = 0
    return y


def echo(x, limit):
    _, _, hv, vh = lab.paths(x, limit)
    return hv - vh


def probe(x):
    """Üç basınç sınırı × iki eksen × iki aralık. Her girdi bağımsızdır."""
    x = np.asarray(x, dtype=float)
    assert x.shape[1:] == (8, 8)
    norm = np.maximum(np.linalg.norm(x, axis=(1, 2)), 1e-15)
    parts = {name: [] for name in ("fark", "arti", "birlikte", "tekler")}
    far_max = 0.
    for limit in lab.LIMITS:
        original = echo(x, limit)
        for axis in (1, 2):
            single = [echo(mute(x, axis, i), limit) - original for i in range(8)]
            for gap in (1, 2, 3):
                sums = {k: np.zeros(len(x)) for k in parts}
                for i in range(8 - gap):
                    j = i + gap
                    t = single[i] + single[j]
                    b = echo(mute(x, axis, i, j), limit) - original
                    if gap == 3:
                        far_max = max(far_max, float(np.max(np.abs(b - t))))
                        continue
                    for key, field in (("fark", b - t), ("arti", b + t),
                                       ("birlikte", b), ("tekler", t)):
                        sums[key] += np.sum(field ** 2, axis=(1, 2))
                if gap < 3:
                    for key, energy in sums.items():
                        parts[key].append(np.sqrt(energy / (8 - gap)) / norm)
    if far_max > 1e-12:
        raise ArithmeticError("Uzak şeritlerde beklenmeyen etkileşim")
    return {key: np.column_stack(cols) for key, cols in parts.items()}, far_max


def views(x, parts):
    flat = x.reshape(len(x), 64)
    yield "harita64", 0, flat
    for draw in range(32):
        w = np.random.default_rng(7000 + draw).normal(size=(64, 40)) / np.sqrt(40)
        yield "rastgele40", draw, flat @ w
    yield "bolgesel28", 0, v3.v2.local_profile(x)
    base = lab.signatures(x)["sirali28"]
    yield "sirali28", 0, base
    yield "fark12", 0, parts["fark"]
    for key, z in parts.items():
        yield key + "40", 0, np.column_stack((base, z))


def diagnose(blocks, name, rows):
    """Yalnızca raporlama. Üç odadaki mesafeleri koruyarak üç aday ekle."""
    bank = v3.Bank(blocks[0][0].shape[1], name != "harita64")
    for ref, _, _ in blocks[:3]:
        bank.add(ref)
    test = np.vstack([b[2] for b in blocks[:3]])
    old = bank.distances(test)
    # Bank.add ölçeği de değiştirirdi. Burada yalnız merkez ekleniyor.
    bank.centers.extend(b[0].mean(axis=0) for b in blocks[3:])
    fixed = bank.distances(test)
    np.testing.assert_allclose(fixed[:, :3], old, rtol=0, atol=1e-12)
    truth = np.repeat(np.arange(3), lab.SIZES[2])
    right = old.argmin(axis=1) == truth
    pred = fixed.argmin(axis=1)
    lost = right & (pred >= 3)
    twin = lost & (pred == truth + 3)
    assert np.isclose(v3.pct(right), rows[1]["ilk_uc"])
    assert np.sum(right) - np.sum(lost) == np.sum(pred == truth)
    last = rows[-1]
    last.update(once_dogru=right.sum(), yeniye_kayip=lost.sum(),
                ese_kayip=twin.sum(), sabit_ilk_uc=v3.pct(pred == truth),
                ayni_tur_hata=last["tur"] - last["dogruluk"],
                farkli_tur_hata=100 - last["tur"])
    near = sum(last[f"k_{i}_{(i + 3) % 6}"] for i in range(6))
    assert np.isclose(100 * near / last["n"], last["ayni_tur_hata"])


def run(sources):
    records = []
    for seed in v3.SEEDS:
        splits = [lab.partition(src, i, seed) for i, src in enumerate(sources)]
        maps = np.vstack([np.vstack(b) for b in splits])
        parts, far_max = probe(maps)
        for name, draw, z in views(maps, parts):
            assert np.isfinite(z).all()
            blocks = [np.split(a, np.cumsum(lab.SIZES)[:-1]) for a in np.split(z, 6)]
            rows = v3.trajectory(seed, name, draw, blocks)
            diagnose(blocks, name, rows)
            if name == "fark40":
                rows[-1]["uzak_maks_x1e16"] = far_max * 1e16
            records.extend(rows)
        print(f"Bölme {seed}, uzak çiftlerde en büyük mutlak fark {far_max:.3g}",
              flush=True)
    return v3.aggregate(records)


def report(rows):
    def values(name, key="dogruluk"):
        a = {r["seed"]: r[key] for r in rows if r["oda"] == 6 and r["yontem"] == name}
        return np.array([a[s] for s in v3.SEEDS])

    for name in dict.fromkeys(r["yontem"] for r in rows):
        a = values(name)
        print(f"{name:12} {a.mean():.2f} ± {a.std(ddof=1):.2f}", a.round(3))
    supported = values("fark40", "ayni_tur_hata").mean() < values(
        "sirali28", "ayni_tur_hata").mean()
    for ref in CONTROLS:
        delta = values("fark40") - values(ref)
        print(f"Fark40 eksi {ref}: {delta.mean():+.2f} ± {delta.std(ddof=1):.2f}",
              delta.round(3), f"({sum(delta > 0)}/5)")
        supported = supported and delta.mean() > 0 and sum(delta > 0) >= 4
    print("Plan ölçütü karşılandı mı?", bool(supported))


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
