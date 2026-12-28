"""Gelen betikleri değiştirmeden, kardeş V2.1 modülleriyle çalıştır."""
import argparse
import difflib
import os
from pathlib import Path
import subprocess
import sys

KOK = Path(__file__).resolve().parent
ADLAR = ("on_deney", "guclu_yontem", "egitimsiz_rakipler")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("betik", choices=(*ADLAR, "hepsi"))
    ap.add_argument("--cikti", type=Path, default=Path("yerel_tekrar"))
    args = ap.parse_args()
    args.cikti.mkdir(exist_ok=True, parents=True)
    ortam = {**os.environ, "PYTHONPATH": str(KOK.parent / "v2.1"),
             "OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2",
             "OPENBLAS_NUM_THREADS": "2", "PYTHONDONTWRITEBYTECODE": "1"}
    for ad in ADLAR if args.betik == "hepsi" else (args.betik,):
        print(ad, flush=True)
        dosya = KOK / "gelen" / (ad+".py")
        with (args.cikti/(ad+".txt")).open("wb") as cikti:
            subprocess.run([sys.executable, "-u", str(dosya)], check=True, env=ortam, stdout=cikti)
        once = dosya.with_name(ad+"_cikti.txt").read_text(encoding="utf-8").split("\n\nreal")[0].splitlines()
        sonra = (args.cikti/(ad+".txt")).read_text(encoding="utf-8").splitlines()
        print("Tam eşleşme" if once == sonra else "Süreler hariç farklar")
        for satir in difflib.unified_diff(once, sonra, fromfile="gelen", tofile="tekrar", lineterm=""):
            print(satir)


if __name__ == "__main__":
    main()
