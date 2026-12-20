"""CPU kontrolleri. Veri indirmez."""
import csv
import unittest

import numpy as np

import deney as d


class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(113).random((3, 8, 8))

    def test_masks(self):
        x = self.x.copy()
        a = d.mute(x, 1, 1, 5)
        b = d.mute(x, 2, 6)
        np.testing.assert_array_equal(x, self.x)
        np.testing.assert_array_equal(a[:, [1, 5]], 0.)
        np.testing.assert_array_equal(a[:, [0, 6]], x[:, [0, 6]])
        np.testing.assert_array_equal(b[:, :, 6], 0.)
        np.testing.assert_array_equal(b[:, :, 5], x[:, :, 5])

    def test_independent_examples(self):
        z, far = d.probe(self.x)
        self.assertLessEqual(far, 1e-12)
        self.assertGreater(z["fark"].max(), 1e-6)
        mixed, _ = d.probe(np.stack([np.zeros((8, 8)), self.x[1]]))
        for key, a in z.items():
            self.assertEqual(a.shape, (3, 12))
            np.testing.assert_array_equal(mixed[key][0], 0.)
            np.testing.assert_allclose(mixed[key][1], a[1], atol=1e-14, rtol=0)

    def test_joint_minus_separate(self):
        # İlk sütunu doğrudan dört haritadan ve satır maskelerinden hesapla.
        def field(*rows):
            x = self.x.copy()
            for i in rows:
                x[:, i] = 0.
            _, _, hv, vh = d.lab.paths(x, 1 / 16)
            return hv - vh

        delta = [field(i, i + 1) - field(i) - field(i + 1) + field()
                 for i in range(7)]
        manual = np.sqrt(np.sum(np.square(delta), axis=(0, 2, 3)) / 7)
        manual /= np.linalg.norm(self.x, axis=(1, 2))
        z, _ = d.probe(self.x)
        np.testing.assert_allclose(z["fark"][:, 0], manual, atol=1e-14)
        # Aynı alanlarda paralelkenar özdeşliği her sütunda geçerli.
        np.testing.assert_allclose(z["fark"]**2 + z["arti"]**2,
                                   2 * (z["birlikte"]**2 + z["tekler"]**2),
                                   rtol=1e-12, atol=1e-15)

    def test_exchange_axes(self):
        z, _ = d.probe(self.x)
        rotated, _ = d.probe(self.x.transpose(0, 2, 1))
        for key, a in z.items():
            expected = a.reshape(3, 3, 2, 2)[:, :, ::-1].reshape(3, 12)
            np.testing.assert_allclose(rotated[key], expected, atol=1e-14)

    def test_no_cross_term_in_linear_map(self):
        # Doğrusal tek sıra yankısı ayrı ayrı değişse de ortak artık sıfır.
        def linear(*indices):
            y = d.mute(self.x, 1, *indices)
            return d.lab.paths(y, 1.)[2]

        self.assertGreater(np.abs(linear(1) - linear()).max(), 0.01)
        np.testing.assert_allclose(linear(1, 2) - linear(1) - linear(2) + linear(),
                                   0., atol=1e-14)


class PublishedTables(unittest.TestCase):
    def test_all_steps_and_reference(self):
        def read(path):
            with path.open(encoding="utf8") as f:
                rows = list(csv.DictReader(f))
            table = {(r["seed"], r["yontem"], r["oda"]): r for r in rows}
            self.assertEqual(len(rows), len(table))
            return table

        current = read(d.HERE / "results.csv")
        old = read(d.HERE.parent / "002-ters-denge" / "results.csv")
        self.assertEqual(len(current), 5 * 9 * 5)
        shared = current.keys() & old.keys()
        self.assertEqual(len(shared), 5 * 4 * 5)
        for key in shared:
            for field in current[key].keys() & old[key].keys():
                self.assertEqual(current[key][field], old[key][field], (key, field))
        for seed in d.v3.SEEDS:
            for method in (*d.CONTROLS, "fark40", "fark12", "harita64",
                           "rastgele40", "bolgesel28"):
                r = current[str(seed), method, "6"]
                for i in range(6):
                    self.assertAlmostEqual(sum(float(r[f"k_{i}_{j}"]) for j in range(6)), 80.)
                self.assertLessEqual(float(r["ese_kayip"]), float(r["yeniye_kayip"]))
                self.assertAlmostEqual(sum(float(r[k]) for k in (
                    "dogruluk", "ayni_tur_hata", "farkli_tur_hata")), 100.)


if __name__ == "__main__":
    unittest.main()
