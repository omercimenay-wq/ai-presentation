"""Sürekli öğrenme deneylerini komut satırından tekrar çalıştır."""

import argparse
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from experiments.evaluate import drift, experiment

SUITES = ("main", "scale", "drift", "sensitivity")
SEEDS = (101, 102, 103, 104, 105)


def cases(suite, seeds):
    if suite == "main":
        for kind in ("split", "0.25", "1"):
            for seed in seeds:
                yield experiment(kind, seed)
    elif suite == "scale":
        for seed in seeds:
            yield experiment("1", seed, n=20, full=False)
    elif suite == "drift":
        for signed in (False, True):
            for kind in ("split", "0.25", "1"):
                for seed in seeds:
                    yield dict(drift(kind, seed, signed=signed), isaretli=signed)
    elif suite == "sensitivity":
        for rev in (False, True):
            for alpha in (0.05, 0.10, 0.25, 0.50):
                for seed in seeds:
                    yield dict(
                        experiment("split", seed, reverse=rev, alpha=alpha, full=False),
                        ters=rev,
                        alfa=alpha,
                    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=(*SUITES, "all"), default="main")
    parser.add_argument(
        "--seeds",
        nargs="+",
        type=int,
        default=SEEDS,
        help="Tohumlar (varsayılan 101–105)",
    )
    parser.add_argument(
        "--out", type=Path, default=Path("runs"), help="CSV çıktı dizini"
    )
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with threadpool_limits(limits=1):
        for suite in SUITES if args.suite == "all" else [args.suite]:
            df = pd.DataFrame(cases(suite, args.seeds))
            path = args.out / (suite + ".csv")
            df.to_csv(path, index=False, float_format="%.8f")
            keys = [k for k in ("senaryo", "T", "isaretli", "ters", "alfa") if k in df]
            print(path, flush=True)
            print(
                df.drop(columns="seed")
                .groupby(keys, sort=False)
                .mean()
                .round(2)
                .T.to_string(),
                flush=True,
            )


if __name__ == "__main__":
    main()
