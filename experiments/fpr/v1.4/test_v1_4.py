"""Çevrimdışı kesit ve yayımlanmış tablo denetimleri."""
import csv
import io
import unittest
import wave

import numpy as np

from FPR_deney_v1_4 import AUDIO, HERE, middle, v3, veri


def wav(x):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as f:
        f.setparams((1, 2, 8000, 0, "NONE", "NONE"))
        f.writeframes(np.asarray(x, dtype="<i2").tobytes())
    return buf.getvalue()


class TestV4(unittest.TestCase):
    def test_middle_length_and_alignment(self):
        for size in (1024, 1025, 2048, 2049):
            x = np.arange(size)
            start = (size - 1024) // 2
            np.testing.assert_array_equal(middle(wav(x)), x[start:start + 1024] / 32768)
        with self.assertRaises(ValueError):
            middle(wav(np.zeros(1023)))

    def test_impulse_outside_middle(self):
        x = np.zeros(4096)
        x[2] = 16000
        self.assertGreater(veri.audio_block(wav(x)).max(), 0)
        self.assertEqual(middle(wav(x)).max(), 0)

    def test_published_pairs(self):
        with (HERE / "FPR_sonuclar_v1_4.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        table = {(r["kesit"], int(r["seed"]), r["yontem"], int(r["oda"])): r for r in rows}
        self.assertEqual(len(rows), 400)
        self.assertEqual(set(table), {(c, s, m, k) for c in ("tepe", "orta") for s in v3.SEEDS
                                      for m in v3.METHODS for k in range(2, 7)})
        with (v3.HERE / "FPR_sonuclar_v1_3.csv").open(encoding="utf8") as f:
            for r in csv.DictReader(f):
                base = table["tepe", int(r["seed"]), r["yontem"], int(r["oda"])]
                self.assertEqual(r, {k: base[k] for k in r})
        for (cut, seed, method, count), r in table.items():
            if count != 6:
                continue
            cm = np.array([[float(r[f"k_{i}_{j}"]) for j in range(6)] for i in range(6)])
            np.testing.assert_allclose(cm.sum(axis=1), 80)
            self.assertAlmostEqual(cm.trace() / 480 * 100, float(r["dogruluk"]), places=6)
            for i, name in AUDIO.items():
                self.assertAlmostEqual(float(r[f"{name}_dogru"]), cm[i, i] * 1.25, places=6)
                self.assertAlmostEqual(float(r[f"{name}_diger_ses"]), cm[i, 5-i] * 1.25, places=6)
                if cut == "orta" and method in ("bolgesel28", "harita64"):
                    old = table["tepe", seed, method, 6]
                    delta = int(r[f"{name}_duzelen"]) - int(r[f"{name}_bozulan"])
                    self.assertEqual(delta, cm[i, i] - float(old[f"k_{i}_{i}"]))


if __name__ == "__main__":
    unittest.main()
