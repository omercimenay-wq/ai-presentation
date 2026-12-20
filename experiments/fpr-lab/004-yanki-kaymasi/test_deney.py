"""Veri indirmeyen sayısal ve yapısal kontroller."""
import csv
import unittest

import numpy as np

import deney as d


class Tests(unittest.TestCase):
    def test_weights_and_degeneracy(self):
        z = np.array([[1., 0, 0, 0, 0, 0, 3], [0.]*7, [1e-28]*7])
        np.testing.assert_allclose(d.weights(z, np.ones(3)) @ d.positions(1), [1.5, 0, 0])
        # Konsantrasyon değişse bile simetrik enerji aynı merkezi verir.
        twin = np.array([[1., 0, 0, 0, 0, 0, 1], [0., 0, 0, 2., 0, 0, 0]])
        np.testing.assert_array_equal(d.weights(twin, np.ones(2)) @ d.positions(1), 0)

    def test_reflection(self):
        # Satır aynası satır kaymasının işaretini ters çevirir.
        x = np.random.default_rng(25).random((5, 8, 8))
        a, e, s, _ = d.probe(x)
        b, u, v, _ = d.probe(x[:, ::-1])
        np.testing.assert_allclose(a, b, atol=1e-12)
        expected = (e-s) * np.tile([-1, -1, 1, 1], 3)
        self.assertGreater(np.abs(expected[:, 0]).max(), 1e-4)
        np.testing.assert_allclose(u-v, expected, atol=1e-12, rtol=0)

    def test_same_as_previous_and_no_batch_effect(self):
        x = np.random.default_rng(18).random((2, 8, 8))
        a, e, s, fields = d.probe(x)
        old, _ = d.prev.probe(x)
        np.testing.assert_allclose(old["fark"], a, atol=1e-13)
        z = np.column_stack([mass @ d.positions(gap) for gap, mass in fields])
        np.testing.assert_allclose(z, e-s, atol=1e-13)
        _, u, v, _ = d.probe(np.stack([np.zeros((8, 8)), x[1]]))
        np.testing.assert_array_equal((u-v)[0], 0.)
        np.testing.assert_allclose((u-v)[1], z[1], atol=1e-13)

    def test_tables(self):
        with (d.HERE / "results.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        keys = {(int(r["seed"]), r["yontem"], int(r["oda"])) for r in rows}
        self.assertEqual(len(rows), len(keys))
        self.assertEqual(len(keys), 5*5*11)
        for row in rows:
            if row["oda"] != "6":
                continue
            n = int(float(row["ek_n"]))
            for i in (2, 5):
                self.assertAlmostEqual(sum(float(row[f"ek_{i}_{j}"]) for j in range(6)), n/2)
                self.assertAlmostEqual(sum(float(row[f"k_{i}_{j}"]) for j in range(6)), 80)
            for prefix, col, size in [("k", "hareket_dogru6", 160), ("ek", "ek_dogru6", n)]:
                hits = sum(float(row[f"{prefix}_{i}_{i}"]) for i in (2, 5))
                self.assertAlmostEqual(float(row[col]), 100*hits/size)
            self.assertAlmostEqual(sum(float(row[k]) for k in
                                       ("hareket_dogru6", "hareket_karisma6", "hareket_diger6")), 100.)


if __name__ == "__main__":
    unittest.main()
