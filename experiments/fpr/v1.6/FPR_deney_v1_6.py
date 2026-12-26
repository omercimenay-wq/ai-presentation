"""V1.6 · Yedi yoklamanın her birinde ortak düzey ve üç bölgesel fark."""
import argparse
import csv
from pathlib import Path
import numpy as np
from sklearn.metrics import f1_score, confusion_matrix
from threadpoolctl import threadpool_limits
from veriler import HERE, prepare, v3, v5

H = np.array([[1, 1, 1, 1], [-1, 1, -1, 1],
              [1, 1, -1, -1], [1, -1, -1, 1]], float) / 2
SETS = ("ozgun", "ek", "yeni")
METHODS = ("harita64", "fpr7", "v5", "v6", "dik28", "v5_olceksiz", "v6_olceksiz")


def rotate(z, matrix=H):
    return (matrix @ z.reshape(-1, 4, 7)).reshape(-1, 28)


def views(x):
    yield "harita64", 0, x.reshape(-1, 64), False
    yield "fpr7", 0, v3.v2.full_profile(x), True
    z = v3.v2.local_profile(x)
    w = rotate(z)
    for label, a in (("v5", z), ("v6", w)):
        yield label, 0, a, True
        yield label + "_olceksiz", 0, a, False
    for draw in range(32):
        q, r = np.linalg.qr(np.random.default_rng(62000 + draw).normal(size=(4, 4)))
        yield "dik28", draw, rotate(z, q * np.sign(np.diag(r))), True


def scores(dist, threshold):
    # Altı oda açık. Etiket ve tür sadece bu kararların ardından değerlendirilir.
    pred = dist.argmin(axis=1)
    keep = v3.gap(dist) > threshold
    y = np.repeat(np.arange(6), len(pred) // 6)
    hit = pred == y
    row = dict(n=len(y), dogruluk=v3.pct(hit), makro_F1=100*f1_score(y, pred, average="macro"),
               tur=v3.pct(pred % 3 == y % 3), aski=v3.pct(~keep), kabul=v3.pct(hit[keep]) if keep.any() else np.nan,
               ilk_uc=v3.pct(hit[y < 3]), esik=threshold)
    for i, label in enumerate(v3.PAIRS):
        sel = y % 3 == i
        ids = np.array([i, i+3])
        best = ids[dist[sel][:, ids].argmin(axis=1)]
        row[label] = v3.pct(best == y[sel])
        row[label+"_alti"] = v3.pct(hit[sel])
    row["cift"] = (row["ses"] + row["hareket"]) / 2
    cm = confusion_matrix(y, pred, labels=np.arange(6))
    row.update({f"k_{i}_{j}": cm[i, j] for i in range(6) for j in range(6)})
    return row


def measure(z, standard):
    chunks = [np.split(t, [240, 320, 400, 480]) for t in np.split(z, 6)]
    bank = v3.Bank(z.shape[1], standard)
    for k, room in enumerate(chunks, 1):
        bank.add(room[0])
        if k == 3:
            old = [bank.distances(np.vstack([c[j] for c in chunks[:3]])) for j in (2, 3, 4)]
    cal = bank.distances(np.vstack([c[1] for c in chunks]))
    threshold = np.quantile(v3.gap(cal), .1)
    matrices, rows = [cal, *old], []
    for j, original in enumerate(old, 2):
        dist = bank.distances(np.vstack([c[j] for c in chunks]))
        matrices.append(dist)
        row = scores(dist, threshold)
        row["ilk_uc_once"] = v3.pct(original.argmin(axis=1) == np.repeat(np.arange(3), len(original)//3))
        row["eski_fark"] = row["ilk_uc"] - row["ilk_uc_once"]
        rows.append(row)
    return rows, matrices


def verify_v5(rows):
    for group, name in zip(SETS[:2], ("FPR_sonuclar_v1_5.csv", "ek_sinama.csv")):
        with (v5.HERE / name).open(encoding="utf8") as f:
            ref = {(int(r["seed"]), r["yontem"], int(r["oda"])): r for r in csv.DictReader(f)
                   if r["kesit"] == "kosullu"}
        for a in rows:
            if a["grup"] != group or a["yontem"] not in ("v5", "harita64", "fpr7"):
                continue
            method = "bolgesel28" if a["yontem"] == "v5" else a["yontem"]
            r = ref[a["seed"], method, 6]
            for field in (a.keys() & r.keys()) - {"yontem"}:
                assert abs(float(r[field])-a[field]) < 1e-7, (field, group, method)
            assert abs(float(ref[a["seed"], method, 3]["dogruluk"])-a["ilk_uc_once"]) < 1e-7


def run(root, offline):
    rows, errors = [], []
    for seed, x in prepare(root, offline):
        assert x.shape == (6*490, 8, 8)
        draws = {}
        for method, draw, z, scale in views(x):
            values, matrices = measure(z, scale)
            if method == "v5_olceksiz":
                before = matrices
            if method == "v6_olceksiz":
                error = max(np.max(np.abs(a-b)) for a, b in zip(matrices, before, strict=True))
                assert error < 1e-10
                errors.append(error)
            for group, r in zip(SETS, values, strict=True):
                draws.setdefault((group, method), []).append(r)
        for (group, name), items in draws.items():
            row = dict(seed=seed, grup=group, yontem=name, cekilis=len(items))
            row.update({k: np.mean([r[k] for r in items]) for k in items[0]})
            rows.append(row)
        print(seed, "ölçeksiz en büyük hata", errors[-1], flush=True)
    verify_v5(rows)
    return rows


def compare(rows):
    def value(s, groups, name, metric):
        return np.mean([r[metric] for r in rows if r["seed"] == s and
                        r["grup"] in groups and r["yontem"] == name])
    metrics = ("ses", "hareket", "cift", "makro_F1", "dogruluk")
    out = []
    for groups in (SETS[:2], SETS[2:]):
        for s in v3.SEEDS:
            r = dict(seed=s, grup="+".join(groups))
            for key in metrics:
                r[key] = value(s, groups, "v6", key) - value(s, groups, "v5", key)
            out.append(r)
            print(r["grup"], s, *(f"{key} {r[key]:+.3f}" for key in metrics))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        result = run(args.data, args.offline)
        delta = compare(result)
    args.out.mkdir(exist_ok=True, parents=True)
    v3.write(result, args.out / "FPR_sonuclar_v1_6.csv")
    v3.write(delta, args.out / "farklar.csv")
