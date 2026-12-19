"""Öklid uzaklığıyla en yakın görev veya sınıf merkezini seçer."""

import numpy as np


def nearest(z, centers):
    return np.column_stack([np.linalg.norm(z - m, axis=1) for m in centers]).argmin(1)


def class_centers(x, y):
    return [x[y == j].mean(0) for j in np.unique(y)]
