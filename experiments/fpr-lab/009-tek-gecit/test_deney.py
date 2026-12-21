"""009 · Tam sayım, örnek bağımsızlığı ve kayıt denetimi."""
import csv
from itertools import permutations, product
import unittest

import numpy as np
import deney as d


def brute(x):
    """Tek tek satır dizilimleri. Değer tekrarı varsa tekrarlar korunur."""
    arrangements = product(*(permutations(row) for row in x))
    return np.mean([d.straight(np.array(a)) for a in arrangements])


class Test(unittest.TestCase):
    def test_permutations(self):
        rng = np.random.default_rng(901)
        for h, w in ((2, 4), (3, 3), (4, 2)):
            for x in (rng.random((h, w)), rng.integers(0, 4, (h, w))/3):
                self.assertAlmostEqual(d.expected(x), brute(x), places=12)

    def test_all_thresholds(self):
        # 8 sütunda doğrudan küme büyüklükleriyle bağımsız hesap.
        from math import comb
        for a in np.random.default_rng(902).integers(0, 7, (10, 8, 8))/6:
            expected = 0.
            for t in range(1, 7):
                sizes = (a >= t/6).sum(1)
                for k in range(1, 9):
                    p = np.prod([comb(r, k)/comb(8, k) for r in sizes])
                    expected += (-1)**(k-1)*k*comb(8, k)*p/6
            self.assertAlmostEqual(expected, d.expected(a), places=12)

    def test_close_each_pixel(self):
        for a in np.random.default_rng(903).random((12, 6, 8)):
            best = a.min(0).max()
            losses = []
            for ij in np.ndindex(a.shape):
                b = a.copy()
                b[ij] = 0
                losses.append(best-b.min(0).max())
            self.assertAlmostEqual(max(losses), d.straight(a))

    def test_one_bridge(self):
        a = np.array([[1., 0], [1., 0]])
        b = np.array([[1., 0], [0., 1]])
        np.testing.assert_allclose(d.straight(np.stack((a, b))), [1, 0])
        np.testing.assert_allclose(d.expected(np.stack((a, b))), [.5, .5])
        # Düz geçit, bütünüyle çapraz bir yolu kaçırır.
        self.assertEqual(d.prev.damage(b)[0], 1.)

    def test_independence(self):
        x = np.random.default_rng(904).random((7, 8, 8))
        x[:2] = np.array([0., 1.])[:, None, None]
        before = x.copy()
        z = d.profile(x)
        self.assertEqual(z.shape, (7, 40))
        np.testing.assert_array_equal(x, before)
        np.testing.assert_allclose(z, np.vstack([d.profile(a[None]) for a in x]))
        np.testing.assert_allclose(z[:, :28], d.profile(x, False)[:, :28])
        np.testing.assert_array_equal(z[:2, 28:], 0)
        np.testing.assert_allclose(d.expected(np.sort(x, axis=-1)), d.expected(x))

    def test_rule(self):
        b = np.zeros(5)
        self.assertTrue(d.decide(np.array([1, 1, 1, 1, 0]), b, b, b))
        self.assertFalse(d.decide(np.array([1, 1, 1, 0, 0]), b, b, b))
        self.assertFalse(d.decide(np.ones(5), b, b, np.ones(5)))

    def test_results(self):
        with (d.HERE/"results.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 525)
        self.assertEqual(len(set((r["seed"], r["yontem"], r["oda"]) for r in rows)), 525)
        for seed in d.v3.SEEDS:
            rr = {r["yontem"]: r for r in rows if int(r["seed"]) == seed and r["oda"] == "6"}
            self.assertEqual(len(rr), 21)
            for r in rr.values():
                for i in d.IMAGES:
                    self.assertAlmostEqual(sum(float(r[f"ek_{i}_{j}"]) for j in range(6)), 200)
                self.assertAlmostEqual(float(r["ek_dogru"]),
                                       (float(r["ek_0_0"])+float(r["ek_3_3"]))/4)
            new = rr[d.NEW]
            for m in d.CHECKS:
                self.assertAlmostEqual(float(new["kazanc_"+m])-float(new["kayip_"+m]),
                                       4*(float(new["ek_dogru"])-float(rr[m]["ek_dogru"])))


if __name__ == "__main__":
    unittest.main()
