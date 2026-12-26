"""V1.5 · Tamamen boş orta ses haritasında tepeye dön. CPU üzerinde çalışır."""
import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.4"))
import FPR_deney_v1_4 as v4
from FPR_deney_v1_4 import v3, veri

CUTS = ("tepe", "orta", "kosullu")
METHODS = ("harita64", "fpr7", "bolgesel28", "rastgele28")


def empty(x):
    return np.all(x == 0, axis=(1, 2))


def fallback(peak, mid):
    return np.where(empty(mid)[:, None, None], peak, mid)


def fresh_indices(source, slot):
    """Önceki beş bölmede kullanılan tüm satırları çıkar. Yalnız grup ve sınıf okunur."""
    _, y, g = source
    indexed = (np.arange(len(y)), y, g)
    parts = {s: veri.partition(indexed, slot, s) for s in v3.SEEDS}
    used = np.zeros(len(y), dtype=bool)
    for arrays in parts.values():
        used[np.concatenate(arrays)] = True
    if slot == 2:
        old = used.copy()
        used[:-1] |= old[1:]
        used[1:] |= old[:-1]
    fresh = {}
    for seed, (ref, cal, test) in parts.items():
        candidates = ~used & np.isin(g, np.unique(g[test]))
        rng = np.random.default_rng(50000 + 10 * seed + slot)
        chosen = []
        for label in np.unique(y):
            count = int(np.sum(y[test] == label))
            pool = np.flatnonzero(candidates & (y == label))
            chosen.extend(rng.choice(pool, count, replace=False))
        ix = np.array(chosen)
        assert len(np.unique(ix)) == 80 and not used[ix].any()
        assert not np.isin(g[ix], g[np.r_[ref, cal]]).any()
        used[ix] = True
        fresh[seed] = ix
    return fresh


def maps(wavs, cut):
    z = veri.spectrum(np.stack([cut(data) for data in wavs]))
    z /= np.maximum(z.max(axis=(1, 2), keepdims=True), 1e-15)
    assert np.isfinite(z).all()
    return z


def extra_esc(root, ids):
    """ESC-50'nin ESC-10 dışında kalan 40 sınıfı. Aynı özgün kaydı bir kez al."""
    data = {}
    seen_wav = set(ids)
    with ZipFile(root / "esc.zip") as z:
        meta = next(k for k in z.namelist() if k.endswith("/meta/esc50.csv"))
        rows = list(csv.DictReader(io.StringIO(z.read(meta).decode())))
        banned = {r["src_file"] for r in rows if r["esc10"] == "True"}
        labels = sorted({int(r["target"]) for r in rows if r["esc10"] == "False"})
        assert len(labels) == 40
        selected = {s: [] for s in v3.SEEDS}
        rng = np.random.default_rng(70000)
        for label in labels:
            pool = [r for r in rows if int(r["target"]) == label]
            unused = []
            kept = {s: [] for s in v3.SEEDS}
            for i in rng.permutation(len(pool)):
                r = pool[i]
                if r["src_file"] in banned:
                    continue
                payload = z.read(meta.split("/")[0] + "/audio/" + r["filename"])
                digest = hashlib.sha256(payload).digest()
                if digest in seen_wav:
                    continue
                banned.add(r["src_file"])
                seen_wav.add(digest)
                target = kept[100 + int(r["fold"])]
                (target if len(target) < 2 else unused).append(payload)
            for seed, pair in kept.items():
                while len(pair) < 2:
                    pair.append(unused.pop())
                selected[seed].extend(pair)
        for seed, wavs in selected.items():
            assert len(wavs) == 80
            data[seed] = maps(wavs, veri.audio_block), maps(wavs, v4.middle)
    return data


def prepare(root, offline):
    peak, ids = v4.read_audio(lambda: veri.load_all(root, offline), veri.audio_block)
    mid = v4.centered_sources(root, peak, ids)
    fresh = {slot: fresh_indices(src, slot) for slot, src in enumerate(peak) if slot != 4}
    esc = extra_esc(root, ids)
    for seed in v3.SEEDS:
        blocks = []
        for slot, (p, m) in enumerate(zip(peak, mid)):
            a = veri.partition(p, slot, seed)
            b = veri.partition(m, slot, seed)
            if slot == 4:
                extra_p, extra_m = esc[seed]
            else:
                ix = fresh[slot][seed]
                extra_p, extra_m = p[0][ix], m[0][ix]
            pt, mt = np.vstack((*a, extra_p)), np.vstack((*b, extra_m))
            if slot not in v4.AUDIO:
                np.testing.assert_array_equal(pt, mt)
            blocks.append((pt, mt, fallback(pt, mt) if slot in v4.AUDIO else mt))
        yield seed, blocks


