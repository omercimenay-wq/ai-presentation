"""Veri arşivleri olmadan çalışan V1.7 denetimleri."""
import csv
import unittest
import numpy as np
import FPR_deney_v1_7 as lab


def read(filename):
    with (lab.HERE / filename).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


class Tests(unittest.TestCase):
    def test_streaming(self):
        rng = np.random.default_rng(7)
        bank = lab.Within(4)
        ref = []
        for n in [7, 5, 23]:
            x = rng.random((n, 4)) + n
            ref.append(x)
            bank.add(x)
            residual = np.vstack([a - a.mean(axis=0) for a in ref])
            sd = np.sqrt((residual**2).mean(axis=0))
            np.testing.assert_allclose(bank.scale(), sd)
            q = rng.random((10, 4))
            exact = np.column_stack([np.linalg.norm((q-a.mean(axis=0))/sd, axis=1) for a in ref])
            np.testing.assert_allclose(bank.distances(q), exact)

    def test_room_shift(self):
        a, b = lab.Within(2), lab.Within(2)
        z = np.array([[1., 2.], [3., 2.]])
        for shift in [0, 50, -20]:
            a.add(z)
            b.add(z+shift)
        np.testing.assert_allclose(a.scale(), b.scale())
        self.assertTrue(np.isfinite(b.distances(z)).all())

    def test_watch_cannot_change_main(self):
        x = np.random.default_rng(1).random((6*490+20, 28))
        a = lab.measure(x, "v7")[0]
        x[6*490:] += 99
        self.assertEqual(a, lab.measure(x, "v7")[0])
        x.reshape(-1, 28)[5*490+320:6*490] += 10
        b = lab.measure(x, "v7")[0]
        self.assertEqual(a[0]["esik"], b[0]["esik"])
        self.assertEqual(a[0]["ilk_uc_once"], b[0]["ilk_uc_once"])

    def test_results(self):
        rows = read("FPR_sonuclar_v1_7.csv")
        self.assertEqual(len(rows), 90)
        self.assertEqual({(int(r["seed"]), r["grup"], r["yontem"]) for r in rows},
                         {(s,g,m) for s in lab.v3.SEEDS for g in lab.v6.SETS for m in lab.METHODS})
        for r in rows:
            cm = np.array([[int(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
            np.testing.assert_array_equal(cm.sum(axis=1), np.repeat(int(r["n"])//6, 6))
            self.assertAlmostEqual(100*cm.trace()/cm.sum(), float(r["dogruluk"]), 6)
            self.assertAlmostEqual((float(r["ses"])+float(r["hareket"]))/2, float(r["cift"]), 6)
        for d in read("farklar.csv"):
            for field in ("cift", "ses", "hareket", "makro_F1", "dogruluk"):
                def avg(name):
                    return np.mean([float(r[field]) for r in rows if r["seed"] == d["seed"] and
                                    r["grup"] in d["grup"].split("+") and r["yontem"] == name])
                self.assertAlmostEqual(avg("v7")-avg("v5"), float(d[field]), 6)
        transfer = read("cihaz.csv")
        self.assertEqual(len(transfer), 60)
        for r in transfer:
            self.assertEqual(sum(int(r[f"oda_{j}"]) for j in range(6)), int(r["n"]))
            self.assertAlmostEqual(float(r["har"])+float(r["wisdm"]), float(r["hareket"]), 6)


if __name__ == "__main__":
    unittest.main()
