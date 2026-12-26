"""V1.11 kontrolleri. Sonuç dosyalarını kullanır, arşivleri yeniden açmaz."""
import csv
import unittest

import numpy as np

import FPR_deney_v1_11 as exp


def read(file):
    with (exp.HERE / file).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_probes(self):
        x = np.random.default_rng(310).random((9, 8, 8))
        before = x.copy()
        data = exp.views(x)
        self.assertEqual(len(data), 9)
        np.testing.assert_array_equal(x, before)
        ordered = exp.v10.ordered(x)
        np.testing.assert_array_equal(data[exp.SORTED], exp.v3.v2.local_profile(ordered))
        a, b = (data[k].reshape(-1, 4, 7) for k in (exp.BASE, exp.SORTED))
        np.testing.assert_allclose(a[:, :, [0, 2, 3]], b[:, :, [0, 2, 3]], atol=1e-12)
        self.assertGreater(np.max(np.abs(a - b)), .01)
        for name in (exp.BASE, exp.SORTED):
            np.testing.assert_allclose(exp.views(x[:1])[name], data[name][:1])

    def test_splits_and_contributions(self):
        x = np.random.default_rng(311).random((6, 490, 28))

        def snapshot():
            z = x.reshape(-1, 28)
            bank, t, *_ = exp.v8.setup(z, exp.SORTED)
            five, u = exp.v10.before_six(z, exp.SORTED)
            self.assertTrue(bank.standard and five.standard)
            np.testing.assert_array_equal(bank.centers[:5], five.centers)
            z0 = np.array(bank.centers)
            parts = exp.contributions(bank, z0)
            self.assertEqual(parts.shape, (6, 7))
            self.assertLess(parts[2].sum(), 0)
            self.assertGreater(parts[5].sum(), 0)
            return z0, bank.sums.copy(), bank.squares.copy(), t, u

        a = snapshot()
        x[:, 320:] = 0
        b = snapshot()
        for old, new in zip(a, b):
            np.testing.assert_array_equal(old, new)
        x[5] = 0
        c = snapshot()
        np.testing.assert_array_equal(a[0][:5], c[0][:5])
        self.assertEqual(a[-1], c[-1])

    def test_diagnostics(self):
        rows = read("yoklamalar.csv")
        self.assertEqual(len(rows), 350)
        for r in rows:
            if r["yoklama"] in ("P1", "P3", "P4"):
                self.assertAlmostEqual(float(r["ort_mutlak_fark"]), 0.)
        summary = read("ozet.csv")
        self.assertEqual(len(summary), 10)
        for row in summary:
            diff = [r for r in read("farklar.csv")
                    if all(row[k] == r[k] for k in ("grup", "cihaz"))]
            self.assertEqual(len(diff), 5)
            d = [float(r["wisdm"]) for r in diff]
            self.assertEqual(int(row["n"]), sum(int(r["n"]) for r in diff))
            self.assertAlmostEqual(np.mean(d), float(row["v5_eksi_sirali"]))
            self.assertAlmostEqual(np.std(d, ddof=1), float(row["ss"]))
            self.assertEqual(exp.v10.supported(d), bool(int(row["destek"])))

    def test_rule(self):
        self.assertTrue(exp.v10.supported([1, 1, 1, 1, 0]))
        self.assertFalse(exp.v10.supported([1, 2, 1, 0, 0]))
        self.assertFalse(exp.v10.supported([1, 1, 1, 1, -4]))

    def test_counts_and_transitions(self):
        def table(file):
            data = read(file)
            index = {(r["seed"], r["grup"], r["cihaz"], r["yontem"]): r for r in data}
            self.assertEqual(len(index), len(data))
            self.assertEqual(len(data), 5*5*2*9)
            return index

        devices = table("cihaz.csv")
        full = table("FPR_sonuclar_v1_11.csv")
        for k, row in full.items():
            n = int(devices[k]["n"])
            self.assertEqual(n, int(devices[k[:2]+("telefon", exp.BASE)]["n"]))
            self.assertEqual(int(row["toplam"]), 400+n)
            old = full[k[0], "v7", "telefon", k[-1]]
            for col in ("esik", "ilk_uc_once", "ilk_uc"):
                self.assertEqual(row[col], old[col])
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), n if i==5 else 80)
                self.assertEqual(row[f"k_5_{i}"], devices[k][f"oda_{i}"])
        changes = read("farklar.csv")
        self.assertEqual(len(changes), 50)
        for r in changes:
            k = r["seed"], r["grup"], r["cihaz"]
            a, b = (devices[k+(m,)] for m in (exp.BASE, exp.SORTED))
            for i in range(6):
                self.assertEqual(sum(int(r[f"gecis_{i}_{j}"]) for j in range(6)), int(a[f"oda_{i}"]))
                self.assertEqual(sum(int(r[f"gecis_{j}_{i}"]) for j in range(6)), int(b[f"oda_{i}"]))
            self.assertAlmostEqual(float(r["wisdm"]), float(a["wisdm"])-float(b["wisdm"]))
            self.assertAlmostEqual(float(r["wisdm"]), 100*(int(r["kayip"])-int(r["kazanc"]))/int(r["n"]))

    def test_transfer(self):
        rows = read("aktarim.csv")
        self.assertEqual(len(rows), 45)
        for row in rows:
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), 10)


if __name__ == "__main__":
    unittest.main()
