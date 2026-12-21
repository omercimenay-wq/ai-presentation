"""010 · Tam sayım, değişmezlikler ve deney kayıtları."""
import csv
from itertools import permutations
import unittest

import numpy as np
import deney as d


class Tests(unittest.TestCase):
    def test_all_assignments(self):
        rng = np.random.default_rng(13)
        for n, h, w in [(6, 2, 3), (8, 3, 2), (8, 2, 4)]:
            ix = np.asarray(list(permutations(range(n), h*w)))
            for x in [rng.random(n), rng.integers(0, 3, n)/2]:
                maps = x[ix].reshape(-1, h, w)
                self.assertAlmostEqual(d.expected(x, h, w), d.old.straight(maps).mean(), places=12)

    def test_floors(self):
        a = np.array([[[1., 0], [1., 0]], [[1., 1], [0., 0]]])
        np.testing.assert_allclose(d.old.expected(a), [.5, 0])
        np.testing.assert_allclose(d.expected(a.reshape(2, 4), 2, 2), [1/3, 1/3])

    def test_exact_binary(self):
        # 64 hücrede yalnız h tanesi açık. Geçit veren sekiz küme var.
        from math import comb
        for h in d.LENGTHS:
            p = d.weights(64, h, 8)
            self.assertAlmostEqual(p[63-h], 8/comb(64, h), places=14)
            self.assertTrue(np.all(p[64-h:] == 0))
            self.assertTrue(np.all(p[:6] == 0))

    def test_invariance(self):
        rng = np.random.default_rng(14)
        x = rng.random((8, 8, 8))
        x[:2] = np.array([0., 1.])[:, None, None]
        clone = x.copy()
        g = d.global_pool(x)
        p = d.window(x)
        shuffled = x.reshape(len(x), 64)[:, rng.permutation(64)].reshape(x.shape)
        np.testing.assert_allclose(g, d.global_pool(shuffled))
        np.testing.assert_allclose(g[:, 2::3], p[:, 2::3], atol=1e-13)
        np.testing.assert_allclose(g, d.global_pool(x, False)[:, [0,1,2,0,1,2,3,4,5,3,4,5]])
        self.assertGreater(np.max(abs(p-d.window(shuffled))), 1e-4)
        for op in (d.global_pool, d.window, d.quantiles):
            np.testing.assert_allclose(op(x), np.vstack([op(a[None]) for a in x]), atol=1e-13)
        np.testing.assert_array_equal(g[:2], 0)
        np.testing.assert_array_equal(p[:2], 0)
        np.testing.assert_array_equal(clone, x)

    def test_decision(self):
        z, a = np.zeros(5), np.ones(5)
        p, g = z.copy(), z.copy()
        p[0], g[1] = 1, 1
        self.assertEqual(d.decision(a, p, g, z, z, z, z), (3, False, False))
        self.assertEqual(d.decision(a, p, p, z, z, z, z), (4, True, True))
        self.assertEqual(d.decision(a, p, p, z, z, z, a), (4, True, False))
        self.assertEqual(d.decision(a, p, p, z, a, z, z), (4, True, False))

    def test_results(self):
        with (d.HERE/"results.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 675)
        self.assertEqual(len({(r["seed"], r["yontem"], r["oda"]) for r in rows}), 675)
        for s in d.v3.SEEDS:
            sub = {r["yontem"]: r for r in rows if int(r["seed"]) == s and r["oda"] == "6"}
            self.assertEqual(len(sub), 27)
            for r in sub.values():
                for i in d.IMAGES:
                    self.assertAlmostEqual(sum(float(r[f"ek_{i}_{j}"]) for j in range(6)), 200)
                self.assertAlmostEqual(float(r["ek_dogru"]),
                                       sum(float(r[f"ek_{i}_{i}"]) for i in d.IMAGES)/4)
                self.assertAlmostEqual(float(r["dogruluk"]),
                                       sum(float(r[f"k_{i}_{i}"]) for i in range(6))/4.8)
            a = sub[d.S]
            for m in (d.P, d.G, d.Q, d.B):
                self.assertAlmostEqual(float(a["kazanc_"+m])-float(a["kayip_"+m]),
                                       4*(float(a["ek_dogru"])-float(sub[m]["ek_dogru"])))


if __name__ == "__main__":
    unittest.main()
