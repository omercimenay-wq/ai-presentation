"""Split Digits: aynı rakamın farklı yazım eğimlerini ayrı tutmak."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from baselines.centers import class_centers, nearest
from experiments.model import fit, hidden, tasks


def slant(x):
    """Yukarıdan aşağıya bir satırda kaç sütun kayılıyor? Ağırlık piksel şiddeti."""
    row, col = np.indices((8, 8)).reshape(2, -1)
    mass = x.sum(axis=1, keepdims=True)
    weights = np.divide(x, mass, out=np.zeros_like(x, dtype=float), where=mass > 0)
    dr = row - (weights @ row)[:, None]
    dc = col - (weights @ col)[:, None]
    cross = (weights * dr * dc).sum(axis=1)
    vertical = (weights * dr**2).sum(axis=1)
    return np.divide(cross, vertical, out=np.zeros_like(cross), where=vertical > 0)


def partitions(x, labels, key):
    """Yalnızca o görevin eğitim verisi. İki kuralda da grup boyları aynı."""
    rng = np.random.default_rng(100_000 + key)
    slope = slant(x)
    groups = {"rastgele": [], "egim": []}
    for label in np.unique(labels):
        ix = np.flatnonzero(labels == label)
        ordered = ix[np.argsort(slope[ix], kind="stable")]
        groups["egim"].extend(np.array_split(ordered, 2))
        groups["rastgele"].extend(np.array_split(rng.permutation(ix), 2))
    return groups


def views(x, first):
    z = x @ first[1] + first[2]
    pos = np.maximum(z, 0)
    return {
        "piksel": x,
        "relu": pos,
        "dogrusal": z,
        "iki_kanal": np.column_stack([pos, np.maximum(-z, 0)]),
    }


def predict(x, features, centers, experts):
    # Her görev sırayla aynı sayıda merkez ekledi. Test etiketi gerekmez.
    per_task, remainder = divmod(len(centers), len(experts))
    assert remainder == 0 and per_task in (2, 4)
    route = nearest(features, centers) // per_task
    digit = np.full(len(x), -1)
    for t, net in enumerate(experts):
        ix = route == t
        logits = hidden(x[ix], net) @ net[3] + net[4]
        digit[ix] = 2 * t + logits.argmax(axis=1)
    assert np.all(digit >= 0)
    return route, digit


def evaluate(seed):
    experts, banks, images, targets = [], {}, [], []
    for t, (train, y, test, local) in enumerate(tasks("split", seed, 5, "digits")):
        key = seed * 87 + t
        # Önceki deneyle aynı dörtte biri dışarıda bırak. Kalibrasyon yok.
        ids = np.random.default_rng(key).permutation(len(train))[len(train) // 4 :]
        x, labels = train[ids], y[ids]
        experts.append(fit(x, labels, 2, key))
        groups = partitions(x, labels, key)
        for view, h in views(x, experts[0]).items():
            banks.setdefault((view, "tek"), []).extend(class_centers(h, labels))
            if view in ("iki_kanal", "piksel"):
                for rule, parts in groups.items():
                    bank = banks.setdefault((view, rule), [])
                    bank.extend(h[p].mean(0) for p in parts)
        images.append(test)
        targets.append(2 * t + local)

    # Bütün görevler bittikten sonra sırayı karıştır. Etiketleri yalnızca puanlamada kullan.
    order = np.random.default_rng(200_000 + seed).permutation(sum(map(len, images)))
    x = np.concatenate(images)[order]
    truth = np.concatenate(targets)[order]
    features = views(x, experts[0])
    rows = []
    for (view, rule), means in banks.items():
        centers = np.asarray(means)
        route, digit = predict(x, features[view], centers, experts)
        rows.append(
            {
                "seed": seed,
                "temsil": view,
                "gruplama": rule,
                "test_n": len(x),
                "gorev_dogru": np.count_nonzero(route == truth // 2),
                "rakam_dogru": np.count_nonzero(digit == truth),
                "boyut": centers.shape[1],
                "uzaklik_sayisi": len(centers),
                "merkez_bayt": centers.nbytes,
            }
        )
    df = pd.DataFrame(rows)
    for metric in ("gorev", "rakam"):
        hits = df[metric + "_dogru"]
        baseline = hits[(df.temsil == "piksel") & (df.gruplama == "tek")].item()
        df[metric + "_yuzde"] = 100 * hits / len(x)
        df[metric + "_fark_piksel_pp"] = 100 * (hits - baseline) / len(x)
    return df


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        results = pd.concat(
            [evaluate(seed) for seed in range(101, 106)], ignore_index=True
        )
    results.to_csv(HERE / "results.csv", index=False, float_format="%.8f")
    metrics = [
        "gorev_yuzde", "rakam_yuzde", "gorev_fark_piksel_pp", "rakam_fark_piksel_pp"
    ]
    summary = results.groupby(["temsil", "gruplama"])[metrics].agg(["mean", "std"])
    print(summary.round(3).to_string())
