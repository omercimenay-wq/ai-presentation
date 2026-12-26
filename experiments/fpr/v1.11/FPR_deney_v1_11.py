"""V1.11 · Bölge içi sıralamanın V1.5 yankı profiline etkisi."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.10"))
import FPR_deney_v1_10 as v10
from FPR_deney_v1_10 import v3, v7, v8, v9, veri

BASE, SORTED = "v5", "v5_sirali"
FRESH = "v11_kosu"
GROUPS = (*v10.GROUPS, FRESH)
STATIC = (0, 2, 3)  # P1, P3, P4


def views(x):
    data = v10.views(x)
    data[SORTED] = v3.v2.local_profile(v10.ordered(x))
    a, b = (data[k].reshape(-1, 4, 7) for k in (BASE, SORTED))
    np.testing.assert_allclose(a[:, :, STATIC], b[:, :, STATIC], rtol=0, atol=1e-12)
    return data


def paired_windows(root):
    """V1.10'un üç koşu çekilişinden sonra yalnız kullanılmamış indislerden al."""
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

    for offset, tag in enumerate(GROUPS[1:]):
        for seed in v3.SEEDS:
            quota = pairs[seed]["v7" if offset == 0 else "kosu"][0]
            idx = v8.select(groups, used, quota, seed + 10000*offset)
            ids = groups[0][idx[0]]
            assert not np.isin(ids, excluded[seed]).any()
            assert np.isin(ids, quota).all()
            samples = [a[0][ix] for a, ix in zip(data, idx, strict=True)]
            pairs[seed][tag] = (ids, *samples)
    n = sum(len(pairs[s][t][0]) for s in v3.SEEDS for t in GROUPS[1:])
    assert all(mask.sum() == n for mask in used)
    return old, pairs


def contributions(bank, probe):
    """Yalnız değerlendirme. Kareli HAR ve WISDM uzaklık farkının P1–P7 toplamları."""
    assert bank.standard and len(bank.centers) == 6
    var = bank.squares / bank.n - (bank.sums / bank.n)**2
    sd = np.sqrt(np.maximum(0., var))
    scale = np.where(sd > 1e-12, sd, 1.)
    har, wisdm = (((probe - bank.centers[i])/scale)**2 for i in (2, 5))
    parts = (har - wisdm).reshape(-1, 4, 7).sum(axis=1)
    d = bank.distances(probe)
    np.testing.assert_allclose(parts.sum(axis=1), d[:, 2]**2 - d[:, 5]**2, atol=1e-9, rtol=1e-10)
    return parts


def diagnostic(meta, parts):
    a, b = parts[BASE], parts[SORTED]
    np.testing.assert_allclose(a[:, STATIC], b[:, STATIC], atol=1e-9, rtol=1e-10)
    rows = []
    for i in range(7):
        rows.append(dict(**meta, n=len(a), yoklama=f"P{i+1}", v5=a[:, i].mean(),
                         v5_sirali=b[:, i].mean(), fark=(a[:, i]-b[:, i]).mean(),
                         ort_mutlak_fark=np.abs(a[:, i]-b[:, i]).mean()))
    return rows


def compare(meta, results, pred):
    a, b = pred[BASE], pred[SORTED]
    r, f = results[BASE]
    s, g = results[SORTED]
    delta = v9.transitions(a, b)
    assert r["n"] == s["n"] and r["oda_5"] - s["oda_5"] == delta["kayip"] - delta["kazanc"]
    return dict(**meta, n=len(a), **delta,
                **{k: r[k]-s[k] for k in ("wisdm", "har", "hareket", "aski")},
                **{k: f[k]-g[k] for k in ("dogruluk", "makro_F1", "ilk_uc")},
                harita_farki=results[v10.RAW][0]["wisdm"]-results[v10.SORT][0]["wisdm"],
                **{f"gecis_{i}_{j}": int(np.sum((a == i) & (b == j)))
                   for i in range(6) for j in range(6)})


