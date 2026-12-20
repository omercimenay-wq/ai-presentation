"""Arşiv indirmeden denetle. Son test 001'in üç kontrolünü de doğrular."""
import csv
import itertools
import unittest
import numpy as np
import deney as lab


class Tests(unittest.TestCase):
    def test_balances(self):
        a, b, c, d = np.random.default_rng(31).random((4, 500))
        t, u = lab.transfers(a, b, c, d)
        for z in (t, u):
            m, n, p, q = a-z, b+z, c+z, d-z
            self.assertGreaterEqual(min(x.min() for x in (m, n, p, q)), -1e-14)
            np.testing.assert_allclose([m+n, p+q, m+p, n+q], [a+b, c+d, a+c, b+d])
            if z is t:
                ok = np.minimum.reduce([m, n, p, q]) > 1e-14
                np.testing.assert_allclose((m+q)[ok], (n+p)[ok])
            else:
                np.testing.assert_allclose(m*q, n*p, atol=1e-14)

    def test_counterexample_and_binary_limit(self):
        t, u = lab.transfers(.8, .4, .4, .1)
        self.assertAlmostEqual(t, .025)
        self.assertAlmostEqual(u, -.08 / 1.7)
        for x in itertools.product((0., 1.), repeat=4):
            a, b = lab.transfers(*x)
            self.assertGreaterEqual(a*b, 0.)
        board = (np.indices((8, 8)).sum(0) % 2)[None]
        z = lab.profiles(board)
        self.assertTrue((z["yalniz12"] == 0).all())
        self.assertGreater(z["bagimsiz40"][0, 28:].max(), 0.)

    def test_all_pairs(self):
        a, b = np.random.default_rng(321).normal(size=(2, 4, 9))
        exact = np.maximum(-a[:, :, None] * b[:, None, :], 0).mean(axis=(1, 2))
        np.testing.assert_allclose(lab.moments(a, b)[2]**2, exact)

    def test_invariance(self):
        x = np.random.default_rng(716).random((4, 8, 8))
        x[1] = 0
        all_z = lab.profiles(x)
        for k, y in lab.profiles(2*x[:1]).items():
            np.testing.assert_allclose(all_z[k][:1], y, atol=1e-14)
            self.assertTrue((all_z[k][1] == 0).all())
            self.assertTrue(np.isfinite(all_z[k]).all())
        for k in ("ters40", "mutlak40", "bagimsiz40"):
            np.testing.assert_array_equal(all_z[k][:, :28], all_z["ortak28"])

    def test_table(self):
        def read(path):
            with path.open(encoding="utf8") as f:
                return list(csv.DictReader(f))

        def key(r):
            return int(r["seed"]), r["yontem"], int(r["oda"])
        rows = read(lab.HERE / "results.csv")
        index = {key(r): r for r in rows}
        self.assertEqual(len(index), len(rows))
        self.assertEqual(set(index), {(s, m, n) for s in lab.v3.SEEDS
                                      for m in lab.METHODS for n in range(2, 7)})
        for (s, m, n), r in index.items():
            if n != 6:
                continue
            cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
            np.testing.assert_allclose(cm.sum(axis=1), 80)
            self.assertAlmostEqual(cm.trace() / 480 * 100, float(r["dogruluk"]), places=6)
            before = float(index[s, m, 3]["ilk_uc"])
            self.assertLessEqual(float(r["aday_farki"]), 0)
            self.assertAlmostEqual(float(r["sabit_ilk_uc"]), before+float(r["aday_farki"]), 6)
            self.assertAlmostEqual(float(r["ilk_uc"]), float(r["sabit_ilk_uc"])+float(r["olcek_farki"]), 6)
        controls = [r for r in read(lab.PREV / "results.csv") if key(r) in index]
        self.assertEqual(len(controls), 75)
        for r in controls:
            self.assertEqual({k: index[key(r)][k] for k in r}, r)


if __name__ == "__main__":
    unittest.main()
