"""V1.5'in iki grubunu koru, eski indekse dönmeden küçük bir üçüncü grup hazırla."""
import csv
import hashlib
import io
import sys
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v1.5"))
import FPR_deney_v1_5 as v5
from FPR_deney_v1_5 import v3, v4, veri


def reserve(src, slot, extra):
    _, y, g = src
    ids = np.arange(len(y)), y, g
    parts = {s: veri.partition(ids, slot, s) for s in v3.SEEDS}
    used = np.zeros(len(y), bool)
    for s, split in parts.items():
        used[np.concatenate((*split, extra[s]))] = True
    if slot == 2:
        # Önceki HAR pencerelerinin iki komşusunu da çıkar.
        prior = used.copy()
        used[1:] |= prior[:-1]
        used[:-1] |= prior[1:]
        # Yeni pencereler de birbirleriyle örtüşmesin.
        last = -2
        for i in np.flatnonzero(~used & np.char.startswith(g, "test_")):
            if i == last + 1:
                used[i] = True
            else:
                last = i
    chosen = {}
    for s, (ref, cal, test) in parts.items():
        allowed = ~used & np.isin(g, np.unique(g[test]))
        classes = np.unique(y)
        rng = np.random.default_rng(60100 + 10*s + slot)
        ix = np.concatenate([rng.choice(np.flatnonzero(allowed & (y == label)),
                                        10 // len(classes) + int(j < 10 % len(classes)),
                                        replace=False) for j, label in enumerate(classes)])
        assert len(np.unique(ix)) == 10 and not used[ix].any()
        assert not np.isin(g[ix], g[np.r_[ref, cal]]).any()
        chosen[s] = ix
        used[ix] = True
    return chosen


def environment(root, ids):
    # V1.5'in gerçekten seçtiği kayıtları veri okurken yalnız bellekte işaretle.
    blocked = set(ids)
    encode = v5.maps

    def remember(wavs, cut):
        blocked.update(hashlib.sha256(w).digest() for w in wavs)
        return encode(wavs, cut)

    with patch.object(v5, "maps", remember):
        extra = v5.extra_esc(root, ids)
    out = {}
    with ZipFile(root / "esc.zip") as z:
        meta = next(k for k in z.namelist() if k.endswith("/meta/esc50.csv"))
        rows = list(csv.DictReader(io.StringIO(z.read(meta).decode())))
        prefix = meta.split("/")[0] + "/audio/"
        excluded = set()
        pool = {}
        for r in rows:
            digest = hashlib.sha256(z.read(prefix + r["filename"])).digest()
            if r["esc10"] == "True" or digest in blocked:
                excluded.add(r["src_file"])
            else:
                pool.setdefault(int(r["target"]), []).append((r, digest))
        rng = np.random.default_rng(61006)
        order = rng.permutation(sorted(pool))
        assert len(order) == 40
        for s in v3.SEEDS:
            wavs = []
            for k in range(10*(s-101), 10*(s-100)):
                options = pool[order[k % 40]]
                for j in rng.permutation(len(options)):
                    r, digest = options[j]
                    if r["src_file"] not in excluded and digest not in blocked:
                        excluded.add(r["src_file"])
                        blocked.add(digest)
                        wavs.append(z.read(prefix + r["filename"]))
                        break
            assert len(wavs) == 10
            out[s] = v5.fallback(encode(wavs, veri.audio_block), encode(wavs, v4.middle))
    return extra, out


def prepare(root, offline):
    peak, ids = v4.read_audio(lambda: veri.load_all(root, offline), veri.audio_block)
    mid = v4.centered_sources(root, peak, ids)
    extra = {i: v5.fresh_indices(src, i) for i, src in enumerate(peak) if i != 4}
    new = {i: reserve(peak[i], i, ix) for i, ix in extra.items()}
    esc, esc_new = environment(root, ids)
    for seed in v3.SEEDS:
        rooms = []
        for i, (p, m) in enumerate(zip(peak, mid)):
            first = np.vstack(veri.partition(p, i, seed))
            if i in v4.AUDIO:
                first = v5.fallback(first, np.vstack(veri.partition(m, i, seed)))
            if i == 4:
                second = v5.fallback(*esc[seed])
                third = esc_new[seed]
            else:
                def selected(ix):
                    return v5.fallback(p[0][ix], m[0][ix]) if i == 1 else p[0][ix]
                second, third = selected(extra[i][seed]), selected(new[i][seed])
            rooms.append(np.vstack([first, second, third]))
        yield seed, np.vstack(rooms)
