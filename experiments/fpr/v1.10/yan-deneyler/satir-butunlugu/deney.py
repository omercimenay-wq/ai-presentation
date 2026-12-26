"""V1.10 yan deneyi · Her bölgedeki satırları bütün olarak sırala."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_10 as v10
from FPR_deney_v1_10 import v3, v7, v8, RAW, SORT


def together(x):
    # (örnek, üst/alt, sol/sağ, satır, sütun)
    a = x.reshape(-1, 2, 4, 2, 4).swapaxes(2, 3)
    keys = [a[..., j] for j in (3, 2, 1, 0)] + [a.sum(axis=-1)]
    order = np.lexsort(keys, axis=-1)
    b = np.take_along_axis(a, order[..., None], axis=3)
    return b.swapaxes(2, 3).reshape(-1, 8, 8)


def views(x):
    block = together(x)
    ranked = v10.ordered(x)
    np.testing.assert_array_equal(v10.ordered(block), ranked)
    np.testing.assert_array_equal(together(block), block)
    # Satırların özgün sırası ters çevrilse de aynı sonuç çıkmalı.
    rev = x.reshape(-1, 2, 4, 8)[:, :, ::-1].reshape(-1, 8, 8)
    np.testing.assert_array_equal(together(rev), block)
    return {k: z.reshape(-1, 64) for k, z in ((RAW, x), (SORT, ranked), ("birlikte", block))}


def run(root, offline):
    with (v10.HERE / "cihaz.csv").open(encoding="utf8") as f:
        old = {(int(r["seed"]), r["cihaz"], r["yontem"]): r
               for r in csv.DictReader(f) if r["grup"] == "kosu"}
    paired = v8.pairs(root)
    rows = []
    for seed, core in v7.prepare(root, offline):
        s, check, groups = next(paired)
        assert s == seed
        np.testing.assert_array_equal(check, np.split(core, 6)[5][320:400])
        banks = {k: v8.setup(z, RAW) for k, z in views(core).items()}
        for dev, data in zip(v8.DEVICES, groups["kosu"][1:], strict=True):
            row = dict(seed=seed, cihaz=dev, n=len(data))
            for k, z in views(data).items():
                r, main, _ = v8.score(*banks[k], z)
                if k in (RAW, SORT):
                    for j in range(6):
                        col = f"oda_{j}"
                        assert r[col] == int(old[seed, dev, k][col])
                row[k] = r["wisdm"]
                row[k+"_aski"] = r["aski"]
                row[k+"_alti"] = main["dogruluk"]
                row[k+"_F1"] = main["makro_F1"]
                for i in range(6):
                    row[f"{k}_oda_{i}"] = r[f"oda_{i}"]
            row["birlikte_eksi_sutun"] = row["birlikte"] - row[SORT]
            row["tam_eksi_birlikte"] = row[RAW] - row["birlikte"]
            rows.append(row)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE/"sonuclar.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    for device in v8.DEVICES:
        r = [a for a in rows if a["cihaz"] == device]
        assert len(r) == 5
        for key in (RAW, SORT, "birlikte", "birlikte_eksi_sutun", "tam_eksi_birlikte"):
            d = np.array([a[key] for a in r])
            print(device, key, d.round(3), f"{d.mean():+.4f} ± {d.std(ddof=1):.4f}")
            if key == "birlikte_eksi_sutun":
                print("Destek", v10.supported(d))
    v3.write(rows, args.output)
