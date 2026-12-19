"""Göreli aktivasyon koordinatlarında gözlenmeyen üçlüler."""

import numpy as np

from .model import hidden

B = 2048
D = 32
M = 128


def make_frame(net, d_in, seed, B=B, signed=False):
    rng = np.random.default_rng(6000 + seed)
    probes = (
        rng.uniform(-1.0, 1.0, (M, d_in)) if signed else rng.uniform(0, 0.65, (M, d_in))
    )
    a = hidden(probes, net)[:, :D]
    triples = rng.uniform(size=(B, M)).argsort(1)[:, :3]
    return a, triples


def coordinates(h, frame):
    # Her sütun bir probun katsayısı. En küçük normlu tam çözüm.
    avg = frame.mean(0)
    return (h - avg) @ np.linalg.pinv(frame - avg, rcond=1e-10)


def words(v, triples):
    a, b, c = triples.T
    return (v[:, a] > 0).astype(np.int16) * 4 + (v[:, b] > 0) * 2 + (v[:, c] > 0)


def forbidden(w, support=3, fourth=True):
    b = w.shape[1]
    cnt = np.bincount((w + 8 * np.arange(b)).ravel(), minlength=8 * b).reshape(b, 8)
    # Karşı pariteye ait dört hücreden eşit sayıda gözlem alınabilir mi?
    flips = [1, 2, 4, 7] if fourth else [1, 2, 4]
    stock = np.min([cnt[:, np.arange(8) ^ f] for f in flips], axis=0)
    return (cnt == 0) & (stock >= support)


def cube_scores(w, banks):
    cols = np.arange(w.shape[1])
    # Hiç kuralı bulunmayan görev otomatik biçimde öne geçemez.
    return np.stack(
        [
            tab[cols, w].sum(1) / tab.sum() if tab.any() else np.full(len(w), np.inf)
            for tab in banks
        ],
        axis=1,
    )
