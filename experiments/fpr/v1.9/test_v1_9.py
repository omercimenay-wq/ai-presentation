"""Arşivleri yeniden indirmeden çalışan V1.9 denetimleri."""
import csv
import unittest

import numpy as np
import FPR_deney_v1_9 as v9


def read(name):
    with (v9.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Controls(unittest.TestCase):
    def test_column_totals_and_order(self):
        rng = np.random.default_rng(9)
        x = rng.random((5, 8, 8))
        expected = x.copy()
        for i in (0, 4):
            for j in range(8):
                expected[:, i:i+4, j] = x[:, i:i+4, j].mean(axis=1)[:, None]
        z = v9.collapse(x)
        np.testing.assert_allclose(z, expected)
        np.testing.assert_allclose(v9.collapse(z), z)
        np.testing.assert_allclose(z.reshape(-1, 2, 4, 8).sum(2),
                                   x.reshape(-1, 2, 4, 8).sum(2))
        np.testing.assert_array_equal(v9.collapse(x[1:2]), z[1:2])

    def test_no_renormalization(self):
        x = np.zeros((3, 8, 8))
        x[0, 1, 2] = 1
        x[1, 3, 2] = 1
        z = v9.collapse(x)
        np.testing.assert_array_equal(z[0], z[1])
        self.assertEqual(z.max(), .25)
        self.assertEqual(z[2].max(), 0)

    def test_projection(self):
        rng = np.random.default_rng(91)
        ref, x = rng.random((2, 16, 8, 8))
        diff = x - ref.mean(axis=0)
        coarse = v9.collapse(x) - v9.collapse(ref).mean(axis=0)
        energy = lambda a: (a**2).sum(axis=(1, 2))
        np.testing.assert_allclose(energy(diff), energy(coarse)+energy(diff-coarse))

    def test_test_data_never_change_bank(self):
        x = np.random.default_rng(92).random((6, 490, 8, 8))
        def state():
            z = v9.collapse(x.reshape(-1, 8, 8)).reshape(-1, 64)
            bank, threshold, _, _ = v9.v8.setup(z, v9.RAW)
            self.assertFalse(bank.standard)
            return bank.centers, threshold
        a, ta = state()
        x[:, 320:] = 0
        b, tb = state()
        np.testing.assert_array_equal(a, b)
        self.assertEqual(ta, tb)

    def test_directions(self):
        a = np.array([5, 5, 2, 5, 0])
        b = np.array([2, 1, 5, 5, 3])
        self.assertEqual(v9.transitions(a, b),
                         dict(kayip=2, kazanc=1, wisdm_har=1, har_wisdm=1, degisen=4))

    def test_outputs(self):
        def table(name):
            data = read(name)
            result = {(r["seed"], r["grup"], r["cihaz"], r["yontem"]): r for r in data}
            self.assertEqual(len(data), len(result))
            self.assertEqual(len(data), 5*3*2*7)
            return result

        devices, full = table("cihaz.csv"), table("FPR_sonuclar_v1_9.csv")
        for k, row in full.items():
            n = int(devices[k]["n"])
            self.assertEqual(n, int(devices[k[:2]+("telefon", v9.RAW)]["n"]))
            self.assertEqual(int(row["toplam"]), 400+n)
            ref = full[k[0], "v7", "telefon", k[-1]]
            for col in ("esik", "ilk_uc", "ilk_uc_once"):
                self.assertEqual(row[col], ref[col])
            for i in range(6):
                self.assertEqual(sum(int(row[f"k_{i}_{j}"]) for j in range(6)), n if i==5 else 80)
                self.assertEqual(row[f"k_5_{i}"], devices[k][f"oda_{i}"])
        changes = read("farklar.csv")
        self.assertEqual(len(changes), 30)
        for r in changes:
            key = r["seed"], r["grup"], r["cihaz"]
            a, b = (devices[key+(name,)] for name in (v9.RAW, v9.AVG))
            self.assertAlmostEqual(float(a["wisdm"])-float(b["wisdm"]), float(r["wisdm"]))
            self.assertAlmostEqual(100*(int(r["kayip"])-int(r["kazanc"]))/int(r["n"]),
                                   float(r["wisdm"]))


if __name__ == "__main__":
    unittest.main()
