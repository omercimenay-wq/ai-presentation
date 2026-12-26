"""Kırılma profiliyle görev yönlendirme, v2. Tek başına çalışır.

Python 3.12 ile: python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
Çalıştırma: python FPR_deney_v1_2.py
İsteğe bağlı v1.1 doğrulaması: python FPR_deney_v1_2.py --v1 ../v1.1/FPR_sonuclar_v1_1.csv
İsteğe bağlı süre ölçümü: python FPR_deney_v1_2.py --sure

CSV'deki doğruluk, F1, hata, askı ve devir yüzdedir. *_pp farkları yüzde puandır.
k_i_j, gerçek oda i iken seçilen oda j sayısıdır. Oda numaraları sıfırdan başlar.
tek_P satırlarında oran_i = ortalama kendi uzaklığı / ortalama en yakın rakip
uzaklığı (gerçek oda i için). rho_P sütunları eğitim bölümünün Spearman değerleri.
'haric' satırlarında ilgili işleci tüm bölgelerden de çıkartırız.
iki_kademe için askida son kararsızlık, devir ise ilk elekteki kararsızlıktır.
Doku deneyinde yalnızca üç oda vardır. Uygulanmayan alanlar boştur.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from scipy.ndimage import label
from scipy.stats import rankdata
from sklearn.datasets import load_digits
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits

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


# Yukarıdaki fonksiyonlar, sabitler ve yedi referans yöntem v1 ile aynıdır.
P = [f"P{j}" for j in range(1, 8)]
V2 = ("FPR_yeni", "bolgesel_yeni", "FPR_saglam", "FPR_yeni_saglam", "iki_kademe")
REF = {m: "FPR" for m in V2}
REF["bolgesel_yeni"] = "bolgesel16"
SUMMARY = METHODS + ("rastgele7", "rastgele28") + V2


def extra(images):
    """P5 ile P7 arasındaki tepkiler. Hiçbirinin öğrenilen parametresi yok."""
    x = np.abs(images)
    energy = (x * x).sum(axis=(1, 2))
    safe = np.where(energy > 0, energy, 1.0)

    # P5. Her adımda kütlenin yarısı kalır, dört komşuya 1/8'er gider.
    # Her tur bir hücrelik pay eklemek, kenardan taşan enerjiyi de sayar.
    u = x
    for _ in range(3):
        pad = np.pad(u, ((0, 0), (2, 2), (2, 2)))
        u = 0.5 * pad[:, 1:-1, 1:-1] + 0.125 * (
            pad[:, 2:, 1:-1] + pad[:, :-2, 1:-1]
            + pad[:, 1:-1, 2:] + pad[:, 1:-1, :-2]
        )
    p5 = (u * u).sum(axis=(1, 2)) / safe

    # P6. Yarı tepe eşiğini geçen parlak alanın ne kadarı tek parça?
    # label yalnızca yatay/düşey bağlantıyı sayar, sınıf bilgisi kullanmaz.
    bright = (x > 0) & (x >= 0.5 * x.max(axis=(1, 2), keepdims=True))
    p6 = np.zeros(len(x))
    for i, mask in enumerate(bright):
        groups, n = label(mask)
        if n:
            sizes = np.bincount(groups.ravel())[1:]
            p6[i] = sizes.max() / sizes.sum()

    # P7. Düşey enerji merkezi. Üst -1, alt +1. Dönüşte işaret değişir.
    axis = np.linspace(-1, 1, x.shape[1])[None, :, None]
    p7 = (axis * x * x).sum(axis=(1, 2)) / safe
    return np.column_stack([p5, p6, p7])


def full_profile(x):
    return np.column_stack((profile(x), extra(x)))


def local_profile(x):
    return np.column_stack([
        full_profile(x[:, i:i + 4, j:j + 4]) for i in (0, 4) for j in (0, 4)
    ])


def digits_data(seed, ds):
    """v1 ile aynı görev etiketleri, sıralama ve üç ayrık bölüm."""
    tr, cal, te = split(ds.target, seed)
    x = ds.images / 16.0
    return x[tr], ds.target[tr] // 2, x[cal], x[te], ds.target[te] // 2


def textures(seed):
    """Üç dengeli görev. 8 pikselde 1, 2, 3 çevrim. Yön ve faz rastgele."""
    rng = np.random.default_rng(25000 + seed)
    row, col = np.indices((8, 8))

    def sample(per_room):
        y = rng.permutation(np.repeat(np.arange(3), per_room))
        shape = (len(y), 1, 1)
        coord = np.where(rng.integers(2, size=shape), row, col)
        phase = rng.uniform(0, 2 * np.pi, size=shape)
        angle = (y[:, None, None] + 1) * (2 * np.pi / 8) * coord + phase
        x = 0.35 + 0.55 * np.cos(angle) + rng.normal(0, 0.035, size=angle.shape)
        return np.clip(x, 0, 1), y

    train, y = sample(200)
    cal, _ = sample(60)
    test, truth = sample(120)
    return train, y, cal, test, truth


def conditions(x, seed):
    # Gürültü üç çalışma koşulunda ve tüm yöntemlerde eşleştirilir.
    noise = np.random.default_rng(9000 + seed).normal(0, SIGMA, x.shape)
    noisy = np.clip(x + noise, 0, 1)
    return [x, noisy, np.where(x > 0, noisy, 0)]


def centers_for(x, y):
    return np.stack([x[y == t].mean(axis=0) for t in np.unique(y)])


def cut(cal, centers):
    return np.quantile(route(cal, centers)[1], QUANTILE)


def pass_on(images, first, gap, threshold, raw_centers):
    """Son karar için yalnızca belirsiz görüntülere ham uzaklık hesapla."""
    sent = gap <= threshold
    final = first.copy()
    if sent.any():
        x = images[sent].reshape(sent.sum(), -1)
        final[sent] = route(x, raw_centers)[0]
    return final, sent


def score(truth, pred, keep, n_rooms):
    hit = pred == truth
    rooms = np.arange(n_rooms)
    cm = confusion_matrix(truth, pred, labels=rooms)
    out = dict(
        n=len(truth), dogruluk=100 * hit.mean(),
        makro_F1=100 * f1_score(truth, pred, labels=rooms, average="macro", zero_division=0),
        hata=100 * (~hit).mean(), askida=100 * (~keep).mean(),
        kabul_dogruluk=100 * hit[keep].mean() if keep.any() else np.nan,
        kabul_n=int(keep.sum()), kabul_dogru_n=int(hit[keep].sum()),
    )
    out.update({f"k_{i}_{j}": cm[i, j] for i in rooms for j in rooms})
    return out


def single_probe_stats(values, centers, truth, corr_row):
    # Sadece teşhis. Gerçek test odası karar ve eşik belirlendikten sonra kullanılır.
    d = abs(values - centers[:, 0])
    ix = np.arange(len(truth))
    own = d[ix, truth].copy()
    d[ix, truth] = np.inf
    other = d.min(axis=1)
    result = {f"rho_{name}": r for name, r in zip(P, corr_row)}
    for j in range(len(centers)):
        mask = truth == j
        inner, rival = own[mask].mean(), other[mask].mean()
        result[f"oran_{j}"] = inner / rival if rival else np.nan
    return result


def run(regime, seed, data):
    train, y, cal, test, truth = data
    raw_centers = centers_for(train.reshape(len(train), -1), y)
    tests = conditions(test, seed)
    blocks = [train, cal, *tests]
    # Bir temiz ve bir gürültülü kalibrasyon kopyası. Test gürültüsünden bağımsız.
    rng = np.random.default_rng(17000 + seed)
    noisy_cal = np.clip(cal + rng.normal(0, SIGMA, cal.shape), 0, 1)
    full = standardize([full_profile(x) for x in [*blocks, noisy_cal]])
    global7, cal7_noise = full[:-1], full[-1]
    local28 = standardize([local_profile(x) for x in blocks])
    # Bağlı sıralar ortalama sıra alır. Sadece eğitim örnekleri kullanılır.
    rho = np.corrcoef(rankdata(global7[0], axis=0), rowvar=False)
    rows, saved = [], {}

    def evaluate(name, features, draw=0, mixed=None, probe=None, cascade=False):
        fit_x, check, *queries = features
        centers = centers_for(fit_x, y)
        calibration = check if mixed is None else np.vstack((check, mixed))
        threshold = cut(calibration, centers)
        for case, z, original in zip(CASES, queries, tests, strict=True):
            pred, gap = route(z, centers)
            keep = gap > threshold
            info = {}
            if cascade:
                final, sent = pass_on(original, pred, gap, threshold, raw_centers)
                # Ham karşılaştırma ayrı raporlanır. Kapı, onun tüm kararlarını görmez.
                info = dict(
                    devir=100 * sent.mean(), devir_n=sent.sum(),
                    ilk_kabul_dogruluk=100 * (pred[keep] == truth[keep]).mean()
                    if keep.any() else np.nan,
                    duzelen_n=np.sum((pred != truth) & (final == truth)),
                    bozulan_n=np.sum((pred == truth) & (final != truth)),
                )
                pred, keep = final, np.ones(len(final), dtype=bool)
            row = dict(rejim=regime, seed=seed, kosul=case, yontem=name, cekilis=draw,
                       boyut=fit_x.shape[1], esik=threshold, **info)
            row.update(score(truth, pred, keep, len(centers)))
            if probe is not None:
                row.update(single_probe_stats(z, centers, truth, rho[probe]))
            if name in REF:
                ref = REF[name]
                row["referans"] = ref
                for metric in METRICS:
                    row[metric + "_fark_pp"] = row[metric] - saved[ref, case][metric]
            if cascade:
                # Eşit devir bütçesinde girdileri rastgele seçmenin beklenen doğruluğu.
                a = saved["FPR_yeni", case]["dogruluk"]
                b = saved["ham", case]["dogruluk"]
                row["rastgele_devir_beklenen"] = a + sent.mean() * (b - a)
                row["devir_secim_farki_pp"] = row["dogruluk"] - row["rastgele_devir_beklenen"]
            rows.append(row)
            saved[name, case] = row

    # Önce v1'in yedi yöntemi ve 32'şer rastgele matris.
    for name, draw, features in representations(blocks):
        evaluate(name, features, draw)
    raw = [x.reshape(len(x), -1) for x in blocks]
    for dim in (7, 28):
        for name, draw, features in projections(raw, dim):
            evaluate(name, features, draw)

    for j, name in enumerate(P):
        evaluate("tek_" + name, [x[:, j:j+1] for x in global7], probe=j)
        if j < 4:
            evaluate("v1_haric_" + name, [np.delete(x[:, :4], j, axis=1) for x in global7])
        evaluate("yeni_haric_" + name, [np.delete(x, j, axis=1) for x in global7])
        evaluate("bolge_haric_" + name, [x[:, np.arange(28) % 7 != j] for x in local28])

    evaluate("FPR_yeni", global7)
    evaluate("bolgesel_yeni", local28)
    evaluate("FPR_saglam", [x[:, :4] for x in global7], mixed=cal7_noise[:, :4])
    evaluate("FPR_yeni_saglam", global7, mixed=cal7_noise)
    evaluate("iki_kademe", global7, mixed=cal7_noise, cascade=True)
    return rows


def check_v1(rows, file):
    """V1.1 CSV'si verilirse her çekilişi, eşiği ve karışma hücresini kontrol et."""
    old = [r for r in rows if r["rejim"] == "digits" and r["yontem"] in METHODS]
    with file.open(encoding="utf-8", newline="") as f:
        ref = list(csv.DictReader(f))
    if len(old) != len(ref) or len(old) != 1035:
        raise ValueError("v1.1 kayıt sayısı farklı")
    for i, (a, b) in enumerate(zip(old, ref), 2):
        for key, value in b.items():
            if str(a[key]) == value:
                continue
            if key in ("kosul", "yontem") or not np.isclose(
                float(a[key]), float(value), rtol=0, atol=1e-12, equal_nan=True
            ):
                raise ValueError(f"v1 satır {i}, {key} farklı")
    print("v1 doğrulandı. 1.035 kaydın tüm alanları eşleşti.")


