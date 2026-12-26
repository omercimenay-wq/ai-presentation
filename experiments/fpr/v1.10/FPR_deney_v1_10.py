"""V1.10 · Bölge içindeki değerleri koru, özgün satır sırasını sil."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.9"))
import FPR_deney_v1_9 as v9
from FPR_deney_v1_9 import v3, v7, v8, veri, RAW, AVG

SORT = "satir_sira64"
GROUPS = (*v9.GROUPS, "yeni_kosu")
MAPS = (RAW, AVG, SORT)


def ordered(x):
    """Yalnız bölge içi satır ekseni. Örnek, sütun ve bölgeler karışmaz."""
    a = np.asarray(x, dtype=float).reshape(-1, 2, 4, 2, 4)
    return np.sort(a, axis=2).reshape(-1, 8, 8)


def views(x):
    z = v9.views(x)
    z[SORT] = ordered(x).reshape(-1, 64)
    return z


def paired_windows(root):
    """V1.9'un iki çekilişini tekrarla. Tüm eski indisleri dışlayıp üçüncüyü ekle."""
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

    for tag, offset in (("kosu", 0), ("ek_kosu", 10000), ("yeni_kosu", 20000)):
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


def before_six(z, name):
    """WISDM henüz yokken ilk beş odanın özetleri ve kendi eşikleri."""
    rooms = np.split(z, 6)[:5]
    dim = z.shape[1]
    bank = v7.Within(dim) if name == "v7" else v3.Bank(dim, name not in (*MAPS, "v5_olceksiz"))
    for room in rooms:
        bank.add(room[:240])
    cal = np.vstack([r[240:320] for r in rooms])
    return bank, np.quantile(v3.gap(bank.distances(cal)), .1)


def transfer(seed, name, z, bank, threshold):
    """V1.6'nın her kaynaktan 10 ek örneğini altı odada puanla."""
    x = np.vstack([r[480:490] for r in np.split(z, 6)])
    d = bank.distances(x)
    pred = d.argmin(axis=1)
    keep = v3.gap(d) > threshold
    y = np.repeat(np.arange(6), 10)
    cm = confusion_matrix(y, pred, labels=np.arange(6))
    return dict(seed=seed, yontem=name, n=len(y), dogruluk=v3.pct(y == pred),
                makro_F1=100*f1_score(y, pred, average="macro"), aski=v3.pct(~keep),
                kabul=v3.pct(y[keep] == pred[keep]) if keep.any() else np.nan,
                **{f"k_{i}_{j}": cm[i, j] for i in range(6) for j in range(6)})


def compare(meta, results, pred):
    a, b = pred[RAW], pred[SORT]
    r, f = results[RAW]
    s, g = results[SORT]
    delta = v9.transitions(a, b)
    assert r["n"] == s["n"] and r["oda_5"] - s["oda_5"] == delta["kayip"] - delta["kazanc"]
    return dict(**meta, n=len(a), **delta,
                **{k: r[k]-s[k] for k in ("wisdm", "har", "hareket", "aski")},
                **{k: f[k]-g[k] for k in ("dogruluk", "makro_F1", "ilk_uc")},
                sirali_eksi_ortalama=s["wisdm"]-results[AVG][0]["wisdm"],
                **{f"gecis_{i}_{j}": int(np.sum((a == i) & (b == j)))
                   for i in range(6) for j in range(6)})


def verify(rows, filename):
    keys = ("seed", "grup", "cihaz", "yontem")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v9.HERE / filename).open(encoding="utf8") as f:
        previous = {key(r): r for r in csv.DictReader(f)}
    checked = set()
    for r in rows:
        if r["grup"] == "yeni_kosu" or r["yontem"] == SORT:
            continue
        prior = previous[key(r)]
        assert key(r) not in checked
        for col in prior.keys() - set(keys):
            np.testing.assert_allclose(float(prior[col]), float(r[col]), rtol=0, atol=1e-7,
                                       err_msg=str((key(r), col)))
        checked.add(key(r))
    assert len(checked) == 210 and checked == previous.keys()
    print("V1.9 ile doğrulandı", filename, len(checked))


def supported(d):
    return bool(np.mean(d) > 0 and np.count_nonzero(np.asarray(d) > 0) >= 4)


def summarize(changes, people):
    rows = []
    for tag in GROUPS:
        for device in v8.DEVICES:
            selected = [r for r in changes if r["grup"] == tag and r["cihaz"] == device]
            assert [r["seed"] for r in selected] == list(v3.SEEDS)
            d = np.array([r["wisdm"] for r in selected])
            per = np.array([np.mean(a) for a in people[tag, device].values()])
            rows.append(dict(grup=tag, cihaz=device, n=sum(r["n"] for r in selected),
                             tam_eksi_sirali=d.mean(), ss=d.std(ddof=1), dusus=int(sum(d > 0)),
                             kisi=len(per), kisi_esit_fark=100*per.mean(),
                             dusen_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0)),
                             destek=int(supported(d))))
            print(tag, device, d.round(2), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}", flush=True)
    print("V1.9 ölçütü", all(r["destek"] for r in rows if r["grup"] == "kosu"))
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
            banks[name] = v8.setup(z, RAW if name in MAPS else name)
            first[name] = before_six(z, name)
            extra.append(transfer(seed, name, z, *banks[name][:2]))
        for tag, (ids, phone, watch) in pairs[seed].items():
            probes = views(np.vstack((phone, watch)))
            for j, device in enumerate(v8.DEVICES):
                meta = dict(seed=seed, grup=tag, cihaz=device)
                results, pred = {}, {}
                for name, z in probes.items():
                    probe = np.split(z, 2)[j]
                    row, main, _ = v8.score(*banks[name], probe)
                    results[name] = row, main
                    if name in (RAW, SORT):
                        pred[name] = banks[name][0].distances(probe).argmin(axis=1)
                    five, threshold = first[name]
                    d5 = five.distances(probe)
                    devices.append(dict(**meta, yontem=name, kisi_sayisi=len(np.unique(ids)),
                                        **row, once_har=v3.pct(d5.argmin(axis=1) == 2),
                                        once_aski=v3.pct(v3.gap(d5) <= threshold)))
                    full.append(dict(**meta, yontem=name, **main,
                                     yanlis_wisdm=sum(main[f"k_{i}_5"] for i in range(5))))
                changes.append(compare(meta, results, pred))
                delta = (pred[RAW] == 5).astype(int) - (pred[SORT] == 5)
                for person in np.unique(ids):
                    people[tag, device][person].extend(delta[ids == person])
        print(seed, "cihaz başına", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_9.csv")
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
    names = ("cihaz.csv", "FPR_sonuclar_v1_10.csv", "farklar.csv", "ozet.csv", "aktarim.csv")
    for filename, rows in zip(names, tables, strict=True):
        v3.write(rows, args.out / filename)
