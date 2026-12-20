"""Altı kamu veri kümesini edin ve 8×8 ortak haritaya çevir.

Ölçüm dosyalarına ham veri veya kişi kimliği yazmaz. İndirilen arşivler yalnızca
yerel önbellekte kalır. Hiçbir arşiv çalıştırılmaz ve diske açılmaz.
"""
import csv
import gzip
import hashlib
import io
import time
import wave
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from scipy.signal import resample_poly

NAMES = ("Fashion", "FSDD", "HAR", "KMNIST", "ESC10", "WISDM")
SIZES = (240, 80, 80)
ARCHIVES = {
    "har.zip": "https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip",
    "wisdm.zip": "https://archive.ics.uci.edu/static/public/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset.zip",
    "fsdd.zip": "https://codeload.github.com/Jakobovski/free-spoken-digit-dataset/zip/26eb9aaf76e81b692f806f9140c2d2777410d7a1",
    "esc.zip": "https://codeload.github.com/karolpiczak/ESC-50/zip/33c8ce9eb2cf0b1c2f8bcf322eb349b6be34dbb6",
}
for tag, base in [
    ("fashion", "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"),
    ("kmnist", "https://codh.rois.ac.jp/kmnist/dataset/kmnist/"),
]:
    for prefix in ("train", "t10k"):
        for part in ("images-idx3", "labels-idx1"):
            filename = f"{prefix}-{part}-ubyte.gz"
            ARCHIVES[tag + "-" + filename] = base + filename


def check(path, name):
    # GitHub arşiv kökü ve sıkıştırması değişebilir. Ses içeriğini denetle.
    hashes = Path(__file__).with_name("sha256.txt").read_text().splitlines()
    expected = {line.split()[1]: line.split()[0] for line in hashes}
    h = hashlib.sha256()
    if name in ("fsdd.zip", "esc.zip"):
        with ZipFile(path) as z:
            for key in sorted(z.namelist()):
                leaf = key.partition("/")[2]
                if leaf.endswith((".wav", "esc50.csv")):
                    h.update(leaf.encode() + b"\0" + hashlib.sha256(z.read(key)).digest())
    else:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(2**20), b""):
                h.update(chunk)
    if h.hexdigest() != expected[name]:
        raise ValueError(f"Veri doğrulanamadı: {name}. Arşiv sürümünü kontrol edin.")


def obtain(root, offline=False):
    root.mkdir(exist_ok=True, parents=True)
    for name, url in ARCHIVES.items():
        p = root / name
        if p.is_file():
            check(p, name)
            continue
        if offline:
            raise FileNotFoundError(p)
        tmp = p.with_suffix(p.suffix + ".part")
        print("İndiriliyor", name, flush=True)
        for attempt in range(3):
            try:
                with urlopen(url, timeout=120) as resp, tmp.open("wb") as f:
                    for block in iter(lambda: resp.read(2**20), b""):
                        f.write(block)
                check(tmp, name)
                tmp.replace(p)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)


def images(root, tag):
    # 28→8 alan ortalaması. Eğitim örnekleri ayrıca 2'ye bölünür.
    left = np.arange(8)[:, None] * 3.5
    x = np.arange(28)[None, :]
    weights = np.maximum(0, np.minimum(left + 3.5, x + 1) - np.maximum(left, x)) / 3.5
    arrays, labels, folds = [], [], []
    for split in ("train", "t10k"):
        def idx(part, skip):
            with gzip.open(root / f"{tag}-{split}-{part}-ubyte.gz") as f:
                return np.frombuffer(f.read(), np.uint8, offset=skip)
        y = idx("labels-idx1", 8)
        pixels = idx("images-idx3", 16).reshape(len(y), 28, 28)
        arrays.append(weights @ pixels @ weights.T)
        labels.append(y)
        folds.extend([split] * len(y))
    return np.concatenate(arrays), np.concatenate(labels), np.array(folds)


def spectrum(signals):
    """Tek boyutlu seri → sekiz frekans bandı × sekiz zaman noktası."""
    length = signals.shape[1]
    # Pencere serinin yaklaşık %40'ı, 16'nın en yakın katı.
    width = 16 * max(1, round(0.4 * length / 16))
    starts = np.rint(np.linspace(0, length - width, 8)).astype(int)
    windows = signals[:, starts[:, None] + np.arange(width)]
    windows = (windows - windows.mean(axis=2, keepdims=True)) * np.hanning(width)
    power = abs(np.fft.rfft(windows, axis=2)[:, :, 1:]) ** 2
    return np.sqrt(power.reshape(len(signals), 8, 8, -1).mean(axis=3)).transpose(0, 2, 1)


def audio_block(data):
    with wave.open(io.BytesIO(data), "rb") as f:
        assert f.getnchannels() == 1 and f.getsampwidth() == 2
        rate = f.getframerate()
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
    if rate != 8000:
        x = resample_poly(x, 8000, rate)
    # Her iki ses kaynağında en enerjik 128 ms. Süre ve dolgu öznitelik olmaz.
    assert len(x) >= 1024
    energy = np.r_[0., np.cumsum(x * x)]
    start = np.argmax(energy[1024:] - energy[:-1024])
    return x[start:start + 1024]


