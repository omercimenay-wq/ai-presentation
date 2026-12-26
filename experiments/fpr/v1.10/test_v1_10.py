"""V1.10 kontrolleri. Sonuç dosyalarını kullanır, arşivleri yeniden açmaz."""
import csv
import unittest

import numpy as np

import FPR_deney_v1_10 as exp


def read(file):
    with (exp.HERE / file).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_exact_groups_and_moments(self):
        x = np.random.default_rng(310).random((9, 8, 8))
        before = x.copy()
        z = exp.ordered(x)
        np.testing.assert_array_equal(x, before)
        for k in range(len(x)):
            for row in (0, 4):
                for col in range(8):
                    a = x[k, row:row+4, col]
                    b = z[k, row:row+4, col]
                    np.testing.assert_array_equal(b, sorted(a))
        np.testing.assert_array_equal(exp.ordered(x[:1]), z[:1])
        np.testing.assert_array_equal(exp.ordered(z), z)
        np.testing.assert_allclose(exp.v9.collapse(z), exp.v9.collapse(x))
        np.testing.assert_allclose(exp.v9.collapse(z*z), exp.v9.collapse(x*x))

    def test_what_is_destroyed(self):
        x = np.zeros((4, 8, 8))
        x[0, 0, 0] = x[1, 2, 0] = 1
        x[2, :4, 0] = .25
        z = exp.ordered(x)
        np.testing.assert_array_equal(z[0], z[1])
        self.assertFalse(np.array_equal(z[0], z[2]))
        np.testing.assert_array_equal(exp.v9.collapse(x)[0], exp.v9.collapse(x)[2])
        self.assertEqual(z[2].max(), .25)
        self.assertEqual(z[3].max(), 0.)

    def test_bank_and_calibration_isolation(self):
        x = np.random.default_rng(311).random((6, 490, 8, 8))

        def snapshot():
            z = exp.ordered(x).reshape(-1, 64)
            bank, t, *_ = exp.v8.setup(z, exp.RAW)
            five, u = exp.before_six(z, exp.SORT)
            self.assertFalse(bank.standard or five.standard)
            np.testing.assert_array_equal(bank.centers[:5], five.centers)
            return np.array(bank.centers), t, u

        a, t, u = snapshot()
        x[:, 320:] = 0
        b, t2, u2 = snapshot()
        np.testing.assert_array_equal(a, b)
        self.assertEqual((t, u), (t2, u2))
        x[5] = 0
        c, _, u3 = snapshot()
        np.testing.assert_array_equal(a[:5], c[:5])
        self.assertEqual(u, u3)

    def test_rule(self):
        self.assertTrue(exp.supported([1, 1, 1, 1, 0]))
        self.assertFalse(exp.supported([1, 2, 1, 0, 0]))
        self.assertFalse(exp.supported([1, 1, 1, 1, -4]))

    def test_counts_and_transitions(self):
        def table(file):
            data = read(file)
            index = {(r["seed"], r["grup"], r["cihaz"], r["yontem"]): r for r in data}
            self.assertEqual(len(index), len(data))
            self.assertEqual(len(data), 5*4*2*8)
            return index

        devices = table("cihaz.csv")
        full = table("FPR_sonuclar_v1_10.csv")
        for k, row in full.items():
            n = int(devices[k]["n"])
            self.assertEqual(n, int(devices[k[:2]+("telefon", exp.RAW)]["n"]))
            self.assertEqual(int(row["toplam"]), 400+n)
            old = full[k[0], "v7", "telefon", k[-1]]
            for col in ("esik", "ilk_uc_once", "ilk_uc"):
                self.assertEqual(row[col], old[col])
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), n if i==5 else 80)
                self.assertEqual(row[f"k_5_{i}"], devices[k][f"oda_{i}"])
        changes = read("farklar.csv")
        self.assertEqual(len(changes), 40)
        for r in changes:
            k = r["seed"], r["grup"], r["cihaz"]
            a, b = (devices[k+(m,)] for m in (exp.RAW, exp.SORT))
            for i in range(6):
                self.assertEqual(sum(int(r[f"gecis_{i}_{j}"]) for j in range(6)), int(a[f"oda_{i}"]))
                self.assertEqual(sum(int(r[f"gecis_{j}_{i}"]) for j in range(6)), int(b[f"oda_{i}"]))
            self.assertAlmostEqual(float(r["wisdm"]), float(a["wisdm"])-float(b["wisdm"]))
            self.assertAlmostEqual(float(r["wisdm"]), 100*(int(r["kayip"])-int(r["kazanc"]))/int(r["n"]))

    def test_transfer(self):
        rows = read("aktarim.csv")
        self.assertEqual(len(rows), 40)
        for row in rows:
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), 10)


if __name__ == "__main__":
    unittest.main()
