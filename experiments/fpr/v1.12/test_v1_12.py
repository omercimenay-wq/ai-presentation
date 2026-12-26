"""V1.12 kontrolleri. Sonuç dosyalarını kullanır, arşivleri yeniden açmaz."""
import csv
import unittest

import numpy as np

import FPR_deney_v1_12 as exp


def read(file):
    with (exp.HERE / file).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_only_p7(self):
        x = np.random.default_rng(312).random((7, 8, 8))
        before = x.copy()
        data = exp.views(x)
        self.assertEqual(len(data), 10)
        np.testing.assert_array_equal(x, before)
        z = exp.profile(x)
        np.testing.assert_array_equal(z, data[exp.NEW])
        plain = data[exp.BASE].reshape(-1, 4, 7)
        np.testing.assert_array_equal(z.reshape(-1, 4, 7)[:, :, :6], plain[:, :, :6])
        np.testing.assert_allclose(z[:, 6::7], data[exp.SORTED][:, 6::7], atol=1e-14)
        np.testing.assert_allclose(exp.profile(x[:1]), z[:1], atol=1e-14)
        self.assertGreater(abs(z - data[exp.BASE]).max(), .01)

    def test_energy_identity(self):
        # Bağımsız hesap. Sıralı merkez = sütun içi tüm mutlak enerji
        # farklarının toplamı / (3 × bölge enerjisi).
        x = np.random.default_rng(313).random((9, 8, 8))
        x[0] = 0
        x[1] = .5
        x[2, :4] = 0
        x[2, 0, 0] = 1
        p7 = exp.sorted_center(x)
        for i, a in enumerate(x):
            for j, (r, c) in enumerate(((0, 0), (0, 4), (4, 0), (4, 4))):
                e = a[r:r+4, c:c+4]**2
                diff = sum(abs(e[k]-e[l]).sum() for k in range(4) for l in range(k))
                self.assertAlmostEqual(p7[i, j], diff / (3*e.sum()) if e.sum() else 0.)
        self.assertAlmostEqual(p7[2, 0], 1.)
        np.testing.assert_allclose(exp.sorted_center(x[:, [3, 2, 1, 0, 5, 7, 4, 6]]), p7)

    def test_splits_and_contributions(self):
        x = np.random.default_rng(311).random((6, 490, 28))

        def snapshot():
            z = x.reshape(-1, 28)
            bank, t, *_ = exp.v8.setup(z, exp.NEW)
            five, u = exp.v10.before_six(z, exp.NEW)
            self.assertTrue(bank.standard and five.standard)
            np.testing.assert_array_equal(bank.centers[:5], five.centers)
            z0 = np.array(bank.centers)
            parts = exp.v11.contributions(bank, z0)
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
        rows = read("katki.csv")
        self.assertEqual(len(rows), 60)
        for r in rows:
            self.assertAlmostEqual(float(r["yalniz_p7_p7"]), float(r["v5_sirali_p7"]))
            self.assertAlmostEqual(float(r["yalniz_p7_toplam"])-float(r["v5_toplam"]),
                                   float(r["yalniz_p7_p7"])-float(r["v5_p7"]))
        summary = read("ozet.csv")
        self.assertEqual(len(summary), 12)
        for row in summary:
            diff = [r for r in read("farklar.csv")
                    if all(row[k] == r[k] for k in ("grup", "cihaz"))]
            self.assertEqual(len(diff), 5)
            d = [float(r["wisdm_v5"]) for r in diff]
            self.assertEqual(int(row["n"]), sum(int(r["n"]) for r in diff))
            self.assertAlmostEqual(np.mean(d), float(row["v12_eksi_v5"]))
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
            self.assertEqual(len(data), 5*6*2*10)
            return index

        devices = table("cihaz.csv")
        full = table("FPR_sonuclar_v1_12.csv")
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
        self.assertEqual(len(changes), 60)
        for r in changes:
            k = r["seed"], r["grup"], r["cihaz"]
            a, b = (devices[k+(m,)] for m in (exp.BASE, exp.NEW))
            for i in range(6):
                self.assertEqual(sum(int(r[f"gecis_{i}_{j}"]) for j in range(6)), int(a[f"oda_{i}"]))
                self.assertEqual(sum(int(r[f"gecis_{j}_{i}"]) for j in range(6)), int(b[f"oda_{i}"]))
            self.assertAlmostEqual(float(r["wisdm_v5"]), float(b["wisdm"])-float(a["wisdm"]))
            self.assertAlmostEqual(float(r["wisdm_v5"]), 100*(int(r["kazanc"])-int(r["kayip"]))/int(r["n"]))

    def test_transfer(self):
        rows = read("aktarim.csv")
        self.assertEqual(len(rows), 50)
        for row in rows:
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), 10)


if __name__ == "__main__":
    unittest.main()
