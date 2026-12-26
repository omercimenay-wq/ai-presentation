"""V1.4 orta referansları sabitken iki sesin yalnız sınama kesitini değiştir."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_4 as v4
from FPR_deney_v1_4 import veri, v3


def run(root, offline):
    peak, ids = v4.read_audio(lambda: veri.load_all(root, offline), veri.audio_block)
    mid = v4.centered_sources(root, peak, ids)
    with (v4.HERE / "FPR_sonuclar_v1_4.csv").open(encoding="utf8") as f:
        saved = {(int(r["seed"]), r["yontem"]): r for r in csv.DictReader(f)
                 if r["kesit"] == "orta" and r["oda"] == "6"}
    out = []
    for seed in v3.SEEDS:
        blocks = [veri.partition(src, i, seed) for i, src in enumerate(mid)]
        queries = [veri.partition(src, i, seed)[2] for i, src in enumerate(peak)]
        for name in ("bolgesel28", "harita64"):
            def features(x):
                return v3.v2.local_profile(x) if name == "bolgesel28" else x.reshape(len(x), 64)
            bank = v3.Bank(28 if name == "bolgesel28" else 64, name == "bolgesel28")
            for train, _, _ in blocks:
                bank.add(features(train))
            # Her iki koşulda bütün örneklerde aynı altı uzaklık. Etiketler sadece sayımda.
            x = np.vstack([b[2] for b in blocks])
            y = np.vstack(queries)
            p = bank.distances(features(x)).argmin(axis=1)
            q = bank.distances(features(y)).argmin(axis=1)
            truth = np.repeat(np.arange(6), veri.SIZES[2])
            empty = (x.max(axis=(1, 2)) == 0)
            for i in range(6):
                row = saved[seed, name]
                obs = np.bincount(p[truth == i], minlength=6)
                np.testing.assert_array_equal(obs, [float(row[f"k_{i}_{j}"]) for j in range(6)])
                if i not in v4.AUDIO:
                    np.testing.assert_array_equal(p[truth == i], q[truth == i])
                    continue
                for group, filt in (("bos", empty), ("dolu", ~empty)):
                    use = (truth == i) & filt
                    a, b = p[use], q[use]
                    out.append(dict(seed=seed, yontem=name, kaynak=v4.AUDIO[i], orta_harita=group,
                                    n=len(a), orta_dogru=sum(a == i), tepe_dogru=sum(b == i),
                                    duzelen=sum((a != i) & (b == i)), bozulan=sum((a == i) & (b != i)),
                                    orta_diger_ses=sum(a == 5-i), tepe_diger_ses=sum(b == 5-i)))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "sonuclar.csv")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    with args.output.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for seed in v3.SEEDS:
        esc = [r for r in rows if r["seed"] == seed and r["yontem"] == "bolgesel28"
               and r["kaynak"] == "esc"]
        print(seed, "ESC farkı (puan)", 100 * sum(r["duzelen"] - r["bozulan"] for r in esc) / 80)
