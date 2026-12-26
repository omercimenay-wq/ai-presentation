"""Küçük, çevrimdışı sağlamlık kontrolleri. Gerçek arşivlerin indirilmesi gerekmez."""
import csv
import unittest

import numpy as np

from FPR_deney_v1_3 import HERE, METHODS, SEEDS, Bank, trajectory, views
from veri import SIZES


class TestV3(unittest.TestCase):
    def test_no_batch_information(self):
        x = np.random.default_rng(7).random((5, 8, 8))
        for a, b in zip(views(x), views(x[:1]), strict=True):
            self.assertEqual(a[:2], b[:2])
            np.testing.assert_allclose(a[2][0], b[2][0], atol=1e-12)

    def test_online_moments(self):
        rng = np.random.default_rng(8)
        bank = Bank(7, True)
        seen = []
        z = rng.normal(size=(12, 7))
        for _ in range(6):
            batch = rng.normal(size=(30, 7))
            bank.add(batch)
            seen.append(batch)
            sd = np.vstack(seen).std(axis=0)
            centers = np.stack([x.mean(axis=0) for x in seen])
            ref = np.linalg.norm((z[:, None] - centers) / sd, axis=2)
            np.testing.assert_allclose(bank.distances(z), ref)

    def test_future_room_cannot_change_earlier_scores(self):
        rng = np.random.default_rng(9)
        blocks = [[rng.random((n, 7)) for n in SIZES] for _ in range(6)]
        before = trajectory(101, "fpr7", 0, blocks)
        for x in blocks[5]:
            x[:] = 10.
        after = trajectory(101, "fpr7", 0, blocks)
        for old, new in zip(before[:-1], after[:-1]):
            for k, value in old.items():
                if not k.startswith("yeni_"):
                    self.assertEqual(value, new[k])

    def test_saved_scores(self):
        with (HERE / "FPR_sonuclar_v1_3.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        expected = {(s, name, t) for s in SEEDS for name in METHODS for t in range(2, 7)}
        self.assertEqual(len(rows), len(expected))
        self.assertEqual({(int(r["seed"]), r["yontem"], int(r["oda"])) for r in rows}, expected)
        for r in rows:
            self.assertEqual(int(r["n"]), 80 * int(r["oda"]))
            if int(r["oda"]) != 6:
                continue
            cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
            np.testing.assert_allclose(cm.sum(axis=1), 80)
            self.assertAlmostEqual(cm.trace() / 480 * 100, float(r["dogruluk"]), places=6)
            same_type = np.equal.outer(np.arange(6) % 3, np.arange(6) % 3)
            self.assertAlmostEqual(cm[same_type].sum()/480*100, float(r["tur"]), places=6)


if __name__ == "__main__":
    unittest.main()
