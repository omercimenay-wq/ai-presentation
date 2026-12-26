"""Kırılma profiliyle görev seçimi. Çalıştırma: python FPR_deney_v1_1.py

Python 3.12, numpy 2.3.5, scikit-learn 1.8.0 ile sınandı.
Gerekiyorsa: python -m pip install numpy==2.3.5 scikit-learn==1.8.0
Veri scikit-learn ile gelir. İnternet, GPU ve eğitilmiş ağ gerekmez.
CSV'deki bütün oranlar yüzde. k_i_j alanı gerçek oda i, seçilen oda j sayısıdır.
Oda numaraları 0...4 ve rakam çiftleri 01, 23, 45, 67, 89 sırasındadır.
"""
import csv
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

SEEDS = range(101, 106)
N_PROJ = 32
TASKS = np.arange(5)
SIGMA = 0.10
QUANTILE = 0.10
CASES = ("temiz", "gurultu", "yalniz_dolu")
METHODS = ("ham", "rastgele4", "ortalama", "FPR", "bolgesel16", "karisik16", "rastgele16")
METRICS = ("dogruluk", "makro_F1", "hata", "askida", "kabul_dogruluk")


def profile(images):
    """(n, yükseklik, genişlik) -> (n, 4). Her örnek tek başına işlenir."""
    u = np.abs(np.asarray(images, dtype=float))
    x = u.reshape(len(u), -1)
    active = x > 0
    count = active.sum(axis=1)
    denom = np.maximum(count, 1)

    # P1. İki sıkıştırma arasındaki ortalama fark. Sıfırların katkısı sıfır.
    r1 = (np.tanh(3 * x) - np.tanh(x)).sum(axis=1) / denom

    # P2. Satır sonunu sonraki satırın başına bağlama.
    # Sadece iki ucu da dolu yatay ve düşey komşuların RMS farkı.
    energy, pairs = np.zeros(len(x)), np.zeros(len(x))
    for a, b in [(u[:, :, 1:], u[:, :, :-1]), (u[:, 1:], u[:, :-1])]:
        valid = (a > 0) & (b > 0)
        energy += ((a - b) ** 2 * valid).sum(axis=(1, 2))
        pairs += valid.sum(axis=(1, 2))
    r2 = np.sqrt(energy / np.maximum(pairs, 1))

    # P3. En büyük ceil(n/5) bileşen bastırılınca kaybolan enerji payı.
    k = (count + 4) // 5
    sq = np.sort(x * x, axis=1)[:, ::-1]
    lost = (sq * (np.arange(x.shape[1]) < k[:, None])).sum(axis=1)
    total = sq.sum(axis=1)
    r3 = np.divide(lost, total, out=np.zeros_like(lost), where=total > 0)

    # P4. Dolu piksellerin kendi medyanlarından ortalama karesel sapması.
    med = np.ma.median(np.ma.array(x, mask=~active), axis=1).filled(0)
    r4 = (((x - med[:, None]) ** 2) * active).sum(axis=1) / denom
    return np.column_stack([r1, r2, r3, r4])