def verify(rows, filename):
    keys = ("seed", "yontem") if filename == "aktarim.csv" else ("seed", "grup", "cihaz", "yontem")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v10.HERE / filename).open(encoding="utf8") as f:
        previous = {key(r): r for r in csv.DictReader(f)}
    checked = set()
    for r in rows:
        if r.get("grup") == FRESH or r["yontem"] == SORTED:
            continue
        prior = previous[key(r)]
        assert key(r) not in checked
        for col in prior.keys() - set(keys):
            np.testing.assert_allclose(float(prior[col]), float(r[col]), rtol=0, atol=1e-7,
                                       err_msg=str((key(r), col)))
        checked.add(key(r))
    assert checked == previous.keys() and len(checked) == (40 if len(keys) == 2 else 320)
    print("V1.10 ile eşleşti", filename, len(checked))


def summarize(changes, people):
    rows = []
    for tag in GROUPS:
        for device in v8.DEVICES:
            selected = [r for r in changes if r["grup"] == tag and r["cihaz"] == device]
            assert [r["seed"] for r in selected] == list(v3.SEEDS)
            d = np.array([r["wisdm"] for r in selected])
            per = np.array([np.mean(a) for a in people[tag, device].values()])
            rows.append(dict(grup=tag, cihaz=device, n=sum(r["n"] for r in selected),
                             v5_eksi_sirali=d.mean(), ss=d.std(ddof=1), dusus=int(sum(d > 0)),
                             kisi=len(per), kisi_esit_fark=100*per.mean(),
                             dusen_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0)),
                             destek=int(v10.supported(d))))
            print(tag, device, d.round(2), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}", flush=True)
    print("V1.10 ölçütü", all(r["destek"] for r in rows if r["grup"] == "kosu"))
    return rows


def run(root, offline):
    devices, full, changes, extra, diagnostics = [], [], [], [], []
    people = defaultdict(lambda: defaultdict(list))
    for seed, core in v7.prepare(root, offline):
        if seed == v3.SEEDS[0]:
            old, pairs = paired_windows(root)
        assert core.shape == (6*490, 8, 8)
        np.testing.assert_array_equal(old[seed][0], np.split(core, 6)[5][320:400])
        banks, first = {}, {}
        for name, z in views(core).items():
            banks[name] = v8.setup(z, v10.RAW if name in v10.MAPS else name)
            first[name] = v10.before_six(z, name)
            extra.append(v10.transfer(seed, name, z, *banks[name][:2]))
        for tag, (ids, phone, watch) in pairs[seed].items():
            probes = views(np.vstack((phone, watch)))
            for j, device in enumerate(v8.DEVICES):
                meta = dict(seed=seed, grup=tag, cihaz=device)
                results, pred, parts = {}, {}, {}
                for name, z in probes.items():
                    probe = np.split(z, 2)[j]
                    row, main, _ = v8.score(*banks[name], probe)
                    results[name] = row, main
                    if name in (BASE, SORTED):
                        pred[name] = banks[name][0].distances(probe).argmin(axis=1)
                        parts[name] = contributions(banks[name][0], probe)
                    five, threshold = first[name]
                    d5 = five.distances(probe)
                    devices.append(dict(**meta, yontem=name, kisi_sayisi=len(np.unique(ids)),
                                        **row, once_har=v3.pct(d5.argmin(axis=1) == 2),
                                        once_aski=v3.pct(v3.gap(d5) <= threshold)))
                    full.append(dict(**meta, yontem=name, **main,
                                     yanlis_wisdm=sum(main[f"k_{i}_5"] for i in range(5))))
                changes.append(compare(meta, results, pred))
                diagnostics.extend(diagnostic(meta, parts))
                delta = (pred[BASE] == 5).astype(int) - (pred[SORTED] == 5)
                for person in np.unique(ids):
                    people[tag, device][person].extend(delta[ids == person])
        print(seed, "cihaz başına", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_10.csv")
    verify(extra, "aktarim.csv")
    return devices, full, changes, summarize(changes, people), extra, diagnostics


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        tables = run(args.data, args.offline)
    args.out.mkdir(parents=True, exist_ok=True)
    names = ("cihaz.csv", "FPR_sonuclar_v1_11.csv", "farklar.csv", "ozet.csv",
             "aktarim.csv", "yoklamalar.csv")
    for filename, rows in zip(names, tables, strict=True):
        v3.write(rows, args.out / filename)
