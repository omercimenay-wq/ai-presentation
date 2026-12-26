"""V1.7 · Oda içi saçılım. V1.5 özeti ve V1.6 bölmeleri korunur."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.6"))
import FPR_deney_v1_6 as v6
from veriler import v3, veri, prepare

METHODS = ("harita64", "fpr7", "v5_olceksiz", "v5", "v6", "v7")


class Within:
    """Her oda tek seferde gelir. Özetin güncellenmesi eski örnek gerektirmez."""
    def __init__(self, dimension):
        self.centers = []
        self.ss = np.zeros(dimension)
        self.n = 0

    def add(self, x):
        center = x.mean(axis=0)
        self.centers.append(center)
        self.ss += ((x - center)**2).sum(axis=0)
        self.n += len(x)

    def scale(self):
        sd = np.sqrt(self.ss / self.n)
        return np.where(sd > 1e-12, sd, 1.)

    def distances(self, x):
        delta = x[:, None, :] - np.asarray(self.centers)
        return np.linalg.norm(delta / self.scale(), axis=-1)


def device_data(root, device):
    """V1.3'teki WISDM telefon hazırlığının iki cihaz için ortak uygulaması."""
    samples, labels, people = [], [], []
    with veri.inside(root, "wisdm.zip", "wisdm-dataset.zip") as z:
        for k in sorted(z.namelist()):
            if not k.startswith(f"wisdm-dataset/raw/{device}/accel/") or not k.endswith(".txt"):
                continue
            person = Path(k).stem.split("_")[1]
            actions = {b"A": [], b"D": [], b"E": []}
            for line in z.read(k).splitlines():
                fields = line.strip().rstrip(b";").split(b",")
                if len(fields) == 6 and fields[1] in actions:
                    assert fields[0].decode().strip() == person
                    actions[fields[1]].append(fields[2:])
            for j, records in enumerate(actions.values()):
                if not records:
                    continue
                a = np.asarray(records, float)
                dt = np.diff(a[:, 0]) * 1e-9
                cuts = np.flatnonzero((dt <= 0) | (dt > .15)) + 1
                for part in np.split(a, cuts):
                    t = (part[:, 0] - part[0, 0]) * 1e-9
                    n = int((t[-1] + .05) // 2)
                    if n:
                        x = np.interp(np.arange(n*40) / 20, t, np.linalg.norm(part[:, 1:], axis=1))
                        samples.extend(x.reshape(n, 40))
                        labels.extend([j] * n)
                        people.extend([person] * n)
    x = veri.spectrum(np.asarray(samples))
    x /= np.maximum(x.max(axis=(1, 2), keepdims=True), 1e-15)
    assert np.isfinite(x).all()
    return x, np.asarray(labels), np.asarray(people)


def matched(root):
    """Eşleştirme yalnızca değerlendirme için. Kimlik ve etkinlik karar kuralına girmez."""
    phone, y, g = device_data(root, "phone")
    watch, wy, wg = device_data(root, "watch")
    used = np.zeros(len(wy), bool)
    pairs = {}
    for seed in v3.SEEDS:
        ref, cal, test = veri.partition((np.arange(len(g)), y, g), 5, seed)
        rng = np.random.default_rng(71000 + seed)
        p, w = [], []
        for person in np.unique(g[test]):
            for action in range(3):
                left = test[(g[test] == person) & (y[test] == action)]
                right = np.flatnonzero((wg == person) & (wy == action) & ~used)
                n = min(len(left), len(right))
                p.extend(rng.permutation(left)[:n])
                w.extend(rng.permutation(right)[:n])
        assert len(p) == len(w) > 0 and not used[w].any() and len(set(w)) == len(w)
        used[w] = True
        np.testing.assert_array_equal(y[p], wy[w])
        np.testing.assert_array_equal(g[p], wg[w])
        assert not np.isin(wg[w], g[np.r_[ref, cal]]).any()
        pairs[seed] = phone[test], phone[p], watch[w], len(np.unique(wg[w]))
    return pairs


def measure(z, method):
    """Önce üç ve sonra altı oda. Son iki blok yalnızca cihaz sınamasıdır."""
    main, probes = z[:6*490], z[6*490:]
    chunks = [np.split(t, [240, 320, 400, 480]) for t in np.split(main, 6)]
    dim = z.shape[1]
    standard = method not in ("harita64", "v5_olceksiz")
    bank = Within(dim) if method == "v7" else v3.Bank(dim, standard)
    for k, room in enumerate(chunks, 1):
        bank.add(room[0])
        if k == 3:
            old = [bank.distances(np.vstack([c[j] for c in chunks[:3]])) for j in (2, 3, 4)]
        if k == 5:
            unseen = bank.distances(chunks[5][2]).argmin(axis=1)
    cal = bank.distances(np.vstack([c[1] for c in chunks]))
    threshold = np.quantile(v3.gap(cal), .1)
    scores = []
    for j, first in enumerate(old, 2):
        d = bank.distances(np.vstack([c[j] for c in chunks]))
        row = v6.scores(d, threshold)
        row["ilk_uc_once"] = v3.pct(first.argmin(axis=1) == np.repeat(np.arange(3), len(first)//3))
        row["eski_fark"] = row["ilk_uc"] - row["ilk_uc_once"]
        if j == 2:
            row["eklenmeden_HAR"] = v3.pct(unseen == 2)
        scores.append(row)
    devices = []
    for tag, x in zip(("telefon", "saat"), np.split(probes, 2), strict=True):
        d = bank.distances(x)
        pred = d.argmin(axis=1)
        devices.append(dict(cihaz=tag, n=len(x), wisdm=v3.pct(pred == 5), har=v3.pct(pred == 2),
                            hareket=v3.pct(np.isin(pred, [2, 5])), aski=v3.pct(v3.gap(d) <= threshold),
                            **{f"oda_{i}": int((pred == i).sum()) for i in range(6)}))
    return scores, devices


def verify(rows):
    with (v6.HERE / "FPR_sonuclar_v1_6.csv").open(encoding="utf8") as f:
        reference = {(int(r["seed"]), r["grup"], r["yontem"]): r for r in csv.DictReader(f)}
    checked = 0
    for r in rows:
        if r["yontem"] != "v7":
            old = reference[r["seed"], r["grup"], r["yontem"]]
            for key in (r.keys() & old.keys()) - {"grup", "yontem"}:
                assert abs(float(old[key]) - r[key]) < 1e-7, (r["seed"], r["yontem"], key)
            checked += 1
    assert checked == 75


def run(root, offline):
    rows, devices = [], []
    for seed, x in prepare(root, offline):
        # prepare önce V1.3 arşiv bütünlüğü ve bölme denetimlerini tamamlar.
        if seed == v3.SEEDS[0]:
            pairs = matched(root)
        check, phone, watch, people = pairs[seed]
        np.testing.assert_array_equal(check, x.reshape(6, 490, 8, 8)[5, 320:400])
        xx = np.vstack([x, phone, watch])
        local = v3.v2.local_profile(xx)
        views = {"harita64": xx.reshape(-1, 64), "fpr7": v3.v2.full_profile(xx),
                 "v5_olceksiz": local, "v5": local, "v6": v6.rotate(local), "v7": local}
        for name in METHODS:
            main, transfer = measure(views[name], name)
            for group, r in zip(v6.SETS, main, strict=True):
                rows.append(dict(seed=seed, grup=group, yontem=name, **r))
            for r in transfer:
                devices.append(dict(seed=seed, yontem=name, kisi_sayisi=people, **r))
        print(seed, len(watch), "saat örneği", flush=True)
    verify(rows)
    return rows, devices


def differences(rows):
    out = []
    for groups in (v6.SETS[:2], v6.SETS[2:]):
        for seed in v3.SEEDS:
            def avg(method, field):
                return np.mean([r[field] for r in rows if r["seed"] == seed and
                                r["grup"] in groups and r["yontem"] == method])
            row = dict(seed=seed, grup="+".join(groups))
            for field in ("ses", "hareket", "cift", "makro_F1", "dogruluk"):
                row[field] = avg("v7", field) - avg("v5", field)
            out.append(row)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        results, transfer = run(args.data, args.offline)
    delta = differences(results)
    args.out.mkdir(parents=True, exist_ok=True)
    v3.write(results, args.out / "FPR_sonuclar_v1_7.csv")
    v3.write(transfer, args.out / "cihaz.csv")
    v3.write(delta, args.out / "farklar.csv")
    for field in ("ses", "hareket", "cift", "makro_F1", "dogruluk"):
        d = np.array([r[field] for r in delta if r["grup"] == "ozgun+ek"])
        print(field, f"{d.mean():+.3f} ± {d.std(ddof=1):.3f}", d.round(3))
