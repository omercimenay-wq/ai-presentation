"""21 Aralık 2026 · Girdinin eğimine göre iki rakam merkezini hizala ve birleştir.

Ölçüm öncesi kural: Temiz testte hizalı karışım hem dünkü iki merkezden
hem kaydırmasız karışımdan ortalamada ve ayrı ayrı en az dört tohumda
daha yüksek görev doğruluğu vermeli. Yapay eğim ayrı bir dayanıklılık
kontrolüdür. Hiçbir sonuç yöntem veya ayar seçmek için kullanılmaz.
"""
import argparse
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from baselines.centers import class_centers, nearest
from experiments.model import fit, hidden, tasks

PREV = HERE.parent / "2026-12-20"
spec = importlib.util.spec_from_file_location("d20", PREV / "deney.py")
d20 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d20)
BASE, PAIR = "piksel_tek", "piksel_egim"
BLEND, ALIGNED = "karisim", "hizali_karisim"


def shift(templates, slope_change):
    """Son eksen 64 piksel. Her satırı orta çizgiye göre yatay kaydır.

    Çıkış sütunundan kaynak konumuna dön. İki komşudan doğrusal örnekle.
    Çerçeve dışı sıfır, sağdan sola sarma yok.
    """
    change = np.asarray(slope_change)
    row, col = np.indices((8, 8)).reshape(2, -1)
    src = col - (row - 3.5) * change[..., None]
    left = np.floor(src).astype(int)
    frac = src - left
    template = np.broadcast_to(templates, src.shape)

    def read(j):
        idx = 8*row + np.clip(j, 0, 7)
        return np.take_along_axis(template, idx, axis=-1) * ((j >= 0) & (j < 8))

    return (1-frac) * read(left) + frac * read(left+1)


def synthesize(slope, centers, anchors, align):
    """Her girdi ve aday rakam için geçici bir merkez. Etiket yok."""
    c = centers.reshape(-1, 2, 64)
    lo, hi = anchors.T
    width = hi - lo
    w = np.divide(slope[:, None] - lo, width,
                  out=np.full((len(slope), len(lo)), .5), where=width > 0)
    w = np.clip(w, 0, 1)[..., None]
    if align:
        c = shift(c, slope[:, None, None] - anchors)
    return (1-w) * c[..., 0, :] + w * c[..., 1, :]


def stress(x):
    """Üst ve alt ikişer satırı zıt yönlerde bir piksel taşı. İki yön de sınanır."""
    a = x.reshape(-1, 8, 8)
    b = a.copy()
    b[:, :2, :-1], b[:, :2, -1] = a[:, :2, 1:], 0
    b[:, -2:, 1:], b[:, -2:, 0] = a[:, -2:, :-1], 0
    c = a.copy()
    c[:, :2, 1:], c[:, :2, 0] = a[:, :2, :-1], 0
    c[:, -2:, :-1], c[:, -2:, -1] = a[:, -2:, 1:], 0
    return np.vstack((b, c)).reshape(-1, 64)


