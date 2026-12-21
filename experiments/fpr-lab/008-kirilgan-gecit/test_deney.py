"""Bağımsız yol sayımı, sıralama kontrolü ve kayıt denetimi."""
import csv
from itertools import permutations, product
import unittest

import numpy as np
import deney as d


def exhaustive(a):
    h, w = a.shape
    return max(min(a[i, j] for i, j in enumerate(path))
               for path in product(range(w), repeat=h)
               if all(abs(u-v) <= 1 for u, v in zip(path, path[1:])))


class Test(unittest.TestCase):
    def test_closures(self):
        rng = np.random.default_rng(29)
        for a in rng.integers(0, 6, size=(12, 4, 3))/5:
            s, losses = d.damage(a)
            self.assertEqual(s, exhaustive(a))
            for i in range(4):
                drops = []
                for j in range(3):
                    b = a.copy()
                    b[i, j] = 0
                    drops.append(s - exhaustive(b))
                self.assertEqual(losses[i], max(drops))

    def test_orders(self):
        for v in ([1, 0, 0, 1], [.1, .4, .1, 0, .5, .9]):
            orders = np.array(list(permutations(v)))
            expected = (orders[:, 1:] * orders[:, :-1]).mean()
            self.assertAlmostEqual(d.products(np.array(v))[1], expected)

    def test_example(self):
        # İlk sütun sürekli açık, ikincisi yalnız yedek olan satırlarda açık.
        a = np.array([[1., 0], [1, 0], [1, 1], [1, 1]])
        b = a[[0, 2, 1, 3]]
        x, y = [d.products(d.damage(m)[1]) for m in (a, b)]
        np.testing.assert_allclose(x, [1/3, 1/6])
        np.testing.assert_allclose(y, [0, 1/6])

    def test_no_batch_effect(self):
        x = np.random.default_rng(11).random((5, 8, 8))
        np.testing.assert_allclose(d.probes(x), np.concatenate(
            [d.probes(a[None]) for a in x], axis=1))
        self.assertEqual(d.profile(x).shape, (5, 40))
        np.testing.assert_array_equal(d.probes(np.zeros_like(x))[:3], 0)
        np.testing.assert_allclose(d.probes(1-x)[:, :, :6], d.probes(x)[:, :, 6:])

    def test_results(self):
        with (d.HERE/"results.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 325)
        self.assertEqual(len(set((r["seed"], r["yontem"], r["oda"]) for r in rows)), 325)
        for seed in d.v3.SEEDS:
            rr = {r["yontem"]: r for r in rows if int(r["seed"]) == seed and r["oda"] == "6"}
            self.assertEqual(len(rr), 13)
            for r in rr.values():
                for i in d.IMAGES:
                    self.assertAlmostEqual(sum(float(r[f"ek_{i}_{j}"]) for j in range(6)), 200)
                self.assertAlmostEqual(float(r["ek_dogru"]),
                                       (float(r["ek_0_0"])+float(r["ek_3_3"]))/4)
            new = rr[d.NEW]
            for m in (d.CTRL, "ortak40", "kayip40", "gecit40"):
                self.assertAlmostEqual(float(new["kazanc_"+m])-float(new["kayip_"+m]),
                                       4*(float(new["ek_dogru"])-float(rr[m]["ek_dogru"])))


if __name__ == "__main__":
    unittest.main()
