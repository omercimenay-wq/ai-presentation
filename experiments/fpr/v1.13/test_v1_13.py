"""P7 çıkarma, sızıntı ve V1.13 sonuç denetimleri. Arşiv gerektirmez."""
import csv
import unittest
import numpy as np
import FPR_deney_v1_13 as e


def read(name):
    with (e.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_features(self):
        x = np.random.default_rng(13).random((8, 8, 8))
        x[1] = 0
        before = x.copy()
        views = e.views(x)
        z = e.profile(x)
        self.assertEqual(z.shape, (8, 24))
        self.assertEqual(len(views), 11)
        for name in (e.BASE, e.PREV):
            np.testing.assert_array_equal(z.reshape(-1, 4, 6),
                                          views[name].reshape(-1, 4, 7)[:, :, :6])
        np.testing.assert_array_equal(views[e.NEW], z)
        np.testing.assert_allclose(e.profile(x[:1]), z[:1], atol=1e-14)
        np.testing.assert_array_equal(x, before)

    def test_reference_and_threshold(self):
        z = np.random.default_rng(131).normal(size=(6, 490, 24))
        def snapshot():
            bank, threshold, *_ = e.v8.setup(z.reshape(-1, 24), e.NEW)
            self.assertTrue(bank.standard)
            self.assertEqual(bank.n, 1440)
            return np.vstack([*bank.centers, bank.sums, bank.squares]), threshold

        centers, t = snapshot()
        z[:, 320:] += 10
        after, u = snapshot()
        np.testing.assert_array_equal(centers, after)
        self.assertEqual(t, u)
        z[:, 240:320] *= 4
        after, u = snapshot()
        np.testing.assert_array_equal(centers, after)
        self.assertNotEqual(t, u)

    def test_squared_distances(self):
        rng = np.random.default_rng(132)
        z = rng.normal(size=(6*490, 28))
        q = rng.normal(size=(15, 28))
        projected, *_ = e.v8.setup(z[:, e.KEEP], e.NEW)
        full, *_ = e.v8.setup(z, e.PREV)
        ref = z.reshape(6, 490, 28)[:, :240, :]
        scales = ref.reshape(-1, 28).std(axis=0)
        p7 = ((q[:, None, 6::7] - ref.mean(1)[None, :, 6::7])/scales[6::7])**2
        np.testing.assert_allclose(full.distances(q)**2,
                                   projected.distances(q[:, e.KEEP])**2 + p7.sum(2),
                                   rtol=1e-12, atol=1e-12)

    def test_support(self):
        self.assertTrue(e.v10.supported([1, 1, 1, 1, 0]))
        self.assertFalse(e.v10.supported([2, 2, 2, 0, 0]))
        self.assertFalse(e.v10.supported([1, 1, 1, 1, -4]))

    def test_counts(self):
        dev = read("cihaz.csv")
        all_rooms = read("FPR_sonuclar_v1_13.csv")
        self.assertEqual(len(dev), 770)
        self.assertEqual(len(read("aktarim.csv")), 55)
        self.assertEqual(len({tuple(r[k] for k in ("seed", "grup", "cihaz", "yontem"))
                              for r in dev}), 770)
        for a, b in zip(dev, all_rooms, strict=True):
            n = int(a["n"])
            self.assertEqual(n+400, int(b["toplam"]))
            self.assertEqual(sum(int(a[f"oda_{i}"]) for i in range(6)), n)
            self.assertAlmostEqual(100*int(a["oda_5"])/n, float(a["wisdm"]))
            correct = sum(int(b[f"k_{i}_{i}"]) for i in range(6))
            self.assertAlmostEqual(100*correct/(400+n), float(b["dogruluk"]))
            for i in range(6):
                self.assertEqual(sum(int(b[f"k_{i}_{j}"]) for j in range(6)), 80 if i < 5 else n)
                self.assertEqual(a[f"oda_{i}"], b[f"k_5_{i}"])

    def test_paired_transitions(self):
        rows = read("farklar.csv")
        self.assertEqual(len(rows), 70)
        for r in rows:
            n = int(r["n"])
            cm = np.array([[int(r[f"gecis_{i}_{j}"]) for j in range(6)] for i in range(6)])
            self.assertEqual(cm.sum(), n)
            self.assertEqual(cm[:5, 5].sum(), int(r["kazanc"]))
            self.assertEqual(cm[5, :5].sum(), int(r["kayip"]))
            for col, gain, loss in (("ekleme", "kazanc", "kayip"),
                                    ("silme", "silince_duzelen", "silince_bozulan")):
                self.assertAlmostEqual(float(r[col]), 100*(int(r[gain])-int(r[loss]))/n)
            self.assertAlmostEqual(float(r["silme"])+float(r["ekleme"]), float(r["toplam"]))
        for summary in read("ozet.csv"):
            selected = [r for r in rows if all(r[k] == summary[k] for k in ("cihaz", "grup"))]
            self.assertEqual([int(r["seed"]) for r in selected], list(e.v3.SEEDS))
            a = [float(r["ekleme"]) for r in selected]
            self.assertAlmostEqual(np.mean(a), float(summary["v12_eksi_v13"]))
            self.assertAlmostEqual(np.std(a, ddof=1), float(summary["ss"]))
            self.assertEqual(int(e.v10.supported(a)), int(summary["destek"]))


if __name__ == "__main__":
    unittest.main()
