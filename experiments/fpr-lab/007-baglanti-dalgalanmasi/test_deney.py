"""007 için arşiv gerektirmeyen matematik, ayrım ve çıktı denetimleri."""
import csv
from itertools import permutations, product
import unittest

import numpy as np

import deney as d


class Checks(unittest.TestCase):
    def test_all_40320_connections(self):
        # Çıkışı bağlantı bağlantı say. Yedi pencereli gerçek işlem biçimi.
        x = np.random.default_rng(707).random((1, 8, 8))
        a, b, mixed = next(d.prev.optical_fields(x))
        order = np.array(list(permutations(range(8))))
        y = np.einsum("wi,wpi->p", a[0], b[0][:, order])
        self.assertEqual(len(y), 40320)
        self.assertAlmostEqual(y.mean()/56, mixed[0])
        self.assertAlmostEqual(y.std()/y.mean(), d.fluctuation(a, b)[0])

    def test_all_independent_connections(self):
        rng = np.random.default_rng(708)
        a, b = rng.random((2, 1, 3, 3))
        orders = list(permutations(range(3)))
        y = np.array([sum(a[0, t] @ b[0, t, list(p)] for t, p in enumerate(choice))
                      for choice in product(orders, repeat=3)])
        self.assertEqual(len(y), 216)
        self.assertAlmostEqual(y.std()/y.mean(), d.fluctuation(a, b, False)[0])

    def test_two_window_example(self):
        # İki pencere de aynı yönde açılırsa birlikte değişir.
        a = np.array([[[1., 0.], [1., 0.]]])
        b = np.array([[[1., 0.], [0., 1.]]])
        self.assertAlmostEqual(d.fluctuation(a, a)[0], 1.)
        self.assertAlmostEqual(d.fluctuation(a, b)[0], 0.)
        for back in (a, b):
            self.assertAlmostEqual(d.fluctuation(a, back, False)[0], 1/np.sqrt(2))

    def test_scope_and_invariance(self):
        x = np.random.default_rng(709).random((9, 8, 8))
        a, b = d.profile(x), d.profile(x, False)
        self.assertEqual(a.shape, (9, 40))
        np.testing.assert_array_equal(a[:, :28], b[:, :28])
        np.testing.assert_allclose(a[:, 30::3], b[:, 30::3], atol=1e-13)
        self.assertGreater(abs(a - b).max(), 1e-3)
        np.testing.assert_allclose(d.profile(x[:1]), a[:1], atol=1e-13)
        dark = np.zeros((1, 8, 8))
        for flag in (False, True):
            for c in (0., .5, 1.):
                np.testing.assert_allclose(d.profile(dark+c, flag)[:, 28:], 0., atol=1e-13)
        front, back, _ = next(d.prev.optical_fields(x))
        np.testing.assert_allclose(d.fluctuation(front, back),
                                   d.fluctuation(front[..., ::-1], back), atol=1e-13)

    def test_isolated_summaries(self):
        x = np.random.default_rng(710).random((6, 400, 8, 8))

        def summary():
            z = d.profile(x.reshape(-1, 8, 8))
            bank = d.v3.Bank(40, True)
            cal = []
            for room in np.split(z, 6):
                bank.add(room[:240])
                cal.append(room[240:320])
            gap = d.v3.gap(bank.distances(np.vstack(cal)))
            return np.vstack([*bank.centers, bank.sums, bank.squares]), np.quantile(gap, .1)

        a, t = summary()
        x[:, 320:] = 0
        b, u = summary()
        np.testing.assert_array_equal(a, b)
        self.assertEqual(t, u)

    def test_records(self):
        with (d.HERE / "results.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 350)
        self.assertEqual(len({(r["seed"], r["oda"], r["yontem"]) for r in rows}), 350)
        for r in rows:
            if int(r["oda"]) != 6:
                self.assertEqual(r["yeni_ses_n"], "")
                continue
            for i in range(6):
                self.assertAlmostEqual(sum(float(r[f"k_{i}_{j}"]) for j in range(6)), 80.)
            for i in (1, 4):
                self.assertAlmostEqual(sum(float(r[f"yeni_ses_{i}_{j}"]) for j in range(6)), 40.)
            for field, j in (("dogru6", 1), ("karisma6", 4)):
                total = float(r[f"yeni_ses_1_{j}"]) + float(r[f"yeni_ses_4_{5-j}"])
                self.assertAlmostEqual(total*1.25, float(r["yeni_ses_"+field]))


if __name__ == "__main__":
    unittest.main()