def audio(root, esc):
    samples, labels, groups = [], [], []
    with ZipFile(root / ("esc.zip" if esc else "fsdd.zip")) as z:
        if esc:
            meta = next(k for k in z.namelist() if k.endswith("/meta/esc50.csv"))
            rows = csv.DictReader(io.StringIO(z.read(meta).decode()))
            source_fold = {}
            for row in rows:
                if row["esc10"] != "True":
                    continue
                fold = int(row["fold"])
                assert source_fold.setdefault(row["src_file"], fold) == fold
                member = meta.split("/")[0] + "/audio/" + row["filename"]
                samples.append(audio_block(z.read(member)))
                labels.append(int(row["target"]))
                groups.append(fold)
        else:
            for k in sorted(z.namelist()):
                if k.endswith(".wav") and "/recordings/" in k:
                    digit, speaker, _ = Path(k).stem.split("_")
                    samples.append(audio_block(z.read(k)))
                    labels.append(int(digit))
                    groups.append(speaker)
    maps = np.concatenate([spectrum(batch) for batch in np.array_split(np.array(samples), 10)])
    return maps, np.asarray(labels), np.asarray(groups)


def inside(root, path, member):
    with ZipFile(root / path) as z:
        return ZipFile(io.BytesIO(z.read(member)))


def har(root):
    # Toplam ivme büyüklüğü. Ortak üç hareket, iki saniye ve 20 Hz.
    samples, labels, groups = [], [], []
    with inside(root, "har.zip", "UCI HAR Dataset.zip") as z:
        for split in ("train", "test"):
            base = f"UCI HAR Dataset/{split}/"

            def read(name):
                with z.open(f"{base}{name}_{split}.txt") as f:
                    return np.loadtxt(f)
            y = read("y").astype(int)
            mask = np.isin(y, [1, 4, 5])
            people = read("subject").astype(int)[mask]
            xyz = np.stack([read("Inertial Signals/total_acc_" + ax)[mask, 14:114]
                            for ax in "xyz"], axis=2)
            samples.append(resample_poly(np.linalg.norm(xyz, axis=2), 2, 5, axis=1,
                                         padtype="line"))
            labels.extend(np.searchsorted([1, 4, 5], y[mask]))
            groups.extend([f"{split}_{p}" for p in people])
    return spectrum(np.concatenate(samples)), np.array(labels), np.array(groups)


def wisdm(root):
    samples, labels, groups = [], [], []
    with inside(root, "wisdm.zip", "wisdm-dataset.zip") as z:
        for k in sorted(z.namelist()):
            if not k.startswith("wisdm-dataset/raw/phone/accel/") or not k.endswith(".txt"):
                continue
            by_action = {b"A": [], b"D": [], b"E": []}
            for line in z.read(k).splitlines():
                fields = line.strip().rstrip(b";").split(b",")
                if len(fields) == 6 and fields[1] in by_action:
                    by_action[fields[1]].append(fields[2:])
            for j, records in enumerate(by_action.values()):
                if not records:
                    continue
                a = np.array(records, float)
                # Zaman kesintisini veya kayıt sınırını geçen örnekleri çizme.
                dt = np.diff(a[:, 0]) * 1e-9
                cuts = np.flatnonzero((dt <= 0) | (dt > 0.15)) + 1
                for block in np.split(a, cuts):
                    t = (block[:, 0] - block[0, 0]) * 1e-9
                    n = int((t[-1] + .05) // 2)
                    if n:
                        grid = np.arange(n * 40) / 20
                        x = np.interp(grid, t, np.linalg.norm(block[:, 1:], axis=1))
                        samples.extend(x.reshape(n, 40))
                        labels.extend([j] * n)
                        groups.extend([Path(k).stem] * n)
    return spectrum(np.asarray(samples)), np.array(labels), np.array(groups)


def load_all(root, offline):
    obtain(root, offline)
    sources = (images(root, "fashion"), audio(root, False), har(root),
               images(root, "kmnist"), audio(root, True), wisdm(root))
    for name, (x, y, group) in zip(NAMES, sources):
        assert x.shape == (len(y), 8, 8) and len(group) == len(y)
        x /= np.maximum(x.max(axis=(1, 2), keepdims=True), 1e-15)
        assert np.isfinite(x).all()
        print(name, "aday sayısı", len(y), flush=True)
    return sources


def partition(source, slot, seed):
    """Sınıf dengeli 240/80/80. Kaynak kimliği yalnızca veri hazırlamada."""
    x, y, group = source
    rng = np.random.default_rng(seed * 100 + slot)
    unique = np.unique(group)
    if slot in (0, 3):
        pool = np.flatnonzero(group == "train")
        # Resmî eğitim kümesinin sınıf başına dörtte biri kalibrasyona.
        ids = [rng.permutation(pool[y[pool] == c]) for c in np.unique(y)]
        indices = [np.concatenate([i[len(i)//4:] for i in ids]),
                   np.concatenate([i[:len(i)//4] for i in ids]),
                   np.flatnonzero(group == "t10k")]
    else:
        if slot in (1, 4):
            people = np.roll(unique, -(seed - 101))
            sets = people[2:], people[1:2], people[:1]
        elif slot == 2:
            train = rng.permutation([g for g in unique if g.startswith("train_")])
            sets = train[5:], train[:5], [g for g in unique if g.startswith("test_")]
        else:
            people = rng.permutation(unique)
            sets = people[20:], people[10:20], people[:10]
        indices = [np.flatnonzero(np.isin(group, subset)) for subset in sets]
        assert sum(len(set(group[i])) for i in indices) == len(unique)
    result = []
    for candidates, size in zip(indices, SIZES):
        classes = np.unique(y)
        ix = np.concatenate([rng.choice(candidates[y[candidates] == c],
                             size // len(classes) + int(j < size % len(classes)), replace=False)
                             for j, c in enumerate(classes)])
        result.append(ix)
    assert len(np.unique(np.concatenate(result))) == sum(SIZES)
    return tuple(x[i] for i in result)