def prepare(seed):
    experts, banks, slopes, single = [], {}, [], []
    images, targets = [], []
    for t, (train, y, test, local) in enumerate(tasks("split", seed, 5, "digits")):
        key = seed * 87 + t
        ids = np.random.default_rng(key).permutation(len(train))[len(train)//4:]
        x, labels = train[ids], y[ids]
        experts.append(fit(x, labels, 2, key))
        groups = d20.partitions(x, labels, key)
        slope = d20.slant(x)
        slopes.extend(slope[i].mean() for i in groups["egim"])
        single.extend(slope[labels == j].mean() for j in (0, 1))
        for view, h in d20.views(x, experts[0]).items():
            banks.setdefault(view+"_tek", []).extend(class_centers(h, labels))
            if view in ("piksel", "iki_kanal"):
                for rule, parts in groups.items():
                    banks.setdefault(view+"_"+rule, []).extend(h[i].mean(0) for i in parts)
        images.append(test)
        targets.append(2*t + local)
    order = np.random.default_rng(200_000 + seed).permutation(sum(map(len, images)))
    centers = {k: np.array(v) for k, v in banks.items()}
    anchors = np.array(slopes).reshape(10, 2)
    assert np.all(anchors[:, 0] <= anchors[:, 1])
    return (experts, centers, anchors, np.asarray(single),
            np.concatenate(images)[order], np.concatenate(targets)[order])


def routes(x, first, banks, anchors, single):
    """Deneyde tüm kontroller aynı girdiyi kullanır. Bellek yöntem başınadır."""
    views = d20.views(x, first)
    for name, c in banks.items():
        h = views[name.rsplit("_", 1)[0]]
        yield name, nearest(h, c) // (len(c)//5), c.nbytes, len(c), c.shape[1], 0

    s = d20.slant(x)
    for name in ("hizali_tek", BLEND, ALIGNED):
        if name == "hizali_tek":
            center = shift(banks[BASE], s[:, None] - single)
            size = banks[BASE].nbytes + single.nbytes
            warps = 10
        else:
            center = synthesize(s, banks[PAIR], anchors, name == ALIGNED)
            size = banks[PAIR].nbytes + anchors.nbytes
            warps = 20 if name == ALIGNED else 0
        distance = np.linalg.norm(x[:, None, :] - center, axis=2)
        yield name, distance.argmin(1)//2, size, 10, 64, warps


def classify(x, chosen, experts):
    out = np.full(len(x), -1)
    for t, net in enumerate(experts):
        ix = chosen == t
        logits = hidden(x[ix], net) @ net[3] + net[4]
        out[ix] = 2*t + logits.argmax(1)
    assert np.all(out >= 0)
    return out


def evaluate(seed):
    experts, banks, anchors, single, image, target = prepare(seed)
    for case, x, truth in (("temiz", image, target),
                           ("yapay_egim", stress(image), np.tile(target, 2))):
        hits, cost = {}, {}
        for name, task, size, count, dim, warps in routes(x, experts[0], banks, anchors, single):
            digit = classify(x, task, experts)
            hits[name] = (task == truth//2, digit == truth)
            cost[name] = size, count, dim, warps
        for name, (ok, correct) in hits.items():
            assert not np.any(correct & ~ok)
            size, count, dim, warps = cost[name]
            row = dict(seed=seed, durum=case, yontem=name, n=len(x),
                       gorev_dogru=ok.sum(), rakam_dogru=correct.sum(),
                       gorev_yuzde=100*ok.mean(), rakam_yuzde=100*correct.mean(),
                       ozet_bayt=size, uzaklik_sayisi=count, boyut=dim,
                       kaydirma_sayisi=warps)
            for key, ref in (("piksel", BASE), ("dun", PAIR), ("karisim", BLEND)):
                a, b = hits[ref]
                row["gorev_fark_"+key+"_pp"] = 100*(ok.sum()-a.sum())/len(x)
                row["rakam_fark_"+key+"_pp"] = 100*(correct.sum()-b.sum())/len(x)
            row["dune_gore_duzelen"] = (ok & ~hits[PAIR][0]).sum()
            row["dune_gore_bozulan"] = (~ok & hits[PAIR][0]).sum()
            yield row


def check(df):
    # Yalnız sonuçların doğrulanması. Dünün CSV'si karar hesabına girmez.
    old = pd.read_csv(PREV / "results.csv")
    clean = df[df.durum == "temiz"].set_index(["seed", "yontem"])
    assert len(old) == 40 and len(df) == 110 and clean.index.is_unique
    for r in old.itertuples():
        a = clean.loc[(r.seed, r.temsil+"_"+r.gruplama)]
        assert (a.gorev_dogru, a.rakam_dogru, a.ozet_bayt) == (
            r.gorev_dogru, r.rakam_dogru, r.merkez_bayt)
    delta = clean.xs(ALIGNED, level="yontem")[["gorev_fark_dun_pp", "gorev_fark_karisim_pp"]]
    print("40 eski satır eşleşti. Hipotez desteği",
          bool(((delta.mean() > 0) & ((delta > 0).sum() >= 4)).all()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=HERE/"results.csv")
    args = p.parse_args()
    with threadpool_limits(limits=1):
        df = pd.DataFrame(row for seed in range(101, 106) for row in evaluate(seed))
    check(df)
    cols = ["gorev_yuzde", "rakam_yuzde", "gorev_fark_piksel_pp", "rakam_fark_piksel_pp"]
    print(df.groupby(["durum", "yontem"])[cols].agg(["mean", "std"]).round(3).to_string())
    df.to_csv(args.output, index=False, float_format="%.8f", lineterminator="\n")
