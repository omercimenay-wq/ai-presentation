"""V1.11 yan deneyi. Özgün tepkilerin ölçeği ile sıralı tepkileri oku."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from FPR_deney_v1_11 import BASE, SORTED, v3, v7, v8, v10

FIXED = "sabit"
profile = v3.v2.local_profile


def banks(x):
    refs = np.vstack([room[:240] for room in np.split(x, 6)])
    a, b = profile(refs), profile(v10.ordered(refs))
    original, ranked, fixed = [v3.Bank(28, True) for _ in range(3)]
    for i, j in zip(np.split(a, 6), np.split(b, 6), strict=True):
        original.add(i)
        ranked.add(j)
        # Sıralı merkez. Ölçek için sadece özgün referansların iki toplamı.
        fixed.centers.append(j.mean(axis=0))
        fixed.sums += i.sum(axis=0)
        fixed.squares += (i*i).sum(axis=0)
        fixed.n += len(i)
    assert fixed.n == original.n == ranked.n == 1440
    np.testing.assert_array_equal(fixed.centers, ranked.centers)
    np.testing.assert_array_equal(fixed.sums, original.sums)
    np.testing.assert_array_equal(fixed.squares, original.squares)
    return {BASE: original, SORTED: ranked, FIXED: fixed}


def run(root, offline):
    with (HERE.parents[1] / "cihaz.csv").open(encoding="utf8") as f:
        check = {(int(r["seed"]), r["cihaz"], r["yontem"]): r
                 for r in csv.DictReader(f) if r["grup"] == "kosu"}
    result = []
    pairs = v8.pairs(root)
    for seed, core in v7.prepare(root, offline):
        s, old, groups = next(pairs)
        assert seed == s
        np.testing.assert_array_equal(old, np.split(core, 6)[5][320:400])
        rooms = banks(core)
        for device, x in zip(v8.DEVICES, groups["kosu"][1:], strict=True):
            row = dict(seed=seed, cihaz=device, n=len(x))
            a, b = profile(x), profile(v10.ordered(x))
            choices = {}
            for name, bank in rooms.items():
                z = a if name == BASE else b
                p = bank.distances(z).argmin(axis=1)
                choices[name] = p
                row[name] = v3.pct(p == 5)
                for j in range(6):
                    count = int((p == j).sum())
                    row[f"{name}_oda_{j}"] = count
                    if name != FIXED:
                        assert count == int(check[seed, device, name][f"oda_{j}"])
            row["sabit_eksi_v5"] = row[FIXED] - row[BASE]
            row["sabit_eksi_sirali"] = row[FIXED] - row[SORTED]
            row["degisen"] = int((choices[FIXED] != choices[SORTED]).sum())
            result.append(row)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE/"sonuclar.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    for device in v8.DEVICES:
        sub = [r for r in rows if r["cihaz"] == device]
        assert [r["seed"] for r in sub] == list(v3.SEEDS)
        for key in (BASE, SORTED, FIXED, "sabit_eksi_v5", "sabit_eksi_sirali"):
            d = np.array([r[key] for r in sub])
            print(device, key, d.round(3), f"{d.mean():+.4f} ± {d.std(ddof=1):.4f}")
            if device == "saat" and key == "sabit_eksi_v5":
                print("Destek", v10.supported(d))
    v3.write(rows, args.output)
