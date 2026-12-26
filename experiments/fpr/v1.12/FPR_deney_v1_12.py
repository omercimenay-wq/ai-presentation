"""V1.12 · Dört bölgedeki yalnız P7 tepkisini sıralı haritadan oku."""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.11"))
import FPR_deney_v1_11 as v11
from FPR_deney_v1_11 import v3, v7, v8, v9, v10, veri, BASE, SORTED

NEW = "yalniz_p7"
FRESH = "v12_kosu"
GROUPS = (*v11.GROUPS, FRESH)
P7 = slice(6, None, 7)


def profile(x):
    """Tek başına V1.12. V1.5'in dört düşey merkezi yerine sıralı değerler."""
    z = v3.v2.local_profile(x)
    z[:, P7] = sorted_center(x)
    return z


def sorted_center(x):
    ordered = v10.ordered(x).reshape(-1, 2, 4, 2, 4).swapaxes(2, 3)
    e = ordered ** 2
    total = e.sum(axis=(-2, -1))
    weighted = (e * np.linspace(-1, 1, 4)[:, None]).sum(axis=(-2, -1))
    return (weighted / np.where(total > 0, total, 1.)).reshape(-1, 4)


def views(x):
    # Dokuz kontrol hazır olduğu için V1.5'in geri kalanını tekrar hesaplama.
    data = v11.views(x)
    z = data[BASE].copy()
    z[:, P7] = sorted_center(x)
    np.testing.assert_allclose(z[:, P7], data[SORTED][:, P7], rtol=0, atol=1e-14)
    data[NEW] = z
    return data


def paired_windows(root):
    """V1.11'in dört koşu çekilişinden sonra yalnız kullanılmamış indislerden al."""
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


def compare(meta, results, pred):
    """Geçişler V1.5'ten V1.12'ye. Yüzde puan farkları yeni eksi karşılaştırma."""
    a, b, c = (pred[k] for k in (BASE, NEW, SORTED))
    r, f = results[NEW]
    out = dict(**meta, n=len(a), **v9.transitions(a, b),
               ortak_kazanc=int(((a != 5) & (b == 5) & (c == 5)).sum()),
               ortak_kayip=int(((a == 5) & (b != 5) & (c != 5)).sum()),
               v11_kazanc=v9.transitions(a, c)["kazanc"],
               v11_kayip=v9.transitions(a, c)["kayip"])
    for k, label in ((BASE, "v5"), (SORTED, "v11")):
        s, g = results[k]
        for key in ("wisdm", "har", "hareket", "aski"):
            out[key+"_"+label] = r[key] - s[key]
        for key in ("dogruluk", "makro_F1", "ilk_uc"):
            out[key+"_"+label] = f[key] - g[key]
    out.update({f"gecis_{i}_{j}": int(((a == i) & (b == j)).sum())
                for i in range(6) for j in range(6)})
    return out


def verify(rows, filename):
    keys = ("seed", "yontem") if filename == "aktarim.csv" else ("seed", "grup", "cihaz", "yontem")

    def key(r):
        return tuple(str(r[k]) for k in keys)

    with (v11.HERE / filename).open(encoding="utf8") as f:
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
    assert checked == previous.keys() and len(checked) == (45 if len(keys) == 2 else 450)
    print("V1.11 ile eşleşti", filename, len(checked))


def summarize(changes, people):
    rows = []
    for tag in GROUPS:
        for device in v8.DEVICES:
            selected = [r for r in changes if r["grup"] == tag and r["cihaz"] == device]
            assert [r["seed"] for r in selected] == list(v3.SEEDS)
            d = np.array([r["wisdm_v5"] for r in selected])
            per = np.array([np.mean(a) for a in people[tag, device].values()])
            rows.append(dict(grup=tag, cihaz=device, n=sum(r["n"] for r in selected),
                             v12_eksi_v5=d.mean(), ss=d.std(ddof=1), artan_tohum=int(sum(d > 0)),
                             kisi=len(per), kisi_esit_fark=100*per.mean(),
                             artan_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0)),
                             destek=int(v10.supported(d))))
            print(tag, device, d.round(2), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}", flush=True)
    print("V1.11 ölçütü", next(r["destek"] for r in rows
                              if r["grup"] == "kosu" and r["cihaz"] == "saat"))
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
                    if name in (BASE, SORTED, NEW):
                        pred[name] = banks[name][0].distances(probe).argmin(axis=1)
                        parts[name] = v11.contributions(banks[name][0], probe)
                    five, threshold = first[name]
                    d5 = five.distances(probe)
                    devices.append(dict(**meta, yontem=name, kisi_sayisi=len(np.unique(ids)),
                                        **row, once_har=v3.pct(d5.argmin(axis=1) == 2),
                                        once_aski=v3.pct(v3.gap(d5) <= threshold)))
                    full.append(dict(**meta, yontem=name, **main,
                                     yanlis_wisdm=sum(main[f"k_{i}_5"] for i in range(5))))
                changes.append(compare(meta, results, pred))
                np.testing.assert_allclose(parts[NEW][:, :6], parts[BASE][:, :6], atol=1e-9)
                np.testing.assert_allclose(parts[NEW][:, 6], parts[SORTED][:, 6], atol=1e-9)
                diagnostics.append(dict(**meta, n=len(ids),
                                        **{k+"_p7": v[:, 6].mean() for k, v in parts.items()},
                                        **{k+"_toplam": v.sum(1).mean() for k, v in parts.items()}))
                delta = (pred[NEW] == 5).astype(int) - (pred[BASE] == 5)
                for person in np.unique(ids):
                    people[tag, device][person].extend(delta[ids == person])
        print(seed, "cihaz başına", {k: len(v[0]) for k, v in pairs[seed].items()}, flush=True)
    verify(devices, "cihaz.csv")
    verify(full, "FPR_sonuclar_v1_11.csv")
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
    names = ("cihaz.csv", "FPR_sonuclar_v1_12.csv", "farklar.csv", "ozet.csv",
             "aktarim.csv", "katki.csv")
    for filename, rows in zip(names, tables, strict=True):
        v3.write(rows, args.out / filename)
