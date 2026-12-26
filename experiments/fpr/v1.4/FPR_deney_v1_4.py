"""V1.4 · İki ses kaynağında aynı uzunlukta tepe ve orta kesitlerin eşleşmiş sınaması."""
import argparse
import csv
import hashlib
import io
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.3"))
import FPR_deney_v1_3 as v3
import veri

AUDIO = {1: "fsdd", 4: "esc"}
WIDTH = 1024


def middle(data):
    """V1.3 audio_block ile aynı kod çözme ve yeniden örnekleme. Tek fark başlangıç."""
    with wave.open(io.BytesIO(data), "rb") as f:
        assert f.getnchannels() == 1 and f.getsampwidth() == 2
        rate = f.getframerate()
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
    if rate != 8000:
        x = resample_poly(x, 8000, rate)
    if len(x) < WIDTH:
        raise ValueError("128 ms için kısa kayıt, dolgu uygulanmadı")
    start = (len(x) - WIDTH) // 2
    return x[start:start + WIDTH]


def read_audio(loader, cut):
    """V1.3 okuyucusunu tek iş parçacığında kullan. Geçici kimlikler yalnız eşleşme için."""
    original = veri.audio_block
    ids = []

    def block(data):
        ids.append(hashlib.sha256(data).digest())
        return cut(data)

    try:
        veri.audio_block = block
        sources = loader()
    finally:
        veri.audio_block = original
    return sources, ids


def centered_sources(root, base, ids):
    def load():
        return [veri.audio(root, slot == 4) for slot in AUDIO]

    audio, new_ids = read_audio(load, middle)
    assert new_ids == ids, "Kayıt sırası veya içeriği değişti"
    sources = list(base)
    for slot, (x, y, group) in zip(AUDIO, audio, strict=True):
        x /= np.maximum(x.max(axis=(1, 2), keepdims=True), 1e-15)
        assert np.isfinite(x).all() and x.shape == base[slot][0].shape
        np.testing.assert_array_equal(y, base[slot][1])
        np.testing.assert_array_equal(group, base[slot][2])
        sources[slot] = (x, y, group)
    return tuple(sources)


def verify_baseline(rows):
    """Yayımlanmış V1.3'ün 200 satırındaki bütün alanları denetle."""
    with (v3.HERE / "FPR_sonuclar_v1_3.csv").open(encoding="utf8") as f:
        old = list(csv.DictReader(f))
    for a, b in zip(old, rows, strict=True):
        for key, val in a.items():
            if not val:
                assert key not in b
            elif key == "yontem":
                assert b[key] == val
            else:
                np.testing.assert_allclose(b[key], float(val), rtol=0, atol=1e-8)


def paired_predictions(sources, seed):
    """Altı oda, orijinal kayıt sırası. Çıktı sadece eşleşmiş hata sayımı için."""
    blocks = [veri.partition(s, i, seed) for i, s in enumerate(sources)]
    result = {}
    for method in ("bolgesel28", "harita64"):
        def transform(x):
            return v3.v2.local_profile(x) if method == "bolgesel28" else x.reshape(len(x), 64)
        bank = v3.Bank(28 if method == "bolgesel28" else 64, method == "bolgesel28")
        for train, _, _ in blocks:
            bank.add(transform(train))
        for slot in AUDIO:
            test = blocks[slot][2]
            pred = bank.distances(transform(test)).argmin(axis=1)
            result[method, slot] = (pred, int((test.max(axis=(1, 2)) == 0).sum()))
    return result


def annotate(rows, sources, output_name):
    preds = {s: paired_predictions(sources, s) for s in v3.SEEDS}
    for r in rows:
        r["kesit"] = output_name
        if r["oda"] != 6:
            continue
        for slot, label in AUDIO.items():
            for j, suffix in ((slot, "dogru"), (5 - slot, "diger_ses")):
                r[f"{label}_{suffix}"] = 100 * r[f"k_{slot}_{j}"] / veri.SIZES[2]
            if (r["yontem"], slot) in preds[r["seed"]]:
                p, silent = preds[r["seed"]][r["yontem"], slot]
                counts = [r[f"k_{slot}_{j}"] for j in range(6)]
                np.testing.assert_array_equal(np.bincount(p, minlength=6), counts)
                r[f"{label}_bos_harita"] = silent
    return preds


def run(root, offline):
    base, ids = read_audio(lambda: veri.load_all(root, offline), veri.audio_block)
    old = v3.aggregate(v3.run(base))
    verify_baseline(old)
    print("V1.3 yeniden üretildi.", flush=True)
    new_sources = centered_sources(root, base, ids)
    new = v3.aggregate(v3.run(new_sources))
    pre = annotate(old, base, "tepe")
    post = annotate(new, new_sources, "orta")
    for r in new:
        if r["oda"] != 6:
            continue
        for slot, label in AUDIO.items():
            key = (r["yontem"], slot)
            s = r["seed"]
            if key in pre[s]:
                p, q = pre[s][key][0], post[s][key][0]
                r[f"{label}_duzelen"] = int(((p != slot) & (q == slot)).sum())
                r[f"{label}_bozulan"] = int(((p == slot) & (q != slot)).sum())
    return old + new


def report(rows):
    for name in ("bolgesel28", "harita64"):
        print(name, "tepe, orta, fark ± ss, farklar (101–105)")
        a = [r for r in rows if r["oda"] == 6 and r["yontem"] == name]
        for metric in ("esc_dogru", "esc_diger_ses", "fsdd_dogru", "fsdd_diger_ses",
                       "ses", "dogruluk", "makro_F1", "aski", "kabul"):
            x, y = np.array([r[metric] for r in a]).reshape(2, len(v3.SEEDS))
            d = y - x
            print(metric, f"{x.mean():.2f} {y.mean():.2f} {d.mean():+.2f} ± {d.std(ddof=1):.2f}", d.round(3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "FPR_sonuclar_v1_4.csv")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        scores = run(args.data, args.offline)
    report(scores)
    v3.write(scores, args.output)
