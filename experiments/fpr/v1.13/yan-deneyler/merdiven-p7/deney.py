"""V1.13 · V1.12'nin merdiven pencerelerine P7'siz kontrol ekle."""
import argparse
import csv
import importlib.util
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_13 as exp

prior = exp.v12.HERE / "yan-deneyler" / "merdiven"
spec = importlib.util.spec_from_file_location("stairs12", prior / "deney.py")
stairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stairs)
methods = {**stairs.METHODS, exp.NEW: exp.profile}


def run(root, offline):
    with (prior / "sonuclar.csv").open(encoding="utf8") as f:
        old = {(int(r["seed"]), r["cihaz"]): r for r in csv.DictReader(f)
               if r["etkinlik"] == "merdiven"}
    cases = stairs.matched(root)
    results = []
    for seed, core in exp.v7.prepare(root, offline):
        s, original, count, _, ix, steps = next(cases)
        rooms = np.split(core, 6)
        assert seed == s
        np.testing.assert_array_equal(rooms[5][320:400], original)
        ref = np.vstack([a[:240] for a in rooms])
        banks = {}
        for name, op in methods.items():
            z = op(ref)
            bank = exp.v3.Bank(z.shape[1], name != "harita64")
            for a in np.split(z, 6):
                bank.add(a)
            banks[name] = bank
        for dev, x in zip(exp.v8.DEVICES, steps, strict=True):
            saved = old.pop((seed, dev))
            n = len(x)
            assert n == len(ix) == int(saved["n"]) and count == int(saved["kisi"])
            row = dict(seed=seed, cihaz=dev, n=n, kisi=count)
            pred = {}
            for name, op in methods.items():
                y = banks[name].distances(op(x)).argmin(1)
                pred[name] = y
                row[name] = exp.v3.pct(y == 5)
                for i in range(6):
                    key = f"{name}_oda_{i}"
                    row[key] = int((y == i).sum())
                    if name != exp.NEW:
                        assert row[key] == int(saved[key])
            delta = row[exp.PREV] - row[exp.NEW]
            row.update(v12_eksi_v13=delta, v13_eksi_v5=row[exp.NEW]-row[exp.BASE],
                       **exp.v9.transitions(pred[exp.NEW], pred[exp.PREV]))
            assert np.isclose(delta, 100*(row["kazanc"]-row["kayip"])/n)
            results.append(row)
        print(seed, len(ix), flush=True)
    assert not old
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    for device in exp.v8.DEVICES:
        sub = [r for r in rows if r["cihaz"] == device]
        assert [r["seed"] for r in sub] == list(exp.v3.SEEDS)
        for key in (*methods, "v13_eksi_v5", "v12_eksi_v13"):
            a = np.array([r[key] for r in sub])
            print(device, key, a.round(3), a.mean(), a.std(ddof=1))
        if device == "saat":
            print("Destek", exp.v10.supported(a))
    exp.v3.write(rows, HERE / "sonuclar.csv")
