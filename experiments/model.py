"""Veri akışı, kalibrasyon ayrımı ve tek gizli katmanlı uzmanlar."""

from math import ceil

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

H = 96


def load_source(seed, source="digits"):
    if source == "digits":
        X, y = load_digits(return_X_y=True)
        return train_test_split(
            X / 16.0, y, test_size=0.30, stratify=y, random_state=seed
        )
    if source != "mnist":
        raise ValueError(source)
    # Sadece isteğe bağlı Colab deneyi için. Resmî eğitim ve test kümeleri ayrı.
    from tensorflow.keras.datasets import mnist

    (tr, y), (te, r) = mnist.load_data()
    sub, _ = train_test_split(
        np.arange(len(y)), train_size=10000, stratify=y, random_state=seed
    )
    hold, _ = train_test_split(
        np.arange(len(r)), train_size=2000, stratify=r, random_state=seed
    )
    return (
        tr[sub].reshape(-1, 784) / 255.0,
        te[hold].reshape(-1, 784) / 255.0,
        y[sub],
        r[hold],
    )


def tasks(kind, seed, n, source, reverse=False):
    tr, te, y, z = load_source(seed, source)
    g = np.random.default_rng(908 + seed)
    if kind == "split":
        assert n == 5
        for t in reversed(range(n)) if reverse else range(n):
            a, b = y // 2 == t, z // 2 == t
            yield tr[a], y[a] % 2, te[b], z[b] % 2
    else:
        # Her görevde aynı resim kimlikleri, farklı piksel sırası.
        perms = []
        for _ in range(n):
            p = np.arange(tr.shape[1])
            i = g.choice(len(p), int(len(p) * float(kind)), replace=False)
            p[i] = g.permutation(i)
            perms.append(p)
        for p in perms[::-1] if reverse else perms:
            yield tr[:, p], y, te[:, p], z


def fit(X, y, k, seed, epochs=22, trunk=None):
    g = np.random.default_rng(seed)
    d = X.shape[1]
    W0 = g.normal(size=(d, H)) * np.sqrt(2 / d)
    W, b = W0.copy(), np.zeros(H)
    if trunk is not None:
        W, b = trunk[1].copy(), trunk[2].copy()
        W0 = W.copy()
    V, a = g.normal(size=(H, k)) * np.sqrt(1 / H), np.zeros(k)
    for _ in range(epochs):
        for ids in np.array_split(g.permutation(len(y)), ceil(len(y) / 32)):
            h = np.maximum(X[ids] @ W + b, 0)
            z = h @ V + a
            p = np.exp(z - z.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            p[np.arange(len(ids)), y[ids]] -= 1
            p *= 0.15 / len(ids)
            r = (p @ V.T) * (h > 0)
            W -= X[ids].T @ r
            b -= r.sum(0)
            V -= h.T @ p
            a -= p.sum(0)
    return W0, W, b, V, a


def hidden(x, net):
    return np.maximum(x @ net[1] + net[2], 0)
