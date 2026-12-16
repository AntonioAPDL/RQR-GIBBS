"""Cross-language checks only. No data from the estimation streams."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
STUDY = HERE.parent / "study"
sys.path.insert(0, str(BASE / "stage7-implementation" / "study"))
from run import trial, SCALES
from core import Scan, budgets, required
sys.path.insert(0, str(STUDY))


def samples():
    for j, law in enumerate(["Normal", "EXP", "LN", "Matched", "stretch"], 1):
        for n in (500, 5000):
            u = np.random.default_rng([31071963, 909, j, n, 0]).random(n)
            x = trial("normal" if j == 1 else law, n, u)
            k = required(n, ".90")
            for r, shift in [(1., 0.), (-1., 0.), (2., 4.)]:
                y = r*x + shift
                s = Scan(y, k)
                for ratio in [.05, .10, .25]:
                    e = ratio*SCALES[law]["sd"]*abs(r)
                    b = budgets(s, e)
                    yield s, e, [b[h] for h in ("zero", "plugin", "two")]


def main():
    if not __debug__:
        raise ValueError("Checks require assertions.")
    with tempfile.TemporaryDirectory() as tmp:
        if not os.environ.get("MTI9_LIB"):
            os.environ["MTI9_LIB"] = str(Path(tmp) / "check.so")
            subprocess.run(["bash", str(STUDY / "build.sh")], check=True)
        from engine9 import solve
        cases = list(samples())
        target = Path(tmp) / "checks.bin"
        with target.open("wb") as f:
            def put(z):
                np.asarray(z, dtype="<f8").tofile(f)
            put(len(cases))
            for s, e, b in cases:
                put([s.n, s.k, e])
                put(s.x)
                o = solve(s.x[None, :], s.k, np.array([b]), e)
                for j, r in enumerate(b):
                    put(r)
                    for label in ("C", "dm", "dp", "T", "T1", "E", "R", "R1"):
                        put(o[label][0, j])
        subprocess.run(["Rscript", "check.R", str(target)], cwd=HERE, check=True)


if __name__ == "__main__":
    main()
