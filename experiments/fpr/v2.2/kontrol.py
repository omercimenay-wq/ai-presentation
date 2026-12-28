"""V2.2 karşılaştırmasını testten ayar seçmeden tekrarlar. Bkz. KONTROL.md."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits

BURADA = Path(__file__).resolve().parent
sys.path.insert(0, str(BURADA.parent / "v2.1"))
from karisim import SEEDS, cases, sources
from deney import single, bank

ADAY = {"FeCAM": [.03, .1, .3, 1, 3], "AltUzay": [4, 8, 12, 16, 24],
        "ReLU_Ridge": [.01, 1, 10, 100]}
KOLLAR = ["NCM", "Piksel", *ADAY, "RFF", "Alti", "Duzelt_RFF", "Duzelt_Piksel", "Duzelt_Alti"]
ALTI = ["Gradyan", "Fourier", "Gradyan → Fourier", "Kütle merkezine kaydır",
        "Merkezli kosinüs", "Kaydır → yön histogramı"]


def veri(kok, senaryo):
    """Her görev için (eğitim, sınıflar, doğrulama, test, kaynak)."""
    paket = []
    for x, y, n, g, s in sources(senaryo, kok):
        eg, dr = train_test_split(np.arange(n), test_size=.2, stratify=y[:n], random_state=310)
        ts = np.arange(n, len(y))
        assert len(np.unique(np.r_[eg, dr, ts])) == len(x) == len(eg)+len(dr)+len(ts)
        for j in np.unique(g):
            a, b, c = (ix[g[ix] == j] for ix in (eg, dr, ts))
            paket.append((x[a].reshape(-1, 64), y[a], x[b].reshape(-1, 64),
                          x[c].reshape(-1, 64), s))
    assert len(paket) == {"ana": 15, "aci5": 2, "ayni": 2, "olcek": 50}[senaryo]
    return paket


def kesit(paket, az, tohum):
    # Bu üreteç eğitim ve seçim tarafına test örneği vermez.
    for t, (x, c, v, _, _) in enumerate(paket):
        if az:
            ix = np.random.default_rng(tohum+23*t).permutation(len(x))[:20]
            x, c = x[ix], c[ix]
            v = v[np.random.default_rng(tohum+23*t+10000).permutation(len(v))[:5]]
        yield x, c, v


def duzelt(x):
    z = x.reshape(-1, 8, 8)
    z = z - np.minimum(z.min((1, 2), keepdims=True), 1)
    s = z.sum((1, 2)) + 1e-9
    dy, dx = [np.rint(3.5-(z.sum(i) @ np.arange(8))/s).astype(int) for i in (2, 1)]
    # Gönderilen fix ile aynı dairesel öteleme. Test bozulmasında ise sıfır dolgu var.
    i = (np.arange(8)[None, :] - dy[:, None]) % 8
    j = (np.arange(8)[None, :] - dx[:, None]) % 8
    a = z[np.arange(len(z))[:, None, None], i[:, :, None], j[:, None, :]].reshape(-1, 64)
    return 4 * (a / (np.linalg.norm(a, axis=1, keepdims=True)+1e-9))


def alti(x):
    # V2.1 ile aynı işlemler. Tüm bankayı her çağrıda hesaplamaya gerek yok.
    im = x.reshape(-1, 8, 8)
    merkez = single(im, 16)
    f = [single(im, j) for j in (4, 6, 24)] + [merkez, single(im, 31), single(merkez, 15)]
    return np.hstack([a.reshape(len(x), -1) for a in f])


def rassal(ad, tohum):
    rng = np.random.default_rng(tohum)
    if ad == "ReLU_Ridge":
        w = rng.normal(size=(64, 304))
        return lambda x: np.maximum(x @ w, 0)
    if ad == "RFF":
        w = rng.normal(0, np.sqrt(.2), (64, 152))
        return lambda x: np.hstack((np.cos(x @ w), np.sin(x @ w)))
    return lambda x: x


def siniflandir(ad, akim, tohum, p=None, az=False, *, son=None):
    """son verilirse son model, aksi halde görevlerin geliş anındaki ortalama doğrulama puanı."""
    dogrula = son is None
    f = rassal(ad, tohum)
    merkez, sahip, matris, puan = [], [], [], []
    d = None
    n = 0
    for t, (x, c, v) in enumerate(akim):
        h = f(x)
        if ad == "AltUzay":
            matris.append(np.linalg.svd(h, full_matrices=False)[2][:p])

            def tahmin(a):
                return np.argmax([((a @ u.T)**2).sum(1) for u in matris], axis=0)
        else:
            if d is None:
                d = np.zeros((h.shape[1], h.shape[1]))
            if ad == "ReLU_Ridge":
                d += h.T @ h
            for q in np.unique(c):
                g = h[c == q]
                sahip.append(t)
                if ad == "FeCAM":
                    g = np.sqrt(np.maximum(g, 0))
                    m = g.mean(0)
                    cov = np.cov(g.T, bias=True)
                    eye = np.eye(len(cov))
                    off = np.abs(cov[eye == 0]).mean()
                    cov += p * np.trace(cov)/len(cov)*eye + p*off*(1-eye)
                    s = np.sqrt(np.diag(cov))
                    matris.append(np.linalg.inv(cov/s[:, None]/s[None, :] + 1e-6*eye))
                    merkez.append(m/(np.linalg.norm(m)+1e-9))
                elif ad == "ReLU_Ridge":
                    merkez.append(g.sum(0))
                else:
                    m = g.mean(0)
                    merkez.append(m)
                    if ad != "NCM":
                        d += (g-m).T @ (g-m)
                        n += len(g)
            if not dogrula and t+1 < son:
                continue
            m, k = np.array(merkez), np.array(sahip)
            if ad == "FeCAM":
                def tahmin(a):
                    z = np.sqrt(np.maximum(a, 0))
                    z = z / (np.linalg.norm(z, axis=1, keepdims=True)+1e-9)
                    dist = [(((z-u) @ b)*(z-u)).sum(1) for u, b in zip(m, matris)]
                    return k[np.argmin(dist, axis=0)]
            else:
                if ad == "ReLU_Ridge":
                    w = np.linalg.solve(d+p*np.eye(len(d)), m.T)
                    b = 0.
                elif ad == "NCM":
                    w = m.T
                    b = .5*(m*m).sum(1)
                else:
                    cov = d/n
                    cov += 1e-3*np.trace(cov)/len(d)*np.eye(len(d))
                    if az:
                        cov = .9*cov + .1*np.trace(cov)/len(d)*np.eye(len(d))
                    w = np.linalg.solve(cov, m.T)
                    b = .5*(m*w.T).sum(1)
                def tahmin(a):
                    return k[(f(a) @ w-b).argmax(1)]
        if dogrula:
            puan.append(np.mean(tahmin(v) == t))
    return 100*np.mean(puan) if dogrula else tahmin


def ayarla(paket, az, kayit):
    secilen = {}
    for ad, grid in ADAY.items():
        skor = []
        for p in grid:
            deger = [siniflandir(ad, kesit(paket, az, q), q, p, az) for q in SEEDS]
            skor.append(np.mean(deger))
        secilen[ad] = grid[int(np.argmax(skor))]
        for p, a in zip(grid, skor):
            kayit.append(["az20" if az else "ana", ad, p, f"{a:.6f}", int(p == secilen[ad])])
    return secilen


def sinama(paket, senaryo, ayar, kayit, ayrinti):
    az = senaryo == 'az20'
    test = [r[3].reshape(-1, 8, 8) for r in paket]
    kaynak = np.array([r[4] for r in paket])
    gercek = np.repeat(np.arange(len(paket)), list(map(len, test)))
    for q in SEEDS:
        modeller = {}
        for ad in KOLLAR:
            ham = ad.removeprefix("Duzelt_")
            def donustur(a):
                a = duzelt(a) if ad.startswith("Duzelt_") else a
                return alti(a) if ham == "Alti" else a
            egitim = ((donustur(x), c, None) for x, c, _ in kesit(paket, az, q))
            modeller[ad] = siniflandir(ham, egitim, q, ayar.get(ad), az, son=len(paket))
        kosullar = [('temiz', test), *cases(test, 'bozuk', q)] if senaryo == 'ana' else [(senaryo, test)]
        for kosul, gruplar in kosullar:
            x = np.concatenate(gruplar).reshape(-1, 64)
            duz = duzelt(x)
            girdiler = {"Alti": alti(x), "Duzelt_Alti": alti(duz)}
            for ad, model in modeller.items():
                a = girdiler.get(ad, duz if ad.startswith("Duzelt_") else x)
                tahmin = model(a)
                if not (np.isfinite(a).all() and tahmin.shape == gercek.shape):
                    raise ValueError(f"Geçersiz girdi veya tahmin: {ad}, {kosul}")
                n = np.bincount(gercek)
                isabet = np.bincount(gercek[tahmin == gercek], minlength=len(n))
                dogru = 100*np.mean(isabet/n)
                if kosul == 'ayni':
                    assert np.isclose(dogru, 50.)
                oran = 100*np.mean(kaynak[tahmin] == kaynak[gercek])
                kayit.append([kosul, ad, q, f"{dogru:.8f}", f"{oran:.8f}" if len(n)==15 else ''])
                for i, (ok, toplam) in enumerate(zip(isabet, n), 1):
                    ayrinti.append([kosul, ad, q, i, ok, toplam])
        print(senaryo, q, flush=True)


def yaz(yol, baslik, satirlar):
    with yol.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(baslik.split())
        w.writerows(satirlar)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--veri", type=Path, default=Path("veri"))
    ap.add_argument("--cikti", type=Path, default=Path("yerel_sonuc"))
    args = ap.parse_args()
    args.cikti.mkdir(parents=True, exist_ok=True)
    a = veri(args.veri, "ana")
    x = a[0][0][:8]
    k, b = bank(x.reshape(-1, 8, 8))
    np.testing.assert_allclose(alti(x), np.hstack([b[k.index(s)] for s in ALTI]))
    arama, olcum, detay = [], [], []
    tam = ayarla(a, False, arama)
    az = ayarla(a, True, arama)
    print("Doğrulamadan seçilen ayarlar", tam, az, flush=True)
    yaz(args.cikti/"ayar.csv", "senaryo kol ayar dogrulama_yuzde secildi", arama)
    sinama(a, "ana", tam, olcum, detay)
    sinama(a, "az20", az, olcum, detay)
    for s in ("aci5", "ayni", "olcek"):
        sinama(veri(args.veri, s), s, tam, olcum, detay)
    yaz(args.cikti/"tohum.csv", "senaryo kol tohum gorev_makro kaynak_mikro", olcum)
    yaz(args.cikti/"gorev.csv", "senaryo kol tohum gorev isabet toplam", detay)


if __name__ == "__main__":
    with threadpool_limits(2):
        main()
