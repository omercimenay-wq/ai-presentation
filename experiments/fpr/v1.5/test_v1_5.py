"""Kamu arşivleri olmadan da çalışır."""
import csv
import unittest
import numpy as np
import FPR_deney_v1_5 as exp


def read(name):
    with (exp.HERE / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Tests(unittest.TestCase):
    def test_exact_zero_only(self):
        mid = np.zeros((3, 8, 8))
        mid[1, 0, 0] = 1e-30
        mid[2] = .1
        peak = np.ones_like(mid)
        out = exp.fallback(peak, mid)
        np.testing.assert_array_equal(out[0], peak[0])
        np.testing.assert_array_equal(out[1:], mid[1:])

    def test_separate_indices(self):
        g = np.repeat(["train", "t10k"], 2000)
        y = np.arange(len(g)) % 10
        ids = np.arange(len(g))
        src = (ids, y, g)
        extra = exp.fresh_indices(src, 0)
        union = np.concatenate(list(extra.values()))
        self.assertEqual(len(np.unique(union)), 400)
        for s in exp.v3.SEEDS:
            used = np.concatenate(exp.veri.partition(src, 0, s))
            self.assertFalse(np.isin(union, used).any())
            self.assertTrue((g[extra[s]] == "t10k").all())

    def test_tables(self):
        old = read("FPR_sonuclar_v1_5.csv")
        extra = read("ek_sinama.csv")
        def key(r):
            return r["kesit"], r["seed"], r["yontem"], int(r["oda"])
        for rows in (old, extra):
            self.assertEqual(len(rows), 300)
            self.assertEqual({key(r) for r in rows},
                             {(c, str(s), m, k) for c in exp.CUTS for s in exp.v3.SEEDS
                              for m in exp.METHODS for k in range(2, 7)})
            for r in rows:
                if r["oda"] != "6":
                    continue
                cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
                np.testing.assert_allclose(cm.sum(1), 80)
                self.assertAlmostEqual(float(r["dogruluk"]), np.trace(cm)/4.8, 6)
        for a, b in zip(old, extra, strict=True):
            self.assertEqual(key(a), key(b))
            self.assertEqual(a["esik"], b["esik"])
        previous = {key(r): r for r in read("../v1.4/FPR_sonuclar_v1_4.csv")}
        for r in old:
            if r["kesit"] != "kosullu":
                for field, val in r.items():
                    self.assertEqual(val, previous[key(r)][field])

    def test_counts(self):
        detail = read("gruplar.csv")
        self.assertEqual(len(detail), 120)
        for group, file in (("eski", "FPR_sonuclar_v1_5.csv"), ("ek", "ek_sinama.csv")):
            for row in read(file):
                if row["yontem"] != "bolgesel28" or row["oda"] != "6":
                    continue
                for i, label in exp.v4.AUDIO.items():
                    source = "ESC40" if group == "ek" and i == 4 else exp.veri.NAMES[i]
                    matches = [r for r in detail if r["sinama"] == group and
                               r["kaynak"] == source and r["seed"] == row["seed"]
                               and r["kesit"] == row["kesit"]]
                    self.assertEqual(sum(int(r["n"]) for r in matches), 80)
                    self.assertEqual(sum(int(r["dogru"]) for r in matches)*1.25, float(row[label+"_dogru"]))
                    self.assertEqual(sum(int(r["diger_ses"]) for r in matches)*1.25, float(row[label+"_diger_ses"]))


if __name__ == "__main__":
    unittest.main()
