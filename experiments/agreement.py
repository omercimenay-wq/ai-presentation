"""Tamamlayıcı piksel gruplarının ağırlık değişimlerine katkıları."""

import numpy as np

R = 16


def halves(d, r=R):
    rng = np.random.default_rng(489)
    return [rng.permutation(d) < d // 2 for _ in range(r)]


def agreement(x, net, masks):
    delta = net[1] - net[0]
    total = x @ delta
    score = np.zeros(len(x))
    for m in masks:
        left = x[:, m] @ delta[m]
        a, b = np.sign(left), np.sign(total - left)
        # İkinci terim, nöron eşleşmelerini karıştırınca beklenen değerdir.
        score += (a * b).mean(1) - a.mean(1) * b.mean(1)
    return score / len(masks), np.linalg.norm(total, axis=1)
