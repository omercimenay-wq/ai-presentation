"""V1.9 · Harita kontrolünde bölge içi satır ayrıntısını kaldır."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.8"))
import FPR_deney_v1_8 as v8
from FPR_deney_v1_8 import v3, v7, veri

RAW, AVG = "harita64", "satir_ort64"
GROUPS = ("v7", "kosu", "ek_kosu")


def collapse(x):
    """Örnek, bölge satırı, yerel satır, bölge sütunu, yerel sütun."""
    a = np.asarray(x, dtype=float).reshape(-1, 2, 4, 2, 4)
    return np.repeat(a.mean(axis=2, keepdims=True), 4, axis=2).reshape(-1, 8, 8)


def views(x):
    z = v8.views(x)
    z[AVG] = collapse(x).reshape(-1, 64)
    return z


def paired_windows(root):
    """V1.8 sırasını koru. Yeni çekilişten önce tüm eski koşu indislerini kapat."""
    old = v7.matched(root)
    phone, y, g = v7.device_data(root, "phone")
    data = [v8.jogging(root, device) for device in ("phone", "watch")]
    groups = [a[1] for a in data]
    used = [np.zeros(len(group), bool) for group in groups]
    pairs, excluded = {}, {}
    for seed in v3.SEEDS:
        ref, cal, test = veri.partition((np.arange(len(y)), y, g), 5, seed)
        check, p, w, _ = old[seed]
        np.testing.assert_array_equal(check, phone[test])
        assert len(test) == len(p) == len(w) == 80
        excluded[seed] = np.unique(g[np.r_[ref, cal]])
        pairs[seed] = {"v7": (np.sort(g[test]), p, w)}

    for tag, offset in (("kosu", 0), ("ek_kosu", 10000)):
        for seed in v3.SEEDS:
            quota = pairs[seed]["v7" if offset == 0 else "kosu"][0]
            idx = v8.select(groups, used, quota, seed + offset)
            ids = groups[0][idx[0]]
            assert not np.isin(ids, excluded[seed]).any()
            assert np.isin(ids, quota).all()
            samples = [a[0][ix] for a, ix in zip(data, idx, strict=True)]
            pairs[seed][tag] = (ids, *samples)
    n = sum(len(pairs[s][t][0]) for s in v3.SEEDS for t in GROUPS[1:])
    assert all(mask.sum() == n for mask in used)
    return old, pairs


def transitions(raw, avg):
    """İki kontrolün aynı WISDM örnekleri üzerindeki karar değişimleri."""
    a, b = raw == 5, avg == 5
    return dict(kayip=int((a & ~b).sum()), kazanc=int((~a & b).sum()),
                wisdm_har=int((a & (avg == 2)).sum()),
                har_wisdm=int(((raw == 2) & b).sum()),
                degisen=int((raw != avg).sum()))


def differences(meta, results, pred):
    r, f = results[RAW]
    a, g = results[AVG]
    delta = transitions(pred[RAW], pred[AVG])
    assert r["n"] == a["n"]
    assert r["oda_5"] - a["oda_5"] == delta["kayip"] - delta["kazanc"]
    return dict(**meta, n=r["n"], **delta,
                **{key: r[key] - a[key] for key in ("wisdm", "har", "hareket", "aski")},
                **{key: f[key] - g[key] for key in ("dogruluk", "makro_F1", "ilk_uc")})


def verify(rows, filename):
    keys = ("seed", "grup", "yontem", "cihaz")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v8.HERE / filename).open(encoding="utf8") as file:
        old = {key(r): r for r in csv.DictReader(file)}
    seen = set()
    for r in rows:
        if r["grup"] == "ek_kosu" or r["yontem"] == AVG:
            continue
        prior = old[key(r)]
        assert key(r) not in seen
        seen.add(key(r))
        for col in prior.keys() - set(keys):
            assert abs(float(prior[col]) - float(r[col])) < 1e-7, (key(r), col)
    assert seen == old.keys() and len(seen) == 120


def run(root, offline):
    devices, full, changes = [], [], []
    for seed, core in v7.prepare(root, offline):
        if seed == v3.SEEDS[0]:
            old, pairs = paired_windows(root)
        np.testing.assert_array_equal(old[seed][0], np.split(core, 6)[5][320:400])
        # İki haritada da V1.8'in ölçeklemesiz kuralı kullanılır.
        banks = {m: v8.setup(z, RAW if m == AVG else m) for m, z in views(core).items()}
        for tag, (ids, phone, watch) in pairs[seed].items():
            probes = views(np.vstack((phone, watch)))
            for j, device in enumerate(v8.DEVICES):
                meta = dict(seed=seed, grup=tag, cihaz=device)
                results, pred = {}, {}
                for name, z in probes.items():
                    probe = np.split(z, 2)[j]
                    row, main, _ = v8.score(*banks[name], probe)
                    results[name] = row, main
                    if name in (RAW, AVG):
                        pred[name] = banks[name][0].distances(probe).argmin(axis=1)
                    devices.append(dict(**meta, yontem=name, kisi_sayisi=len(np.unique(ids)), **row))
                    full.append(dict(**meta, yontem=name, **main,
                                     yanlis_wisdm=sum(main[f"k_{i}_5"] for i in range(5))))
                changes.append(differences(meta, results, pred))
        print(seed, "pencere / cihaz", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_8.csv")
    return devices, full, changes


def report(rows):
    supported = True
    for group in GROUPS:
        for device in v8.DEVICES:
            d = np.array([r["wisdm"] for r in rows if r["grup"] == group and r["cihaz"] == device])
            assert len(d) == 5
            print(group, device, d.round(3), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}",
                  f"({sum(d > 0)}/5)")
            if group == "kosu":
                supported = supported and d.mean() > 0 and sum(d > 0) >= 4
    print("V1.8 ölçütü karşılandı mı?", bool(supported))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        tables = run(args.data, args.offline)
    report(tables[-1])
    args.out.mkdir(parents=True, exist_ok=True)
    for filename, rows in zip(("cihaz.csv", "FPR_sonuclar_v1_9.csv", "farklar.csv"), tables, strict=True):
        v3.write(rows, args.out / filename)