def split(digits, seed):
    """Depodaki Split Digits bölmesi. Aynı örneklerin kopyaları bölme sonrasında üretilir."""
    pool, test = train_test_split(
        np.arange(len(digits)), test_size=0.30, stratify=digits, random_state=seed
    )
    train, cal = [], []
    for t in TASKS:
        ids = pool[digits[pool] // 2 == t]
        ids = np.random.default_rng(seed * 87 + t).permutation(ids)
        cut = len(ids) // 4
        train.extend(ids[cut:])
        cal.extend(ids[:cut])
    assert len(np.unique(np.r_[train, cal, test])) == len(digits)
    return np.array(train), np.array(cal), test


def standardize(blocks):
    # Sadece eğitim bölümünün ortalaması ve standart sapması.
    mu, sd = blocks[0].mean(axis=0), blocks[0].std(axis=0)
    return [(x - mu) / np.where(sd > 0, sd, 1.0) for x in blocks]


def projections(raw, dim):
    # Her çizim tek başına denenir. Oy birleştirme veya en iyisini seçme yok.
    for j in range(N_PROJ):
        W = np.random.default_rng(7000 + j).normal(size=(64, dim)) / np.sqrt(dim)
        yield f"rastgele{dim}", j, standardize([x @ W for x in raw])


def regional(images):
    """Ek keşif deneyi. Sol üst, sağ üst, sol alt, sağ alt sırayla dörder tepki."""
    return np.column_stack([
        profile(images[:, i:i + 4, j:j + 4]) for i in (0, 4) for j in (0, 4)
    ])


def representations(images):
    raw = [x.reshape(len(x), -1) for x in images]
    yield "ham", 0, raw
    yield from projections(raw, 4)
    echoes = standardize([profile(x) for x in images])
    yield "ortalama", 0, [z.mean(axis=1, keepdims=True) for z in echoes]
    yield "FPR", 0, echoes
    # Ana dört yöntemden sonra eklenen keşif karşılaştırması.
    parts = [regional(x) for x in images]
    yield "bolgesel16", 0, standardize(parts)
    # Aynı 16 sayıyı koru. Her görüntünün dört bölgesinin yerini bağımsız karıştır.
    # Aynı karıştırma sırası üç test koşulunda da kullanılır.
    shuffled = []
    for i, z in enumerate(parts):
        rng = np.random.default_rng(8000 + min(i, 2))
        order = rng.permuted(np.tile(np.arange(4), (len(z), 1)), axis=1)
        blocks = z.reshape(-1, 4, 4)[np.arange(len(z))[:, None], order]
        shuffled.append(blocks.reshape(-1, 16))
    yield "karisik16", 0, standardize(shuffled)
    yield from projections(raw, 16)


def route(x, centers):
    """Test sırasında oda etiketi alınmaz. Marj küçükse ilk iki oda yakın."""
    d = np.linalg.norm(x[:, None, :] - centers[None, :, :], axis=2)
    first, second = np.sort(d, axis=1)[:, :2].T
    gap = (second - first) / np.maximum(first + second, 1e-15)
    return d.argmin(axis=1), gap


def score(truth, pred, gap, threshold):
    # Ana puanlar askıya alma öncesindeki TÜM örnekler üzerinden.
    hit, keep = pred == truth, gap > threshold
    cm = confusion_matrix(truth, pred, labels=TASKS)
    row = dict(
        n=len(truth), dogruluk=100 * hit.mean(),
        makro_F1=100 * f1_score(truth, pred, labels=TASKS, average="macro", zero_division=0),
        hata=100 * (~hit).mean(), askida=100 * (~keep).mean(),
        kabul_dogruluk=100 * hit[keep].mean() if keep.any() else np.nan,
        esik=threshold, kabul_n=int(keep.sum()), kabul_dogru_n=int(hit[keep].sum()),
    )
    row.update({f"k_{i}_{j}": cm[i, j] for i in TASKS for j in TASKS})
    return row


def run(images, digits, seed):
    tr, cal, te = split(digits, seed)
    clean = images[te]
    noise = np.random.default_rng(9000 + seed).normal(0, SIGMA, clean.shape)
    noisy = np.clip(clean + noise, 0, 1)
    # Aynı gürültü, fakat orijinal arka plan sıfır kalıyor.
    foreground = np.where(clean > 0, noisy, 0)
    blocks = [images[tr], images[cal], clean, noisy, foreground]
    for name, draw, features in representations(blocks):
        train, calibration, *tests = features
        centers = np.stack([train[digits[tr] // 2 == t].mean(axis=0) for t in TASKS])
        _, gaps = route(calibration, centers)
        threshold = np.quantile(gaps, QUANTILE)
        for case, z in zip(CASES, tests, strict=True):
            pred, gap = route(z, centers)
            yield dict(seed=seed, kosul=case, yontem=name, cekilis=draw,
                       **score(digits[te] // 2, pred, gap, threshold))


def report(rows):
    print("Tüm değerler %. Sütunlarda beş tohumun ortalaması ± örnek std.")
    print("Son üç satır her koşulda ek keşif deneyidir. İlk üç puan tüm testte hesaplandı.")
    print("Koşul          Yöntem      " + "".join(f"{m:>15}" for m in METRICS))
    for case in CASES:
        for method in METHODS:
            subset = [r for r in rows if r["kosul"] == case and r["yontem"] == method]
            # Önce aynı bölmedeki rastgele projeksiyonları, sonra tohumları ortala.
            values = np.array([
                np.mean([[r[m] for m in METRICS] for r in subset if r["seed"] == seed], axis=0)
                for seed in SEEDS
            ])
            line = [f"{v:.2f} ± {s:.2f}" for v, s in
                    zip(values.mean(axis=0), values.std(axis=0, ddof=1))]
            print(f"{case:<15}{method:<12}" + "".join(f"{item:>15}" for item in line))
        keys = [f"k_{i}_{j}" for i in TASKS for j in TASKS]
        cm = np.sum([[r[k] for k in keys] for r in rows
                     if r["kosul"] == case and r["yontem"] == "FPR"], axis=0).reshape(5, 5)
        print("FPR, satır gerçek oda / sütun seçilen oda (%):")
        print(np.round(100 * cm / cm.sum(axis=1, keepdims=True), 1))
    clean = {(r["seed"], r["yontem"]): r["dogruluk"] for r in rows
             if r["kosul"] == "temiz" and r["yontem"] in ("FPR", "ortalama")}
    diff = np.array([clean[s, "FPR"] - clean[s, "ortalama"] for s in SEEDS])
    print("Temiz FPR eksi ortalama (puan), tohum sırasıyla:", diff.round(2))
    print(f"Ortalama fark ± std: {diff.mean():.2f} ± {diff.std(ddof=1):.2f}")


def check_geometry(images):
    base = profile(images)
    assert np.all(profile(np.zeros((1, 8, 8))) == 0)
    for label, x in [
        ("12×12 sıfır dolgu", np.pad(images, ((0, 0), (2, 2), (2, 2)))),
        ("180 derece dönüş", images[:, ::-1, ::-1]),
    ]:
        other = profile(x)
        same = np.isclose(base, other, rtol=0, atol=1e-12).all(axis=1)
        print(f"{label}: {same.sum()}/{len(x)} imza aynı, en büyük fark {abs(base-other).max():.2e}")
        assert same.all()


if __name__ == "__main__":
    ds = load_digits()
    images = ds.images / 16.0
    rows = [row for seed in SEEDS for row in run(images, ds.target, seed)]
    report(rows)
    check_geometry(images)
    output = Path(__file__).resolve().with_name("FPR_sonuclar_v1_1.csv")
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("Ayrıntılı sonuçlar:", output.name)