def assessment(z, which):
    # 240 referans, 80 kalibrasyon, 80 eski ve 80 ek sınama.
    return [(a[:240], a[240:320], a[320+80*which:400+80*which]) for a in np.split(z, 6)]


def group_counts(seed, cut, which, split, blocks, row):
    """Boşluk yalnızca sonradan raporlanır. Gruptan bağımsız aynı altı uzaklık."""
    bank = v3.Bank(28, True)
    for ref, _, _ in split:
        bank.add(ref)
    result = []
    for slot in v4.AUDIO:
        pred = bank.distances(split[slot][2]).argmin(axis=1)
        expected = [row[f"k_{slot}_{j}"] for j in range(6)]
        np.testing.assert_array_equal(np.bincount(pred, minlength=6), expected)
        mask = empty(blocks[slot][1])
        test = mask[320+80*which:400+80*which]
        for label, keep in (("bos", test), ("dolu", ~test)):
            result.append(dict(seed=seed, kesit=cut, sinama=("eski", "ek")[which],
                               kaynak="ESC40" if which and slot == 4 else veri.NAMES[slot],
                               orta=label, n=int(keep.sum()),
                               dogru=int((pred[keep] == slot).sum()),
                               diger_ses=int((pred[keep] == 5-slot).sum()),
                               bos_referans=int(mask[:240].sum()), bos_kal=int(mask[240:320].sum())))
    return result


def verify(rows):
    def key(r):
        return r["kesit"], int(r["seed"]), r["yontem"], int(r["oda"])
    with (v4.HERE / "FPR_sonuclar_v1_4.csv").open(encoding="utf8") as f:
        before = {key(r): r for r in csv.DictReader(f) if r["yontem"] in METHODS}
    assert len(before) == 200
    for r in rows:
        if r["kesit"] != "kosullu":
            original = before.pop(key(r))
            for field, value in r.items():
                if isinstance(value, str):
                    assert original[field] == value
                else:
                    assert abs(float(original[field]) - value) < 1e-7, (key(r), field)
    assert not before


def run(root, offline):
    tables = [[], []]
    groups = []
    for seed, blocks in prepare(root, offline):
        for k, cut in enumerate(CUTS):
            x = np.vstack([b[k] for b in blocks])
            draws = [[], []]
            for method, draw, z in v3.views(x):
                if method not in METHODS:
                    continue
                for which in range(2):
                    split = assessment(z, which)
                    path = v3.trajectory(seed, method, draw, split)
                    draws[which].extend(path)
                    if method == "bolgesel28":
                        groups.extend(group_counts(seed, cut, which, split, blocks, path[-1]))
            for which in range(2):
                for row in v3.aggregate(draws[which]):
                    row["kesit"] = cut
                    if row["oda"] == 6:
                        for i, name in v4.AUDIO.items():
                            row[name+"_dogru"] = 1.25 * row[f"k_{i}_{i}"]
                            row[name+"_diger_ses"] = 1.25 * row[f"k_{i}_{5-i}"]
                    tables[which].append(row)
            print(seed, cut, flush=True)
    verify(tables[0])
    for a, b in zip(*tables, strict=True):
        assert a["esik"] == b["esik"]
    return *tables, groups


def report(rows):
    for cut in CUTS:
        for method in METHODS:
            r = [a for a in rows if a["kesit"] == cut and a["yontem"] == method and a["oda"] == 6]
            print(cut, method, *(f"{key}={np.mean([a[key] for a in r]):.2f}"
                                 for key in ("dogruluk", "makro_F1", "esc_dogru", "esc_diger_ses",
                                             "fsdd_dogru", "goruntu", "ses", "hareket")))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path.home() / ".cache" / "fpr")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    with threadpool_limits(limits=1):
        old, extra, detail = run(args.data, args.offline)
    args.out.mkdir(parents=True, exist_ok=True)
    for filename, table in (("FPR_sonuclar_v1_5.csv", old), ("ek_sinama.csv", extra), ("gruplar.csv", detail)):
        v3.write(table, args.out / filename)
        if table is not detail:
            print(filename)
            report(table)
