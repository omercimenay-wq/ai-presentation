"""Veri indirmeden çalışır. Kayıtlı sonuçları ve mekanizmayı denetler."""
import csv
import unittest
import numpy as np
import deney as lab


def twins():
    # Her desen kendi sağ ve alt kenarlarından aynalanarak 8×8'e tamamlanır.
    patches = np.array([[[0, 1, 0, 1], [1, 1, 0, 0], [1, 1, 1, 0], [0, 0, 0, 1]],
                        [[1, 1, 0, 0], [0, 1, 0, 1], [0, 1, 1, 1], [1, 0, 0, 0]]], float)
    return np.pad(patches, ((0, 0), (0, 4), (0, 4)), mode="symmetric")


class Check(unittest.TestCase):
    def test_linear_limit_and_conservation(self):
        x = np.random.default_rng(41).random((20, 8, 8))
        for limit in (*lab.LIMITS, 1.):
            h, v, hv, vh = lab.paths(x, limit)
            for y in (h, v, hv, vh):
                np.testing.assert_allclose(y.sum((1, 2)), x.sum((1, 2)), atol=1e-12, rtol=0)
                self.assertTrue(np.all((0 <= y) & (y <= 1)))
            if limit == 1.:
                np.testing.assert_allclose(hv, vh, atol=1e-12, rtol=0)

    def test_distinct_patterns(self):
        x = twins()
        for axis in (1, 2):
            a, b = x.sum(axis=axis)
            np.testing.assert_array_equal(a, b)
        sig = lab.signatures(x)
        for name in ("ortak16", "bagimsiz28"):
            a, b = sig[name]
            np.testing.assert_allclose(a, b, atol=1e-14, rtol=0)
        a, b = sig["sirali28"]
        self.assertAlmostEqual(np.linalg.norm(a - b), 0.00402308744220731)

    def test_no_cross_sample_effect(self):
        x = np.concatenate((twins(), np.zeros((1, 8, 8))))
        together = lab.signatures(x)
        for i in range(len(x)):
            for key, y in lab.signatures(x[i:i+1]).items():
                np.testing.assert_allclose(y[0], together[key][i], atol=1e-14, rtol=0)
                self.assertTrue(np.isfinite(y).all())

    def test_saved_results(self):
        def read(path):
            with path.open(encoding="utf8", newline="") as f:
                return list(csv.DictReader(f))

        rows = read(lab.HERE / "results.csv")
        key = lambda r: (int(r["seed"]), r["yontem"], int(r["oda"]))
        index = {key(r): r for r in rows}
        expected = {(s, m, k) for s in lab.v3.SEEDS for m in lab.METHODS for k in range(2, 7)}
        self.assertEqual(set(index), expected)
        self.assertEqual(len(rows), len(expected))
        for (_, _, k), r in index.items():
            if k == 6:
                cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
                np.testing.assert_allclose(cm.sum(axis=1), 80)
                self.assertAlmostEqual(100 * np.trace(cm) / cm.sum(), float(r["dogruluk"]), places=6)
        controls = read(lab.HERE.parents[1] / "fpr/v3/FPR_sonuclar_v3.csv")
        matches = [r for r in controls if key(r) in index]
        self.assertEqual(len(matches), 75)
        for r in matches:
            self.assertEqual(index[key(r)], r)


if __name__ == "__main__":
    unittest.main()
