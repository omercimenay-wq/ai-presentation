"""V1.13 · Dört P7'yi çıkar. V1.12 ile aynı sütunların etkisini eşleşmiş ölç."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.12"))
import FPR_deney_v1_12 as v12
from FPR_deney_v1_12 import v3, v7, v8, v9, v10, v11, veri, BASE

PREV, NEW = v12.NEW, "p7_yok"
FRESH = "v13_kosu"
GROUPS = (*v12.GROUPS, FRESH)
KEEP = np.arange(28) % 7 != 6


def profile(x):
    """V1.5'in her 4x4 bölgesindeki ilk altı tepki. Sıralı harita gerekmez."""
    return v3.v2.local_profile(x)[:, KEEP]


def views(x):
    data = v12.views(x)
    data[NEW] = data[BASE][:, KEEP]
    np.testing.assert_array_equal(data[NEW], data[PREV][:, KEEP])
    return data


def paired_windows(root):
    """V1.12'nin beş koşu çekilişinden sonra yalnız kullanılmamış indislerden al."""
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


def compare(meta, results, pred, contrast):
    """Geçişler P7'siz kontrolden V1.12'ye. Pozitif fark yeni P7 lehine."""
    a, b, c = (pred[k] for k in (NEW, PREV, BASE))
    r, f = results[PREV]
    ctrl, g = results[NEW]
    base, _ = results[BASE]
    out = dict(**meta, n=len(a), **v9.transitions(a, b),
               silme=ctrl["wisdm"]-base["wisdm"], ekleme=r["wisdm"]-ctrl["wisdm"],
               toplam=r["wisdm"]-base["wisdm"],
               silince_duzelen=int(((c != 5) & (a == 5)).sum()),
               silince_bozulan=int(((c == 5) & (a != 5)).sum()),
               silme_yeterli=int(((c != 5) & (a == 5) & (b == 5)).sum()),
               p7_gerekli=int(((c != 5) & (a != 5) & (b == 5)).sum()),
               **{k: f[k]-g[k] for k in ("dogruluk", "makro_F1", "ilk_uc", "k_2_5")},
               **contrast)
    np.testing.assert_allclose(out["silme"] + out["ekleme"], out["toplam"], atol=1e-10)
    assert out["kazanc"]-out["kayip"] == r["oda_5"]-ctrl["oda_5"]
    out.update({f"gecis_{i}_{j}": int(((a == i) & (b == j)).sum())
                for i in range(6) for j in range(6)})
    return out


def check_distances(banks, probes):
    """Tanı amaçlı. Ortak uzaklık V1.5 ve V1.12'de yalnız P7 kadar değişmeli."""
    bank = banks[NEW][0]
    d = bank.distances(probes[NEW])
    out = {"ortak24": (d[:, 2]**2 - d[:, 5]**2).mean()}
    for name, key in ((BASE, "v5_p7"), (PREV, "v12_p7")):
        full = banks[name][0]
        np.testing.assert_allclose(np.asarray(full.centers)[:, KEEP], bank.centers, atol=1e-12)
        parts = v11.contributions(full, probes[name])
        np.testing.assert_allclose(parts[:, :6].sum(1), d[:, 2]**2-d[:, 5]**2, atol=1e-9)
        out[key] = parts[:, 6].mean()
    return out


def verify(rows, filename):
    keys = ("seed", "yontem") if filename == "aktarim.csv" else ("seed", "grup", "cihaz", "yontem")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v12.HERE / filename).open(encoding="utf8") as f:
        previous = {key(r): r for r in csv.DictReader(f)}
    checked = set()
    for r in rows:
        if r.get("grup") == FRESH or r["yontem"] == NEW:
            continue
        prior = previous[key(r)]
        assert key(r) not in checked
        for col in prior.keys() - set(keys):
            np.testing.assert_allclose(float(prior[col]), float(r[col]), rtol=0, atol=1e-7,
                                       err_msg=str((key(r), col)))
        checked.add(key(r))
    assert checked == previous.keys() and len(checked) == (50 if len(keys) == 2 else 600)
    print("V1.12 ile eşleşti", filename, len(checked))


def summarize(changes, people):
    rows = []
    for tag in GROUPS:
        for device in v8.DEVICES:
            selected = [r for r in changes if r["grup"] == tag and r["cihaz"] == device]
            assert [r["seed"] for r in selected] == list(v3.SEEDS)
            d = np.array([r["ekleme"] for r in selected])
            per = np.array([np.mean(a) for a in people[tag, device].values()])
            rows.append(dict(grup=tag, cihaz=device, n=sum(r["n"] for r in selected),
                             v12_eksi_v13=d.mean(), ss=d.std(ddof=1), artan_tohum=int(sum(d > 0)),
                             kisi=len(per), kisi_esit_fark=100*per.mean(),
                             artan_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0)),
                             destek=int(v10.supported(d))))
            print(tag, device, d.round(2), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}", flush=True)
    print("V1.12 ölçütü", next(r["destek"] for r in rows
                              if r["grup"] == "kosu" and r["cihaz"] == "saat"))
    return rows


def run(root, offline):
    devices, full, changes, extra = [], [], [], []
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
                results, pred, selected = {}, {}, {}
                for name, z in probes.items():
                    probe = np.split(z, 2)[j]
                    row, main, _ = v8.score(*banks[name], probe)
                    results[name] = row, main
                    if name in (BASE, PREV, NEW):
                        pred[name] = banks[name][0].distances(probe).argmin(axis=1)
                        selected[name] = probe
                    five, threshold = first[name]
                    d5 = five.distances(probe)
                    devices.append(dict(**meta, yontem=name, kisi_sayisi=len(np.unique(ids)),
                                        **row, once_har=v3.pct(d5.argmin(axis=1) == 2),
                                        once_aski=v3.pct(v3.gap(d5) <= threshold)))
                    full.append(dict(**meta, yontem=name, **main,
                                     yanlis_wisdm=sum(main[f"k_{i}_5"] for i in range(5))))
                changes.append(compare(meta, results, pred, check_distances(banks, selected)))
                delta = (pred[PREV] == 5).astype(int) - (pred[NEW] == 5)
                for person in np.unique(ids):
                    people[tag, device][person].extend(delta[ids == person])
        print(seed, "cihaz başına", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_12.csv")
    verify(extra, "aktarim.csv")
    return devices, full, changes, summarize(changes, people), extra


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        tables = run(args.data, args.offline)
    args.out.mkdir(parents=True, exist_ok=True)
    names = ("cihaz.csv", "FPR_sonuclar_v1_13.csv", "farklar.csv", "ozet.csv",
             "aktarim.csv")
    for filename, rows in zip(names, tables, strict=True):
        v3.write(rows, args.out / filename)
