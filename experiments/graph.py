"""Sabit uzmanlar arasında ileri yönlü, belirtiye göre devir."""

from math import ceil

import numpy as np

from .model import H


def symptom(z, lo, hi):
    # Her sınıf için çeyrekler arası kutunun dışına taşma.
    best = np.full(len(z), np.inf)
    code = np.zeros(len(z), dtype=int)
    for a, b in zip(lo, hi):
        gap = np.maximum(b - a, 1e-6)
        out = np.maximum(np.hstack([(a - z) / gap, (z - b) / gap]), 0)
        s = out.mean(1)
        improve = s < best
        code[improve] = out[improve].argmax(1)
        best[improve] = s[improve]
    return best, code


def node(net, x, y, cal, alpha, classwise=True):
    z = x @ net[1] + net[2]
    groups = [z[y == v] for v in np.unique(y)] if classwise else [z]
    lo, hi = np.stack([np.quantile(u, [0.25, 0.75], axis=0) for u in groups], axis=1)
    scores = symptom(cal @ net[1] + net[2], lo, hi)[0]
    k = ceil((len(cal) + 1) * (1 - alpha))
    q = np.sort(np.r_[scores, np.inf])[k - 1]
    q = max(q, 1e-12)
    return {
        "net": net,
        "lo": lo,
        "hi": hi,
        "q": q,
        "edge": np.full(2 * H, -1, dtype=int),
    }


def measure(x, u):
    z = x @ u["net"][1] + u["net"][2]
    s, code = symptom(z, u["lo"], u["hi"])
    return s / u["q"], code


def walk(x, nodes):
    # Yalnızca ziyaret edilen düğümlerin ağırlıklarına erişilir.
    dest = np.zeros(len(x), int)
    visits = np.zeros(len(x), int)
    exit_code = np.full(len(x), -1, int)
    active = np.arange(len(x))
    while len(active):
        cont = []
        for j in np.unique(dest[active]):
            ix = active[dest[active] == j]
            u = nodes[j]
            score, code = measure(x[ix], u)
            visits[ix] += 1
            v = u["edge"][code]
            free = (score > 1) & (v < 0)
            exit_code[ix[free]] = code[free]
            move = (score > 1) & (v >= 0)
            assert np.all(v[move] > j)
            dest[ix[move]] = v[move]
            cont.append(ix[move])
        active = np.concatenate(cont)
    return dest, visits, exit_code


def append_node(nodes, u, x):
    # x yalnızca yeni görevin eğitim bölümüdür. Kalibrasyon verisi içermez.
    if nodes:
        dest, _, code = walk(x, nodes)
        for j in np.unique(dest):
            c = np.unique(code[(dest == j) & (code >= 0)])
            assert np.all(nodes[j]["edge"][c] == -1)
            nodes[j]["edge"][c] = len(nodes)
    nodes.append(u)
