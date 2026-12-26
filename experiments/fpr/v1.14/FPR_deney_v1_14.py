"""V1.14 · Yalnız sorgudaki P7'yi görülen referansların ortak ortalamasına sabitle."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.13"))
import FPR_deney_v1_13 as v13
from FPR_deney_v1_13 import v3, v7, v8, v9, v10, v11, veri, BASE, KEEP

PREV, NEW = v13.NEW, "sabit_p7"
FRESH = "v14_kosu"
GROUPS = (*v13.GROUPS, FRESH)


class Fixed(v3.Bank):
    """Referanslar V1.5 ile aynı. Sorgudan gelen dört konum değeri karara girmez."""
    def __init__(self):
        super().__init__(28, True)

    def distances(self, x):
        z = x.copy()
        z[:, ~KEEP] = self.sums[~KEEP] / self.n
        return super().distances(z)

    def offsets(self):
        mean = self.sums / self.n
        sd = np.sqrt(np.maximum(0., self.squares / self.n - mean**2))
        c = (np.asarray(self.centers)-mean) / np.where(sd > 1e-12, sd, 1.)
        return (c[:, ~KEEP]**2).sum(1)


def views(x):
    data = v13.views(x)
    data[NEW] = data[BASE]
    return data


def setup(z):
    """V1.8 ayrımı. Eski odalar gelecekteki P7 ortalamasını görmez."""
    rooms = np.split(z, 6)

    def threshold(bank, selected):
        cal = np.vstack([room[240:320] for room in selected])
        return np.quantile(v3.gap(bank.distances(cal)), .1)

    bank = Fixed()
    for i, room in enumerate(rooms, 1):
        bank.add(room[:240])
        if i == 3:
            x = np.vstack([r[320:400] for r in rooms[:3]])
            before = v3.pct(bank.distances(x).argmin(1) == np.repeat(np.arange(3), 80))
        if i == 5:
            five = Fixed()
            for r in rooms[:5]:
                five.add(r[:240])
            first = five, threshold(five, rooms[:5])
    other = bank.distances(np.vstack([r[320:400] for r in rooms[:5]]))
    return (bank, threshold(bank, rooms), before, other), first


def paired_windows(root):
    """V1.13'ün altı koşu çekilişinden sonra yalnız kullanılmamış indislerden al."""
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


def diagnostics(seed, banks):
    """Her tohumda tek HAR bloğu. Ters hatanın hangi odaya gittiğini izle."""
    fixed, _, _, other = banks[NEW]
    plain = banks[PREV][0]
    base = banks[BASE][0]
    for key in ("sums", "squares", "centers"):
        np.testing.assert_array_equal(getattr(fixed, key), getattr(base, key))
    np.testing.assert_allclose(np.asarray(fixed.centers)[:, KEEP], plain.centers, atol=1e-12)
    c = fixed.offsets()
    np.testing.assert_allclose(other**2, banks[PREV][3]**2+c, atol=1e-9, rtol=1e-10)
    a, b = (banks[k][3][160:240].argmin(1) for k in (PREV, NEW))
    return dict(seed=seed, **{f"c_{i}": v for i, v in enumerate(c)},
                sabit_har_eksi_wisdm=c[2]-c[5],
                har_v13=int((a == 2).sum()), har_v14=int((b == 2).sum()),
                v13_har_w=int((a == 5).sum()), v14_har_w=int((b == 5).sum()),
                **{f"har_gecis_{i}_{j}": int(((a == i) & (b == j)).sum())
                   for i in range(6) for j in range(6)})