def report(rows, regime, n_rooms):
    # Çekilişler aynı bölme içinde, bölmeler ise eşit ağırlıkla ortalanır.
    groups = defaultdict(list)
    for r in rows:
        if r["rejim"] == regime:
            groups[r["kosul"], r["yontem"], r["seed"]].append(r)

    def vector(name, key="dogruluk", case="temiz"):
        return np.array([np.mean([r[key] for r in groups[case, name, s]]) for s in SEEDS])

    print(f"\n{regime.upper()} | Tekil ayrım ve katkı, temiz test")
    print("Oranlar oda sırasıyla kendi / en yakın rakip. Küçük değer daha iyi.")
    print("Katkı = tam doğruluk - yoklama çıkarıldığındaki doğruluk (puan).")
    print("     Tek %    v1      7D     28D   | Oda oranları")
    for j, name in enumerate(P):
        one = "tek_" + name
        ratio = [vector(one, f"oran_{t}").mean() for t in range(n_rooms)]
        old = (vector("FPR") - vector("v1_haric_" + name)).mean() if j < 4 else None
        delta = (vector("FPR_yeni") - vector("yeni_haric_" + name)).mean()
        local = (vector("bolgesel_yeni") - vector("bolge_haric_" + name)).mean()
        old_str = f"{old:+6.2f}" if old is not None else "     —"
        print(f"{name} {vector(one).mean():7.2f}  {old_str} {delta:+7.2f} {local:+7.2f}  |",
              np.round(ratio, 2))
    print("Eğitimde Spearman sıra korelasyonu. Beş matrisin ortalaması.")
    print("    " + "".join(f"{p:>7}" for p in P))
    for p in P:
        vals = [vector("tek_" + p, "rho_" + q).mean() for q in P]
        print(f"{p:4}" + "".join(f"{v:7.2f}" for v in vals))

    for case in CASES:
        print(f"\n{regime} / {case} | Ortalama ± örnek std (%), eşleştirilmiş fark (puan)")
        print(f"{'Yöntem':<18}" + "".join(f"{m:>16}" for m in METRICS) + "  Fark / referans")
        for method in SUMMARY:
            vals = [vector(method, m, case) for m in METRICS]
            items = [f"{v.mean():.2f} ± {v.std(ddof=1):.2f}" for v in vals]
            ref = REF.get(method)
            diff = vals[0] - vector(ref, case=case) if ref else None
            note = f"{diff.mean():+.2f} / {ref}" if ref else ""
            print(f"{method:<18}" + "".join(f"{s:>16}" for s in items) + "  " + note)
        sent = vector("iki_kademe", "devir", case)
        benefit = vector("iki_kademe", "devir_secim_farki_pp", case)
        print(f"İlk kademede kalan %{100-sent.mean():.2f}, ham devir %{sent.mean():.2f}, "
              f"rastgele devre göre {benefit.mean():+.2f} puan")


