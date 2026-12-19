"""Split Digits üzerinde ReLU'nun sıfırladığı bileşeni yönlendirmede kullan."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from baselines.centers import class_centers, nearest
from experiments.model import fit, hidden, tasks


def views(x, first):
    z = x @ first[1] + first[2]
    pos = np.maximum(z, 0)
    neg = np.maximum(-z, 0)
    return {
        "relu": pos,
        "iki_kanal": np.column_stack([pos, neg]),
        "dogrusal": z,
        "piksel": x,
    }


def evaluate(seed):
    experts, centers, owners = [], {}, []
    images, digits = [], []
    for t, (train, y, test, local) in enumerate(tasks("split", seed, 5, "digits")):
        key = seed * 87 + t
        ids = np.random.default_rng(key).permutation(len(train))[len(train) // 4 :]
        x, b = train[ids], y[ids]
        experts.append(fit(x, b, 2, key))
        # Her görev aynı dondurulmuş katmanda ölçülür.
        for method, h in views(x, experts[0]).items():
            centers.setdefault(method, []).extend(class_centers(h, b))
        owners.extend([t] * len(np.unique(b)))
        images.append(test)
        digits.append(2 * t + local)
    X = np.concatenate(images)
    target = np.concatenate(digits)
    for method, h in views(X, experts[0]).items():
        route = np.asarray(owners)[nearest(h, centers[method])]
        pred = np.full(len(X), -1)
        for t, net in enumerate(experts):
            idx = route == t
            logits = hidden(X[idx], net) @ net[3] + net[4]
            pred[idx] = 2 * t + logits.argmax(1)
        assert np.all(pred >= 0)
        yield {
            "seed": seed,
            "yontem": method,
            "boyut": h.shape[1],
            "gorev_yuzde": 100 * np.mean(route == target // 2),
            "rakam_yuzde": 100 * np.mean(pred == target),
            "merkez_bayt": np.asarray(centers[method]).nbytes,
        }


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        df = pd.DataFrame(row for seed in range(101, 106) for row in evaluate(seed))
    print(
        df.groupby("yontem")[["gorev_yuzde", "rakam_yuzde"]]
        .agg(["mean", "std"])
        .round(3)
    )
    print(df.pivot(index="seed", columns="yontem", values="gorev_yuzde").round(3))
    output = ROOT / "runs" / "2026-12-19"
    output.mkdir(exist_ok=True, parents=True)
    df.to_csv(output / "results.csv", index=False, float_format="%.8f")
