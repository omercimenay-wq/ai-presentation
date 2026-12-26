"""V1.14 · Sabit terim, aşama ayrımı ve sonuç denetimleri."""
import csv
import unittest
import numpy as np
import FPR_deney_v1_14 as e


def read(name):
    with (e.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_distances(self):
        rng = np.random.default_rng(140)
        bank = e.Fixed()
        reduced = e.v3.Bank(24, True)
        x = rng.normal(size=(17, 28))
        before = x.copy()
        refs = []
        for n in (5, 8, 10, 3, 9, 11):
            ref = rng.normal(size=(n, 28))
            ref[:, 6] = 0
            refs.append(ref)
            bank.add(ref)
            reduced.add(ref[:, e.KEEP])
            all_refs = np.vstack(refs)
            mean, std = all_refs.mean(0), all_refs.std(0)
            y = x.copy()
            y[:, 6::7] = mean[6::7]
            centers = np.stack([a.mean(0) for a in refs])
            d = np.linalg.norm((y[:, None] - centers) / np.where(std > 1e-12, std, 1.), axis=-1)
            np.testing.assert_allclose(bank.distances(x), d)
            np.testing.assert_allclose(d**2, reduced.distances(x[:, e.KEEP])**2+bank.offsets())
            y[:, 6::7] = 123
            np.testing.assert_array_equal(bank.distances(x), bank.distances(y))
            np.testing.assert_array_equal(x, before)

    def test_prefix_and_splits(self):
        z = np.random.default_rng(141).normal(size=(6, 490, 28))
        def setup():
            return e.setup(z.reshape(-1, 28))
        (b, t, first, _), (five, t5) = setup()
        self.assertEqual((b.n, five.n), (1440, 1200))
        z[:, 320:] *= 20
        (c, u, _, _), (_, u5) = setup()
        self.assertEqual((t, t5), (u, u5))
        np.testing.assert_array_equal(b.centers, c.centers)
        z[:, 240:320, 6::7] += 5
        self.assertEqual(setup()[0][1], t)
        z[:, 240:320, 0] += 8
        self.assertNotEqual(setup()[0][1], t)
        (_, _, f, _), (prev, h) = setup()
        z[5, :320] += 500
        (_, _, g, _), (current, v) = setup()
        self.assertEqual(f, g)
        self.assertEqual(h, v)
        np.testing.assert_array_equal(prev.offsets(), current.offsets())

    def test_joint(self):
        a = np.array([0, 1, 1, 1, 1])
        self.assertEqual(e.supported(a, a), (4, 1))
        self.assertEqual(e.supported(a, a[::-1]), (3, 0))
        self.assertEqual(e.supported(a, np.array([-4, 1, 1, 1, 1])), (4, 0))

    def test_counts(self):
        dev = read("cihaz.csv")
        full = read("FPR_sonuclar_v1_14.csv")
        self.assertEqual(len(dev), 960)
        self.assertEqual(len(read("aktarim.csv")), 60)
        keys = ("seed", "grup", "cihaz", "yontem")
        self.assertEqual(len({tuple(r[k] for k in keys) for r in dev}), 960)
        for a, b in zip(dev, full, strict=True):
            self.assertTrue(all(a[k] == b[k] for k in keys))
            n = int(a["n"])
            self.assertEqual(n+400, int(b["toplam"]))
            self.assertAlmostEqual(100*int(a["oda_5"])/n, float(a["wisdm"]))
            correct = sum(int(b[f"k_{i}_{i}"]) for i in range(6))
            self.assertAlmostEqual(100*correct/(400+n), float(b["dogruluk"]))
            for i in range(6):
                self.assertEqual(sum(int(b[f"k_{i}_{j}"]) for j in range(6)), 80 if i < 5 else n)
                self.assertEqual(a[f"oda_{i}"], b[f"k_5_{i}"])

    def test_har_transitions(self):
        rows = read("sabit.csv")
        self.assertEqual(len(rows), 5)
        full = read("FPR_sonuclar_v1_14.csv")
        for r in rows:
            cm = np.array([[int(r[f"har_gecis_{i}_{j}"]) for j in range(6)] for i in range(6)])
            self.assertEqual(cm.sum(), 80)
            for name, axis in ((e.NEW, 0), (e.PREV, 1)):
                for line in full:
                    if line["seed"] == r["seed"] and line["yontem"] == name:
                        np.testing.assert_array_equal(cm.sum(axis),
                                                      [int(line[f"k_2_{j}"]) for j in range(6)])
            self.assertAlmostEqual(float(r["sabit_har_eksi_wisdm"]),
                                   float(r["c_2"])-float(r["c_5"]))

    def test_summary(self):
        rows = read("farklar.csv")
        self.assertEqual(len(rows), 80)
        for r in rows:
            for key, prefix in (("v14_eksi_v5", ""), ("v14_eksi_v13", "v13_")):
                net = int(r[prefix+"kazanc"])-int(r[prefix+"kayip"])
                self.assertAlmostEqual(100*net/int(r["n"]), float(r[key]))
        for summary in read("ozet.csv"):
            sel = [r for r in rows if all(r[k] == summary[k] for k in ("cihaz", "grup"))]
            self.assertEqual([int(r["seed"]) for r in sel], list(e.v3.SEEDS))
            a = np.array([float(r["v14_eksi_v5"]) for r in sel])
            h = np.array([float(r["har_hata_azalma"]) for r in sel])
            self.assertAlmostEqual(a.mean(), float(summary["v14_eksi_v5"]))
            self.assertAlmostEqual(a.std(ddof=1), float(summary["ss"]))
            self.assertEqual(e.supported(a, h), (int(summary["birlikte"]), int(summary["destek"])))


if __name__ == "__main__":
    unittest.main()
