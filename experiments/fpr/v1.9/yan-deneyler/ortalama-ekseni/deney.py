"""Yalnız ortalama eksenini değiştir. Eski sayımları V1.9 ile denetle."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_9 as v9
from FPR_deney_v1_9 import v7, v8, v3


def views(x):
    freq = v9.collapse(x)
    time = v9.collapse(x.transpose(0, 2, 1)).transpose(0, 2, 1)
    # Zaman ortalaması her satırın iki yarısının toplamlarını korur.
    np.testing.assert_allclose(time.reshape(-1, 8, 2, 4).sum(3),
                               x.reshape(-1, 8, 2, 4).sum(3), atol=1e-13)
    return {v9.RAW: x.reshape(-1, 64), v9.AVG: freq.reshape(-1, 64),
            "zaman": time.reshape(-1, 64)}


def run(root, offline):
    with (v9.HERE / "cihaz.csv").open(encoding="utf8") as f:
        ref = {(int(r["seed"]), r["cihaz"], r["yontem"]): r
               for r in csv.DictReader(f) if r["grup"] == "kosu"}
    rows = []
    for seed, core in v7.prepare(root, offline):
        if seed == v3.SEEDS[0]:
            pair = v8.pairs(root)
        s, check, groups = next(pair)
        assert seed == s
        np.testing.assert_array_equal(check, np.split(core, 6)[5][320:400])
        banks = {name: v8.setup(z, v9.RAW) for name, z in views(core).items()}
        for device, x in zip(v8.DEVICES, groups["kosu"][1:], strict=True):
            row = dict(seed=seed, cihaz=device, n=len(x))
            for key, z in views(x).items():
                stats, _, _ = v8.score(*banks[key], z)
                if key != "zaman":
                    v8.verify(stats, ref[seed, device, key])
                row[key] = stats["wisdm"]
                row[key+"_har"] = stats["har"]
            row["zaman_eksi_frekans"] = row["zaman"] - row[v9.AVG]
            row["tam_eksi_zaman"] = row[v9.RAW] - row["zaman"]
            rows.append(row)
        print(seed, flush=True)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    v3.write(rows, HERE / "sonuclar.csv")
    for dev in v8.DEVICES:
        for col in (v9.RAW, v9.AVG, "zaman", "zaman_eksi_frekans", "tam_eksi_zaman"):
            a = np.array([r[col] for r in rows if r["cihaz"] == dev])
            print(dev, col, a.mean(), a.std(ddof=1), sum(a > 0))
