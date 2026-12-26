"""V1.7'nin cihaz kontrolünü sabit V1.5 kuralıyla etkinliklere ayır."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import FPR_deney_v1_7 as lab


def run(root, offline):
    with (lab.HERE / "cihaz.csv").open(encoding="utf8") as file:
        saved = {(int(r["seed"]), r["cihaz"]): r for r in csv.DictReader(file)
                 if r["yontem"] == "v5"}
    rows = []
    for seed, x in lab.prepare(root, offline):
        if seed == lab.v3.SEEDS[0]:
            pairs = lab.matched(root)
            phone, y, g = lab.device_data(root, "phone")
        original, p, w, _ = pairs[seed]
        # V1.7 tüm 80 çifti korudu. Aynı kişi ve etkinlik sırasını tekrar oluştur.
        _, _, test = lab.veri.partition((np.arange(len(y)), y, g), 5, seed)
        np.testing.assert_array_equal(phone[test], original)
        assert len(test) == len(p) == len(w) == 80
        # Her kişi ve etkinlik bloğunda etiket tek. İç sıra sayımı etkilemez.
        labels = np.concatenate([np.sort(y[test][g[test] == person]) for person in np.unique(g[test])])
        bank = lab.v3.Bank(28, True)
        for room in np.split(x, 6):
            bank.add(lab.v3.v2.local_profile(room[:240]))
        for tag, windows in (("telefon", p), ("saat", w)):
            d = bank.distances(lab.v3.v2.local_profile(windows))
            pred = d.argmin(axis=1)
            expected = [int(saved[seed, tag][f"oda_{j}"]) for j in range(6)]
            np.testing.assert_array_equal(np.bincount(pred, minlength=6), expected)
            for j, action in enumerate(("yurume", "oturma", "ayakta")):
                chosen = pred[labels == j]
                counts = np.bincount(chosen, minlength=6)
                rows.append(dict(seed=seed, cihaz=tag, etkinlik=action, n=len(chosen),
                                 hareket=lab.v3.pct(np.isin(chosen, [2, 5])),
                                 **{f"oda_{i}": int(n) for i, n in enumerate(counts)}))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "sonuclar.csv")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        rows = run(args.data, args.offline)
    lab.v3.write(rows, args.output)
