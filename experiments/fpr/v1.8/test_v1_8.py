"""Ham veri gerektirmeyen V1.8 kontrolleri."""
import csv
import unittest

import numpy as np

import FPR_deney_v1_8 as lab


def read(name):
    with (lab.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Checks(unittest.TestCase):
    def test_continuity(self):
        t = np.arange(40) * 50_000_000
        a = np.column_stack([t, np.ones(40), np.zeros((40, 2))])
        np.testing.assert_array_equal(list(lab.windows(a)), np.ones((1, 40)))
        # İki yarım kayıt araya zaman boşluğu girdiğinde birleştirilmemeli.
        a[20:, 0] += 1_000_000_000
        self.assertEqual(list(lab.windows(a)), [])
        np.testing.assert_array_equal(list(lab.windows(np.vstack([a, a]))), [])

    def test_matching(self):
        groups = [np.array([0]*8 + [1]*7), np.array([0]*4 + [1]*9)]
        used = [np.zeros(len(a), bool) for a in groups]
        quota = [0]*3 + [1]*4
        first = lab.select(groups, used, quota, 101)
        second = lab.select(groups, used, quota, 102)
        for g, a, b in zip(groups, first, second):
            np.testing.assert_array_equal(g[a], quota)
            np.testing.assert_array_equal(g[b], [0, 1, 1, 1])
            self.assertFalse(set(a) & set(b))

    def test_test_exclusion(self):
        rng = np.random.default_rng(8)
        z = rng.random((6, 490, 28))
        x = z.copy()
        x[:, 320:] *= 100
        for method in ("v5", "v7"):
            a, ta, _, _ = lab.setup(z.reshape(-1, 28), method)
            b, tb, _, _ = lab.setup(x.reshape(-1, 28), method)
            test = rng.random((10, 28))
            self.assertEqual(ta, tb)
            np.testing.assert_array_equal(a.distances(test), b.distances(test))

    def test_tables(self):
        def index(name):
            rows = read(name)
            result = {(r["seed"], r["yontem"], r["grup"], r["cihaz"]): r for r in rows}
            self.assertEqual(len(rows), len(result))
            self.assertEqual(len(rows), 120)
            return result
        devices = index("cihaz.csv")
        full = index("FPR_sonuclar_v1_8.csv")
        self.assertEqual(devices.keys(), full.keys())
        for key, r in devices.items():
            f = full[key]
            fixed = full[key[:2]+("v7", "telefon")]
            n = int(r["n"])
            self.assertEqual(int(f["toplam"]), n + 400)
            self.assertEqual(n, int(devices[key[:3]+("telefon",)]["n"]))
            self.assertEqual(f["esik"], fixed["esik"])
            for i in range(5):
                for j in range(6):
                    self.assertEqual(f[f"k_{i}_{j}"], fixed[f"k_{i}_{j}"])
            for j in range(6):
                self.assertEqual(r[f"oda_{j}"], f[f"k_5_{j}"])
            self.assertAlmostEqual(float(r["hareket"]), 100*(int(r["oda_2"])+int(r["oda_5"]))/n)

    def test_paired_differences(self):
        rows = read("cihaz.csv")
        diff = read("farklar.csv")
        self.assertEqual(len(diff), 60)
        for item in diff:
            pair = {r["cihaz"]: r for r in rows if all(
                r[k] == item[k] for k in ("seed", "yontem", "grup"))}
            for key in ("hareket", "wisdm", "ses", "aski"):
                self.assertAlmostEqual(float(item[key]), float(pair["telefon"][key]) -
                                       float(pair["saat"][key]))


if __name__ == "__main__":
    unittest.main()
