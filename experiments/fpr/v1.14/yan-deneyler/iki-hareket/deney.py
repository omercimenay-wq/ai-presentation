"""V1.14 yan deneyi. Aynı uzaklıklardan iki ya da altı adayla seçim."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_14 as e

METHODS = ("harita64", e.BASE, e.PREV, e.NEW)
PAIR = np.array([2, 5])


def features(x):
    z = e.v3.v2.local_profile(x)
    return {METHODS[0]: x.reshape(len(x), 64), e.BASE: z, e.PREV: z[:, e.KEEP], e.NEW: z}


def choices(d):
    """Gerçek kaynak olmadan iki kararı da aynı matriste hesapla."""
    all_six = d.argmin(1)
    two = PAIR[d[:, PAIR].argmin(1)]
    mask = np.isin(all_six, PAIR)
    np.testing.assert_array_equal(all_six[mask], two[mask])
    return {6: all_six, 2: two}


def run(root, offline):
    with (e.HERE / "FPR_sonuclar_v1_14.csv").open(encoding="utf8") as f:
        prior = {(int(r["seed"]), r["cihaz"], r["yontem"]): r for r in csv.DictReader(f)
                 if r["grup"] == "kosu" and r["yontem"] in METHODS}
    rows = []
    for (seed, core), (s, original, samples) in zip(
            e.v7.prepare(root, offline), e.v8.pairs(root), strict=True):
        assert s == seed
        rooms = np.split(core, 6)
        np.testing.assert_array_equal(rooms[5][320:400], original)
        refs = features(np.vstack([a[:240] for a in rooms]))
        har = rooms[2][320:400]
        ids, phone, watch = samples["kosu"]
        n = len(ids)
        probes = features(np.vstack((har, phone, watch)))
        predictions = {}
        for name, z in refs.items():
            bank = e.Fixed() if name == e.NEW else e.v3.Bank(z.shape[1], name != METHODS[0])
            for room in np.split(z, 6):
                bank.add(room)
            predictions[name] = choices(bank.distances(probes[name]))
        for j, dev in enumerate(e.v8.DEVICES):
            sl = slice(80+j*n, 80+(j+1)*n)
            for count in (6, 2):
                row = dict(seed=seed, cihaz=dev, aday=count, n_w=n, n_har=len(har))
                for name in METHODS:
                    p = predictions[name][count]
                    a, b = p[:80], p[sl]
                    if count == 6:
                        prev = prior.pop((seed, dev, name))
                        for i, block in ((2, a), (5, b)):
                            assert all(int(prev[f"k_{i}_{k}"]) == (block == k).sum() for k in range(6))
                    acc = e.v3.pct(b == 5)
                    rec = e.v3.pct(a == 2)
                    row.update({name+"_w": acc, name+"_har": rec, name+"_dengeli": (acc+rec)/2})
                for metric in ("w", "har", "dengeli"):
                    row["fark_"+metric] = row[e.NEW+"_"+metric] - row[e.PREV+"_"+metric]
                x, y = (predictions[m][count][sl] for m in (e.PREV, e.NEW))
                for k in range(5):
                    row[f"odadan_{k}"] = int(((x == k) & (y == 5)).sum())
                    row[f"odaya_{k}"] = int(((x == 5) & (y == k)).sum())
                assert np.isclose(n*row["fark_w"]/100,
                                  sum(row[f"odadan_{k}"]-row[f"odaya_{k}"] for k in range(5)))
                rows.append(row)
        print(seed, n, flush=True)
    assert not prior and len(rows) == 20
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    for device in e.v8.DEVICES:
        subset = [r for r in rows if r["cihaz"] == device and r["aday"] == 2]
        assert [r["seed"] for r in subset] == list(e.v3.SEEDS)
        d, h = (np.array([r[k] for r in subset]) for k in ("fark_w", "fark_dengeli"))
        print(device, d, h, "birlikte, destek", e.supported(d, h))
    e.v3.write(rows, HERE / "sonuclar.csv")
