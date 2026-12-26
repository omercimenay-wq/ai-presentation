"""V1.8'deki örnek sayısına inince eski hareket farkının alabileceği sınırlar."""
import csv
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def bounds(hits, total, kept):
    """Tutulan doğru sayısının alt ve üst sınırı (silinenler bilinmiyor)."""
    assert 0 <= hits <= total and 0 < kept <= total
    return max(0, hits - (total - kept)), min(hits, kept)


def counts(row):
    h = int(row["oda_2"]) + int(row["oda_5"])
    n = int(row["n"])
    assert sum(int(row[f"oda_{i}"]) for i in range(6)) == n
    assert abs(100*h/n - float(row["hareket"])) < 1e-7
    return h, n


def run():
    with (HERE.parents[1] / "cihaz.csv").open(encoding="utf8") as f:
        table = {(int(r["seed"]), r["grup"], r["cihaz"]): counts(r)
                 for r in csv.DictReader(f) if r["yontem"] == "v5"}
    assert len(table) == 20
    rows = []
    for seed in range(101, 106):
        a, n = table[seed, "v7", "telefon"]
        b, m = table[seed, "v7", "saat"]
        x, k = table[seed, "kosu", "telefon"]
        y, l = table[seed, "kosu", "saat"]
        assert n == m and k == l
        p_min, p_max = bounds(a, n, k)
        w_min, w_max = bounds(b, n, k)
        rows.append(dict(seed=seed, once=n, kalan=k, eksik=n-k,
                         telefon_hareket=a, saat_hareket=b, eski_pp=100*(a-b)/n,
                         alt_pp=100*(p_min-w_max)/k, ust_pp=100*(p_max-w_min)/k,
                         kosu_pp=100*(x-y)/k))
    return rows


if __name__ == "__main__":
    data = run()
    with (HERE / "sonuclar.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    for field in ("eski_pp", "alt_pp", "ust_pp", "kosu_pp"):
        print(field, f"{mean(r[field] for r in data):.6f}")
    print("Kesin pozitif bölme sayısı", sum(r["alt_pp"] > 0 for r in data))
