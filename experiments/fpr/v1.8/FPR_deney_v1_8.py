"""V1.8 · V1.7 cihaz sınamasını yalnız test etkinliğini değiştirerek tekrarla."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.7"))
import FPR_deney_v1_7 as v7
from FPR_deney_v1_7 import v3, v6, veri

DEVICES = ("telefon", "saat")


def windows(a):
    """V1.7 ile aynı 2 saniyelik ivme büyüklüğü. Boşluğu aşma, dolgu ekleme."""
    dt = np.diff(a[:, 0]) * 1e-9
    for part in np.split(a, np.flatnonzero((dt <= 0) | (dt > .15)) + 1):
        t = (part[:, 0] - part[0, 0]) * 1e-9
        n = int((t[-1] + .05) // 2)
        if n:
            grid = np.arange(n * 40) / 20
            assert grid[-1] <= t[-1] + 1e-10
            yield from np.interp(grid, t, np.linalg.norm(part[:, 1:], axis=1)).reshape(n, 40)


def jogging(root, device):
    """B kodunu veri arşivinin anahtarından denetle. Kişi bilgisi yerelde kalır."""
    samples, people = [], []
    with veri.inside(root, "wisdm.zip", "wisdm-dataset.zip") as z:
        assert b"jogging = B" in z.read("wisdm-dataset/activity_key.txt").splitlines()
        for k in sorted(z.namelist()):
            if not k.startswith(f"wisdm-dataset/raw/{device}/accel/") or not k.endswith(".txt"):
                continue
            person = Path(k).stem.split("_")[1]
            records = []
            for line in z.read(k).splitlines():
                fields = line.strip().rstrip(b";").split(b",")
                if len(fields) == 6 and fields[1] == b"B":
                    assert fields[0].decode().strip() == person
                    records.append(fields[2:])
            if records:
                for sample in windows(np.asarray(records, float)):
                    samples.append(sample)
                    people.append(person)
    x = veri.spectrum(np.asarray(samples))
    x /= np.maximum(x.max(axis=(1, 2), keepdims=True), 1e-15)
    assert np.isfinite(x).all() and x.shape == (len(people), 8, 8)
    return x, np.array(people)


def select(groups, used, quota, seed):
    """Her iki cihazda ortak kota. Pencere tohumlar arasında tekrar seçilmez."""
    rng = np.random.default_rng(81000 + seed)
    indices = [[], []]
    for person, count in zip(*np.unique(quota, return_counts=True)):
        pools = [np.flatnonzero((g == person) & ~mask) for g, mask in zip(groups, used)]
        n = min(count, len(pools[0]), len(pools[1]))
        for ix, pool in zip(indices, pools):
            ix.extend(rng.permutation(pool)[:n])
    for ix, mask in zip(indices, used):
        assert len(ix) == len(set(ix)) > 0 and not mask[ix].any()
        mask[ix] = True
    np.testing.assert_array_equal(groups[0][indices[0]], groups[1][indices[1]])
    return indices


def pairs(root):
    old = v7.matched(root)
    phone, y, g = v7.device_data(root, "phone")
    data = [jogging(root, device) for device in ("phone", "watch")]
    groups = [a[1] for a in data]
    used = [np.zeros(len(group), bool) for group in groups]
    for seed in v3.SEEDS:
        ref, cal, test = veri.partition((np.arange(len(y)), y, g), 5, seed)
        check, p, w, _ = old[seed]
        np.testing.assert_array_equal(check, phone[test])
        assert len(test) == len(p) == len(w) == 80
        indices = select(groups, used, g[test], seed)
        ids = groups[0][indices[0]]
        assert not np.isin(ids, g[np.r_[ref, cal]]).any()
        run = [a[0][ix] for a, ix in zip(data, indices)]
        # V1.7 kişi bloklarını sıralı üretti. Bire bir zaman eşleştirmesi yok.
        yield seed, check, {"v7": (np.sort(g[test]), p, w), "kosu": (ids, *run)}


def views(x):
    z = v3.v2.local_profile(x)
    return {"harita64": x.reshape(-1, 64), "fpr7": v3.v2.full_profile(x),
            "v5_olceksiz": z, "v5": z, "v6": v6.rotate(z), "v7": z}


def setup(z, method):
    """Özet ve eşik yalnız ilk 320 satırdan. Sonraki satırlar salt sınama."""
    dim = z.shape[1]
    bank = v7.Within(dim) if method == "v7" else v3.Bank(dim, method not in ("harita64", "v5_olceksiz"))
    rooms = np.split(z, 6)
    for i, room in enumerate(rooms, 1):
        bank.add(room[:240])
        if i == 3:
            first = bank.distances(np.vstack([c[320:400] for c in rooms[:3]]))
    cal = bank.distances(np.vstack([c[240:320] for c in rooms]))
    threshold = np.quantile(v3.gap(cal), .1)
    before = v3.pct(first.argmin(axis=1) == np.repeat(np.arange(3), 80))
    other = bank.distances(np.vstack([c[320:400] for c in rooms[:5]]))
    return bank, threshold, before, other


def score(bank, threshold, before, other, probe):
    """Kimlik, etkinlik ve cihaz bilgisi almadan altı aday içinden seç."""
    d = bank.distances(probe)
    pred = d.argmin(axis=1)
    motion = np.isin(pred, [2, 5])
    keep = v3.gap(d) > threshold
    n = len(pred)
    row = dict(n=n, hareket=v3.pct(motion), wisdm=v3.pct(pred == 5),
               har=v3.pct(pred == 2), ses=v3.pct(np.isin(pred, [1, 4])),
               aski=v3.pct(~keep), kabul_n=int(keep.sum()),
               kabul_hareket=v3.pct(motion[keep]) if keep.any() else np.nan,
               kabul_wisdm=v3.pct(pred[keep] == 5) if keep.any() else np.nan,
               **{f"oda_{j}": int((pred == j).sum()) for j in range(6)})
    # Yalnız WISDM test bloğu değişiyor, eski beş oda testleri aynı.
    dist = np.vstack([other, d])
    truth = np.r_[np.repeat(np.arange(5), 80), np.full(n, 5)]
    choice = dist.argmin(axis=1)
    ok = choice == truth
    keep6 = v3.gap(dist) > threshold
    cm = confusion_matrix(truth, choice, labels=np.arange(6))
    full = dict(toplam=len(ok), dogruluk=v3.pct(ok),
                makro_F1=100*f1_score(truth, choice, average="macro"),
                aski6=v3.pct(~keep6), kabul6=v3.pct(ok[keep6]), esik=threshold,
                ilk_uc_once=before, ilk_uc=v3.pct(ok[:240]), eski_fark=v3.pct(ok[:240])-before,
                **{f"k_{i}_{j}": cm[i, j] for i in range(6) for j in range(6)})
    return row, full, motion


def read(name, keys):
    with (v7.HERE / name).open(encoding="utf8") as f:
        return {tuple(r[k] for k in keys): r for r in csv.DictReader(f)}


def verify(row, old):
    for k in (row.keys() & old.keys()) - {"cihaz", "yontem", "grup"}:
        assert abs(float(old[k]) - float(row[k])) < 1e-7, (k, old[k], row[k])


def run(root, offline):
    prior = read("cihaz.csv", ("seed", "yontem", "cihaz"))
    original = read("FPR_sonuclar_v1_7.csv", ("seed", "yontem", "grup"))
    rows, full, diff = [], [], []
    persons = defaultdict(lambda: defaultdict(list))
    for seed, x in v7.prepare(root, offline):
        if seed == v3.SEEDS[0]:
            matched = pairs(root)
        s, check, groups = next(matched)
        assert s == seed
        np.testing.assert_array_equal(check, np.split(x, 6)[5][320:400])
        banks = {m: setup(z, m) for m, z in views(x).items()}
        for tag, (ids, phone, watch) in groups.items():
            for name, z in views(np.vstack([phone, watch])).items():
                results, hits = [], []
                for device, probe in zip(DEVICES, np.split(z, 2), strict=True):
                    device_row, main, motion = score(*banks[name], probe)
                    meta = dict(seed=seed, grup=tag, yontem=name, cihaz=device)
                    if tag == "v7":
                        verify(dict(kisi_sayisi=len(np.unique(ids)), **device_row),
                               prior[str(seed), name, device])
                        if device == "telefon":
                            verify(main, original[str(seed), name, "ozgun"])
                    rows.append(dict(**meta, kisi_sayisi=len(np.unique(ids)), **device_row))
                    full.append(dict(**meta, **main))
                    results.append(device_row)
                    hits.append(motion.astype(float))
                delta = hits[0] - hits[1]
                people = persons[tag, name]
                for person in np.unique(ids):
                    people[person].extend(delta[ids == person])
                diff.append(dict(seed=seed, grup=tag, yontem=name,
                                 **{k: results[0][k]-results[1][k]
                                    for k in ("hareket", "wisdm", "ses", "aski")}))
        print(seed, "koşu / cihaz", len(groups["kosu"][0]), flush=True)
    summary = []
    for (tag, name), people in persons.items():
        d = np.array([r["hareket"] for r in diff if r["grup"] == tag and r["yontem"] == name])
        per = np.array([100 * np.mean(h) for h in people.values()])
        summary.append(dict(grup=tag, yontem=name, hareket_farki=d.mean(),
                            ss=d.std(ddof=1), pozitif_tohum=int(sum(d > 0)),
                            kisi=len(per), kisi_esit_fark=per.mean(),
                            pozitif_kisi=int(sum(per > 0)), esit_kisi=int(sum(per == 0))))
        print(tag, name, d.round(3), f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}")
        if tag == "kosu" and name == "v5":
            print("V1.7 ölçütü karşılandı mı?", bool(d.mean() > 0 and sum(d > 0) >= 4))
    return rows, full, diff, summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        tables = run(args.data, args.offline)
    args.out.mkdir(parents=True, exist_ok=True)
    for file, table in zip(("cihaz.csv", "FPR_sonuclar_v1_8.csv", "farklar.csv", "ozet.csv"),
                           tables, strict=True):
        v3.write(table, args.out / file)
