"""005 · Veri arşivi olmadan çalışabilen küçük doğruluk sınamaları."""
import unittest
from unittest.mock import patch

import numpy as np

import deney as d


class TestCoding(unittest.TestCase):
    def setUp(self):
        # Sınırlar, sabit alanlar ve doğrusal olmayan rejim.
        self.x = np.concatenate((np.zeros((1, 8, 8)), np.ones((1, 8, 8)),
                                 np.eye(64).reshape(64, 8, 8),
                                 np.random.default_rng(84).random((12, 8, 8))))

    def test_neighborhood_coverage_including_edges(self):
        for method in (d.CODE, d.PERIOD):
            masks, rows = d.TABLES[method]
            self.assertEqual(len(set(masks)), 6)
            self.assertEqual(len(rows), 21)
            for target, choices in rows.items():
                selected = dict(choices)
                for r in range(8):
                    mask = masks[selected[r]] if r in selected else ()
                    for i in range(max(0, r-1), min(8, r+2)):
                        self.assertEqual(i in target, i in mask)

    def test_every_field_and_call_count(self):
        original = {}
        with patch.object(d.lab, "paths", wraps=d.lab.paths) as op:
            expected, power, n = d.profile(self.x, d.DIRECT, original.__setitem__)
            self.assertEqual((n, op.call_count, len(original)), (129, 129, 126))
            for method in (d.CODE, d.PERIOD):
                op.reset_mock()
                observed = {}
                z, p, calls = d.profile(self.x, method, observed.__setitem__)
                self.assertEqual((calls, op.call_count), (39, 39))
                self.assertEqual(original.keys(), observed.keys())
                for k in original:
                    np.testing.assert_array_equal(original[k], observed[k])
                np.testing.assert_array_equal(z, expected)
                np.testing.assert_array_equal(p, power)

    def test_004_independent_code(self):
        old_power, e, s, _ = d.prev.probe(self.x)
        base = d.lab.signatures(self.x)["sirali28"]
        actual, power, _ = d.profile(self.x, d.CODE)
        np.testing.assert_allclose(actual, np.column_stack((base, e-s)), atol=d.TOL, rtol=0)
        np.testing.assert_allclose(power, old_power, atol=d.TOL, rtol=0)
        self.assertTrue(np.isfinite(actual).all())

    def test_single_and_mixed_batch(self):
        before = self.x.copy()
        single = d.profile(self.x[-1:], d.CODE)[0]
        batch = d.profile(self.x[::-1], d.CODE)[0]
        np.testing.assert_allclose(single[0], batch[0], atol=d.TOL, rtol=0)
        np.testing.assert_array_equal(self.x, before)

    def test_broken_assumptions(self):
        right = d.profile(self.x, d.CODE)[0]
        wrong = d.profile(self.x, d.SHIFT)[0]
        np.testing.assert_array_equal(right[:, :28], wrong[:, :28])
        self.assertGreater(np.max(np.abs(right[:, 28:] - wrong[:, 28:])), d.TOL)
        self.assertGreater(d.wide_error(), d.TOL)


if __name__ == "__main__":
    unittest.main()
