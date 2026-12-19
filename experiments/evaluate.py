"""Ayrık uzman deneyleri ve güncellenen gövde kontrolü."""

import numpy as np

from baselines.centers import class_centers, nearest

from .agreement import agreement, halves
from .graph import append_node, measure, node, walk
from .model import fit, hidden, tasks
from .triples import D, coordinates, cube_scores, forbidden, make_frame, words

ALPHA = 0.10


def experiment(
    kind,
    seed,
    n=5,
    source="digits",
    alpha=ALPHA,
    full=True,
    reverse=False,
    classwise=True,
):
    per_class, per_pixel, owners = [], [], []
    nodes, centers, raw, banks, simple, test, ytest, labels, initial = (
        [] for _ in range(9)
    )
    for t, (tr, y, te, z) in enumerate(tasks(kind, seed, n, source, reverse)):
        key = seed * 87 + (n - 1 - t if reverse else t)
        ids = np.random.default_rng(key).permutation(len(tr))
        cal, fit_ids = np.split(ids, [len(ids) // 4])
        x, b = tr[fit_ids], y[fit_ids]
        net = fit(x, b, int(y.max()) + 1, key, epochs=22 if source == "digits" else 8)
        u = node(net, x, b, tr[cal], alpha, classwise)
        append_node(nodes, u, x)
        common = nodes[0]["net"]
        h = hidden(x, common)
        centers.append(h.mean(0))
        raw.append(x.mean(0))
        if kind == "split":
            local_means = class_centers(h, b)
            per_class.extend(local_means)
            per_pixel.extend(class_centers(x, b))
            owners.extend([t] * len(local_means))
        if full:
            if t == 0:
                frame, tri = make_frame(common, x.shape[1], seed)
                masks = halves(x.shape[1])
            w = words(coordinates(h[:, :D], frame), tri)
            banks.append(forbidden(w))
            simple.append(forbidden(w, fourth=False))
        # Test bölümü yalnızca ölçüm için saklanır. Kuralların erişimi yoktur.
        initial.append(walk(te, nodes)[0] == t)
        test.append(te)
        labels.append(np.full(len(te), t))
        ytest.append(z)

    X, y, task, init = map(np.concatenate, (test, ytest, labels, initial))
    graph, visits, _ = walk(X, nodes)
    # Negatif kontrol. Her düğümde dolu yuvalar korunurken hedefler karıştırılır.
    # Yeni girdiyi hangi nöronun hangi uzmana ilettiğini bozuyoruz.
    rng = np.random.default_rng(900000 + seed)
    placebo = []
    for u in nodes:
        e = u["edge"].copy()
        e[e >= 0] = rng.permutation(e[e >= 0])
        placebo.append({**u, "edge": e})
    scrambled, sham_visits, _ = walk(X, placebo)
    # Aşağıdaki tam tarama diğer yöntemleri ve sınırı doğrulamak içindir.
    scores = np.column_stack([measure(X, u)[0] for u in nodes])
    own = scores[np.arange(len(task)), task]
    changed = init & (graph != task)
    assert not np.any(changed & (own <= 1))
    assert not np.any((~init) & (graph == task))
    chain = np.argmax(np.c_[scores[:, :-1] <= 1, np.ones(len(X))], axis=1)
    fullscan = scores.argmin(1)
    # İlk kez erişilemeyen örneklerin oranı ve yönlendirme kaybı toplamı.
    assert (init.sum() - changed.sum()) == np.sum(graph == task)
    predictions = []
    for u in nodes:
        net = u["net"]
        predictions.append((hidden(X, net) @ net[3] + net[4]).argmax(1))
    pred = np.column_stack(predictions)

    def digit(choices):
        hit = pred[np.arange(len(X)), choices] == y
        return hit & (task == choices) if kind == "split" else hit

    def pct(hit):
        return 100 * np.mean(hit)

    h = hidden(X, common)
    result = {
        "senaryo": kind,
        "T": n,
        "seed": seed,
        "grafik": pct(graph == task),
        "zincir": pct(chain == task),
        "karisik": pct(scrambled == task),
        "karisik_ziyaret": sham_visits.mean(),
        "tam": pct(fullscan == task),
        "iz": pct(nearest(h, centers) == task),
        "piksel": pct(nearest(X, raw) == task),
        "ilk": pct(init),
        "kayip": pct(changed),
        "son": pct(graph[task == n - 1] == n - 1),
        "alarm": pct(own > 1),
        "ziyaret": visits.mean(),
        "zincir_ziyaret": (1 + chain).mean(),
        "dogru_uzman": pct(digit(task)),
        "grafik_rakam": pct(digit(graph)),
        "tam_rakam": pct(digit(fullscan)),
    }
    if kind == "split":
        # Sınıf etiketleri sadece eğitim ortalamalarını oluşturmak için kullanılır.
        by_h = np.asarray(owners)[nearest(h, per_class)]
        by_x = np.asarray(owners)[nearest(X, per_pixel)]
        result.update(
            sinif_iz=pct(by_h == task),
            sinif_piksel=pct(by_x == task),
            sinif_iz_rakam=pct(digit(by_h)),
            sinif_piksel_rakam=pct(digit(by_x)),
            iz_rakam=pct(digit(nearest(h, centers))),
            piksel_rakam=pct(digit(nearest(X, raw))),
        )
    if full:
        w = words(coordinates(h[:, :D], frame), tri)
        cube = cube_scores(w, banks)
        simpler = cube_scores(w, simple)
        ties = (cube == cube.min(1, keepdims=True)).sum(1) > 1
        # Eşitlikte ilk indeks. Eşitlik oranı ve yedekli sürüm ayrıca raporlanır.
        q = cube.argmin(1)
        fallback = np.where(ties, nearest(h, centers), q)
        both = [agreement(X, u["net"], masks) for u in nodes]
        choose = np.column_stack([a for a, _ in both]).argmax(1)
        magnitude = np.column_stack([b for _, b in both]).argmax(1)
        result.update(
            kup=pct(q == task),
            esit=pct(ties),
            kup_iz=pct(fallback == task),
            uc_komsu=pct(simpler.argmin(1) == task),
            iki_yari=pct(choose == task),
            delta_norm=pct(magnitude == task),
            kup_rakam=pct(digit(q)),
            iki_yari_rakam=pct(digit(choose)),
        )
    return result


def drift(kind, seed, source="digits", signed=False):
    # Ayrı kontrol. Aynı gövde her görevde güncellenir. Görev başına yeni bir çıkış vardır.
    # Önceki test görüntüleri yalnızca son değerlendirmede karşılaştırma için kullanılır.
    net = None
    banks, old, base, test, identities, ranks = [], [], [], [], [], []
    for t, (tr, y, te, _) in enumerate(tasks(kind, seed, 5, source)):
        key = seed * 87 + t
        ids = np.random.default_rng(key).permutation(len(tr))[len(tr) // 4 :]
        x = tr[ids]
        net = fit(
            x,
            y[ids],
            int(y.max()) + 1,
            key,
            epochs=22 if source == "digits" else 8,
            trunk=net,
        )
        frame, tri = make_frame(net, x.shape[1], seed, signed=signed)
        ranks.append(np.linalg.matrix_rank(frame - frame.mean(0), tol=1e-10))
        h = hidden(x, net)[:, :D]
        banks.append(forbidden(words(coordinates(h, frame), tri)))
        base.append(h.mean(0))
        test.append(te)
        old.append(coordinates(hidden(te, net)[:, :D], frame))
        identities.append(np.full(len(te), t))
    X = np.concatenate(test)
    labels = np.concatenate(identities)
    h = hidden(X, net)[:, :D]
    now = coordinates(h, frame)
    cube = cube_scores(words(now, tri), banks)
    raw = np.column_stack([np.linalg.norm(h - c, axis=1) for c in base])
    prev = np.concatenate(old)
    mask = labels != 4
    return {
        "senaryo": kind,
        "T": 5,
        "seed": seed,
        "kup_kayan": 100 * np.mean(cube.argmin(1) == labels),
        "iz_32_kayan": 100 * np.mean(raw.argmin(1) == labels),
        "isaret_degisen": 100 * np.mean((prev[mask] > 0) != (now[mask] > 0)),
        "en_dusuk_rank": min(ranks),
        "esit": 100 * np.mean((cube == cube.min(1, keepdims=True)).sum(1) > 1),
    }
