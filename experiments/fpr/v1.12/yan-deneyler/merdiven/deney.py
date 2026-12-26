"""V1.12 · Kişi sayısını ve kişi başına pencere sayısını eşleştirerek merdiven testi."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from FPR_deney_v1_12 import v3, v7, v8, v10, veri, BASE, NEW, profile

METHODS = {BASE: v3.v2.local_profile, NEW: profile,
           "harita64": lambda x: x.reshape(-1, 64)}


def stairs(root, device):
    """C kodunu veri arşivinin anahtarından denetle. Kişi bilgisi yerelde kalır."""
    samples, people = [], []
    with veri.inside(root, "wisdm.zip", "wisdm-dataset.zip") as z:
        assert b"stairs = C" in z.read("wisdm-dataset/activity_key.txt").splitlines()
        for k in sorted(z.namelist()):
            if not k.startswith(f"wisdm-dataset/raw/{device}/accel/") or not k.endswith(".txt"):
                continue
            person = Path(k).stem.split("_")[1]
            records = []
            for line in z.read(k).splitlines():
                fields = line.strip().rstrip(b";").split(b",")
                if len(fields) == 6 and fields[1] == b"C":
                    assert fields[0].decode().strip() == person
                    records.append(fields[2:])
            if records:
                for sample in v8.windows(np.asarray(records, float)):
                    samples.append(sample)
                    people.append(person)
    x = veri.spectrum(np.asarray(samples))
    x /= np.maximum(x.max(axis=(1, 2), keepdims=True), 1e-15)
    assert np.isfinite(x).all() and x.shape == (len(people), 8, 8)
    return x, np.array(people)


def matched(root):
    data = [stairs(root, device) for device in ("phone", "watch")]
    groups = [a[1] for a in data]
    used = [np.zeros(len(g), bool) for g in groups]
    for seed, original, pairs in v8.pairs(root):
        ids, phone, watch = pairs["kosu"]
        indices = v8.select(groups, used, ids, seed)
        people = groups[0][indices[0]]
        # V1.8'in test kişileri arasında kal. Her kişi dört koşulda da eşit sayıda.
        ix = np.concatenate([np.flatnonzero(ids == person)[:n]
                             for person, n in zip(*np.unique(people, return_counts=True))])
        np.testing.assert_array_equal(people, ids[ix])
        other = [a[0][idx] for a, idx in zip(data, indices, strict=True)]
        yield seed, original, len(np.unique(people)), (phone, watch), ix, other


def run(root, offline):
    with (HERE.parents[1]/"cihaz.csv").open(encoding="utf8") as f:
        main = {(int(r["seed"]), r["cihaz"], r["yontem"]): r
                for r in csv.DictReader(f) if r["grup"] == "kosu"}
    cases = matched(root)
    rows = []
    for seed, core in v7.prepare(root, offline):
        s, original, count, run_data, ix, stairs_data = next(cases)
        assert s == seed
        rooms = np.split(core, 6)
        np.testing.assert_array_equal(rooms[5][320:400], original)
        banks = {}
        for name, op in METHODS.items():
            bank = v3.Bank(64 if name == "harita64" else 28, name != "harita64")
            for room in rooms:
                bank.add(op(room[:240]))
            banks[name] = bank
        for device, jog, steps in zip(v8.DEVICES, run_data, stairs_data, strict=True):
            assert len(steps) == len(ix)
            for activity, x in (("kosu", jog), ("merdiven", steps)):
                row = dict(seed=seed, cihaz=device, etkinlik=activity, kisi=count, n=len(ix))
                for name, op in METHODS.items():
                    pred = banks[name].distances(op(x)).argmin(1)
                    if activity == "kosu":
                        saved = main[seed, device, name]
                        for j in range(6):
                            assert int(saved[f"oda_{j}"]) == int((pred == j).sum())
                        pred = pred[ix]
                    row[name] = v3.pct(pred == 5)
                    for j in range(6):
                        row[f"{name}_oda_{j}"] = int((pred == j).sum())
                row["fark"] = row[NEW] - row[BASE]
                rows.append(row)
        print(seed, len(ix), flush=True)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home()/".cache"/"fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--output", type=Path, default=HERE/"sonuclar.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    for dev in v8.DEVICES:
        for act in ("kosu", "merdiven"):
            sub = [r for r in rows if r["cihaz"] == dev and r["etkinlik"] == act]
            assert [r["seed"] for r in sub] == list(v3.SEEDS)
            for key in (*METHODS, "fark"):
                a = np.array([r[key] for r in sub])
                print(dev, act, key, a.round(2), f"{a.mean():.4f} ± {a.std(ddof=1):.4f}")
            if (dev, act) == ("saat", "merdiven"):
                print("Ölçüt", v10.supported(a))
    v3.write(rows, args.output)
