"""006 · Arşivsiz matematik ve sızıntı denetimleri."""
import unittest

import numpy as np

import deney as d


def forward(x, length, reset):
    """İki yarıyı çarpmadan, ışığı baştan sona izleyen bağımsız hesap."""
    values = []
    for start in range(9-length):
        v = x[:, start].copy()
        for i in range(1, length):
            if reset and i == length//2:
                v = np.repeat(v.mean(axis=1, keepdims=True), 8, axis=1)
            else:
                p = np.pad(v, ((0, 0), (1, 1)), mode="edge")
                v = (p[:, :-2] + 2*p[:, 1:-1] + p[:, 2:])/4
            v *= x[:, start+i]
        values.append(v.mean(axis=1))
    return np.column_stack(values)


class TestLight(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(636).random((17, 8, 8))

    def test_direct_transport(self):
        np.testing.assert_allclose(d.spread(self.x).sum(-1), self.x.sum(-1))
        fields = iter(d.optical_fields(self.x))
        for z in (self.x, self.x.transpose(0, 2, 1)):
            for material in (z, 1-z):
                for length in (2, 4, 8):
                    left, right, reset = next(fields)
                    np.testing.assert_allclose((left*right).mean(-1),
                                               forward(material, length, False), atol=1e-14)
                    np.testing.assert_allclose(reset, forward(material, length, True).mean(1),
                                               atol=1e-14)

    def test_identical_neighbors_different_path(self):
        # İki açıklık ya aynı tarafta ya zıt tarafta. Arada iki açık katman var.
        x = np.ones((2, 8, 8))
        x[:, 0, 2:] = 0
        x[0, 3, 2:] = 0
        x[1, 3, :6] = 0
        np.testing.assert_array_equal(x.mean(2)[0], x.mean(2)[1])
        for reset in (False, True):
            pair = forward(x, 2, reset)
            np.testing.assert_array_equal(pair[0], pair[1])
        a = forward(x, 4, False)
        b = forward(x, 4, True)
        np.testing.assert_array_equal(b[0], b[1])
        self.assertGreater(a[0, 0], b[0, 0])
        self.assertEqual(a[1, 0], 0.)
        contrast = d.read(d.optical_fields(x))[0]
        self.assertGreater(contrast[0, 1], 0.)
        self.assertLess(contrast[1, 1], 0.)

    def test_mirrors_constants_and_batch(self):
        light = lambda x: d.read(d.optical_fields(x))[0]
        y = light(self.x)
        for flipped in (self.x[:, ::-1], self.x[:, :, ::-1]):
            np.testing.assert_allclose(light(flipped), y, atol=1e-13)
        np.testing.assert_allclose(light(self.x[:1]), y[:1], atol=1e-13)
        np.testing.assert_allclose(light(np.array([np.full((8, 8), v) for v in (0, .5, 1)])), 0)
        np.testing.assert_allclose(light(self.x.transpose(0, 2, 1)), np.roll(y, 6, axis=1))
        self.assertTrue(np.all(np.abs(y) <= 1))

    def test_shuffle_only_changes_alignment(self):
        f = list(d.optical_fields(self.x))
        direct, _, baseline = d.read(f)
        shuffled, _, shuffled_baseline = d.read(f, np.arange(7, -1, -1))
        np.testing.assert_array_equal(baseline, shuffled_baseline)
        self.assertGreater(np.abs(direct-shuffled).max(), 0)
        np.testing.assert_array_equal(d.read(f, np.arange(8))[0], direct)

    def test_test_set_does_not_change_summaries(self):
        x = np.random.default_rng(606).random((6, 400, 8, 8))

        def state():
            z = d.profile(x.reshape(-1, 8, 8))
            bank = d.v3.Bank(40, True)
            val = []
            for room in np.split(z, 6):
                bank.add(room[:240])
                val.append(room[240:320])
            threshold = np.quantile(d.v3.gap(bank.distances(np.vstack(val))), .1)
            return np.vstack([*bank.centers, bank.sums, bank.squares]), threshold

        before, t = state()
        x[:, 320:] = 0
        after, u = state()
        np.testing.assert_array_equal(before, after)
        self.assertEqual(t, u)


if __name__ == "__main__":
    unittest.main()