def compare(meta, results, pred, banks, selected):
    a, b, c = (pred[k] for k in (BASE, NEW, PREV))
    r, f = results[NEW]
    ctrl, g = results[PREV]
    base, h = results[BASE]
    fixed = banks[NEW][0]
    off = fixed.offsets()
    np.testing.assert_allclose(fixed.distances(selected[NEW])**2,
                               banks[PREV][0].distances(selected[PREV])**2 + off,
                               atol=1e-9, rtol=1e-10)
    parts = v11.contributions(banks[BASE][0], selected[BASE])
    return dict(**meta, n=len(a), **v9.transitions(a, b),
                v14_eksi_v5=r["wisdm"]-base["wisdm"],
                v14_eksi_v13=r["wisdm"]-ctrl["wisdm"],
                har_hata_azalma=100*(g["k_2_5"]-f["k_2_5"])/80,
                genel_v5=f["dogruluk"]-h["dogruluk"], genel_v13=f["dogruluk"]-g["dogruluk"],
                v5_p7=parts[:, 6].mean(), sabit=off[2]-off[5],
                degisken=parts[:, 6].mean()-(off[2]-off[5]),
                **{"v13_"+k: v for k, v in v9.transitions(c, b).items()})


def verify(rows, filename):
    keys = ("seed", "yontem") if filename == "aktarim.csv" else ("seed", "grup", "cihaz", "yontem")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v13.HERE / filename).open(encoding="utf8") as f:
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
    assert checked == previous.keys() and len(checked) == (55 if len(keys) == 2 else 770)
    print("V1.13 ile eşleşti", filename, len(checked))


def supported(gain, reduction):
    joint = int(((gain > 0) & (reduction > 0)).sum())
    return joint, int(gain.mean() > 0 and reduction.mean() > 0 and joint >= 4)


def summarize(changes, people):
    rows = []
    for tag in GROUPS:
        for device in v8.DEVICES:
            selected = [r for r in changes if r["grup"] == tag and r["cihaz"] == device]
            assert [r["seed"] for r in selected] == list(v3.SEEDS)
            d = np.array([r["v14_eksi_v5"] for r in selected])
            h = np.array([r["har_hata_azalma"] for r in selected])
            joint, support = supported(d, h)
            per = np.array([np.mean(a) for a in people[tag, device].values()])
            rows.append(dict(grup=tag, cihaz=device, n=sum(r["n"] for r in selected),
                             v14_eksi_v5=d.mean(), ss=d.std(ddof=1), artan_tohum=int(sum(d > 0)),
                             kisi=len(per), kisi_esit_fark=100*per.mean(),
                             artan_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0)),
                             har_hata_azalma=h.mean(), har_ss=h.std(ddof=1),
                             birlikte=joint, destek=support))
            print(tag, device, d.round(2), "HAR", h.round(2), "birlikte", joint, flush=True)
    print("V1.13 ölçütü", next(r["destek"] for r in rows
                              if r["grup"] == "kosu" and r["cihaz"] == "saat"))
    return rows


def run(root, offline):
    devices, full, changes, extra = [], [], [], []
    offsets = []
    people = defaultdict(lambda: defaultdict(list))
    for seed, core in v7.prepare(root, offline):
        if seed == v3.SEEDS[0]:
            old, pairs = paired_windows(root)
        assert core.shape == (6*490, 8, 8)
        np.testing.assert_array_equal(old[seed][0], np.split(core, 6)[5][320:400])
        banks, first = {}, {}
        for name, z in views(core).items():
            if name == NEW:
                banks[name], first[name] = setup(z)
            else:
                banks[name] = v8.setup(z, v10.RAW if name in v10.MAPS else name)
                first[name] = v10.before_six(z, name)
            extra.append(v10.transfer(seed, name, z, *banks[name][:2]))
        offsets.append(diagnostics(seed, banks))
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
                changes.append(compare(meta, results, pred, banks, selected))
                delta = (pred[NEW] == 5).astype(int) - (pred[BASE] == 5)
                for person in np.unique(ids):
                    people[tag, device][person].extend(delta[ids == person])
        print(seed, "cihaz başına", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_13.csv")
    verify(extra, "aktarim.csv")
    return devices, full, changes, summarize(changes, people), extra, offsets


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        tables = run(args.data, args.offline)
    args.out.mkdir(parents=True, exist_ok=True)
    names = ("cihaz.csv", "FPR_sonuclar_v1_14.csv", "farklar.csv", "ozet.csv",
             "aktarim.csv", "sabit.csv")
    for filename, rows in zip(names, tables, strict=True):
        v3.write(rows, args.out / filename)
