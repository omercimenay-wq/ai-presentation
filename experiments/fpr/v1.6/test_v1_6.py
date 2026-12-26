"""Arşiv gerektirmeyen dönüşüm, karar ve tablo kontrolleri."""
import csv
import unittest

import numpy as np
import FPR_deney_v1_6 as lab


def read(name):
    with (lab.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Tests(unittest.TestCase):
    def test_transform(self):
        np.testing.assert_array_equal(lab.H @ lab.H.T, np.eye(4))
        x = np.random.default_rng(13).random((10, 28))
        z = lab.rotate(x)
        np.testing.assert_allclose(lab.rotate(z, lab.H.T), x, atol=1e-14)
        np.testing.assert_allclose(lab.rotate(x[:1]), z[:1])
        common = np.tile(np.arange(7), (1, 4))
        np.testing.assert_array_equal(lab.rotate(common)[0, 7:], np.zeros(21))

    def test_no_test_calibration(self):
        x = np.random.default_rng(15).random((6, 490, 28))
        a, before = lab.measure(x.reshape(-1, 28), True)
        x[:, 480:] = 10
        b, after = lab.measure(x.reshape(-1, 28), True)
        np.testing.assert_array_equal(before[0], after[0])
        self.assertEqual(a[:2], b[:2])
        self.assertEqual(a[-1]["esik"], b[-1]["esik"])

    def test_tables(self):
        rows = read("FPR_sonuclar_v1_6.csv")
        index = {(int(r["seed"]), r["grup"], r["yontem"]): r for r in rows}
        self.assertEqual(len(rows), 105)
        self.assertEqual(set(index), {(s, g, m) for s in lab.v3.SEEDS
                                      for g in lab.SETS for m in lab.METHODS})
        for (seed, group, method), r in index.items():
            n = 10 if group == "yeni" else 80
            cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
            np.testing.assert_allclose(cm.sum(axis=1), n)
            self.assertAlmostEqual(100 * cm.trace() / (n*6), float(r["dogruluk"]), 6)
            self.assertEqual(r["esik"], index[seed, "ozgun", method]["esik"])
            if method == "v5_olceksiz":
                other = index[seed, group, "v6_olceksiz"]
                for k in ("dogruluk", "makro_F1", "cift", "aski"):
                    self.assertEqual(r[k], other[k])

    def test_deltas(self):
        rows = read("FPR_sonuclar_v1_6.csv")
        delta = read("farklar.csv")
        self.assertEqual(len(delta), 10)
        for d in delta:
            for field in ("ses", "hareket", "cift", "makro_F1", "dogruluk"):
                def avg(name):
                    return np.mean([float(r[field]) for r in rows if r["seed"] == d["seed"]
                                    and r["yontem"] == name and r["grup"] in d["grup"].split("+")])
                self.assertAlmostEqual(avg("v6") - avg("v5"), float(d[field]), 6)


if __name__ == "__main__":
    unittest.main()