def write_csv(rows, path):
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check_rotation(images):
    normal = full_profile(images)
    turned = full_profile(images[:, ::-1, ::-1])
    same = np.isclose(normal, turned, rtol=0, atol=1e-12)
    assert same[:, :6].all()
    assert np.allclose(normal[:, 6], -turned[:, 6], atol=1e-12, rtol=0)
    print("180 derece dönüşte değişen tepki sayıları (P1–P7):", (~same).sum(axis=0))


def benchmark(ds, rows):
    """Girdi dizisinden karara. Kalibrasyon, veri üretimi ve puanlama süre dışı."""
    times = defaultdict(list)
    for seed in SEEDS:
        train, y, cal, test, truth = digits_data(seed, ds)
        raw = centers_for(train.reshape(len(train), -1), y)
        prof = full_profile(train)
        mu, sd = prof.mean(axis=0), prof.std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        bank = centers_for((prof - mu) / sd, y)
        noise = np.random.default_rng(17000 + seed).normal(0, SIGMA, cal.shape)
        mixed = np.vstack((cal, np.clip(cal + noise, 0, 1)))
        threshold = cut((full_profile(mixed) - mu) / sd, bank)

        def pixels(x):
            return route(x.reshape(len(x), -1), raw)[0]

        def gate(x):
            pred, gap = route((full_profile(x) - mu) / sd, bank)
            return pass_on(x, pred, gap, threshold, raw)[0]

        for case, x in zip(CASES, conditions(test, seed), strict=True):
            for name, fn in (("ham", pixels), ("iki_kademe", gate)):
                pred = fn(x)  # ısınma, ayrıca ölçülen yolun sonucunu doğrula
                ref = next(r for r in rows if r["rejim"] == "digits" and r["seed"] == seed
                           and r["kosul"] == case and r["yontem"] == name)
                assert np.isclose(100 * np.mean(pred == truth), ref["dogruluk"])
                for _ in range(7):
                    start = perf_counter_ns()
                    fn(x)
                    times[case, name].append((perf_counter_ns() - start) / 1e6)
    print("\n540 görüntü için milisaniye, 5 × 7 çalıştırmanın medyanı")
    for (case, name), values in times.items():
        print(case, name, f"{np.median(values):.3f}")


def main():
    parser = argparse.ArgumentParser(description="FPR v1.2. Test örnekleri eşik belirlemez.")
    parser.add_argument("--v1", type=Path, help="İsteğe bağlı eski CSV ile karşılaştır")
    parser.add_argument("--sure", action="store_true", help="Ham yol ve iki kademeyi zamanla")
    args = parser.parse_args()
    ds = load_digits()
    rows = []
    for regime, n_rooms in (("digits", 5), ("doku", 3)):
        for seed in SEEDS:
            data = digits_data(seed, ds) if regime == "digits" else textures(seed)
            rows.extend(run(regime, seed, data))
        report(rows, regime, n_rooms)
    if args.v1:
        check_v1(rows, args.v1)
    check_rotation(ds.images / 16.0)
    if args.sure:
        benchmark(ds, rows)
    path = Path(__file__).resolve().with_name("FPR_sonuclar_v1_2.csv")
    write_csv(rows, path)
    print(len(rows), "kayıt yazıldı.", path.name)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
