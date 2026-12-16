"""Sensitivity to internal precision of the Stage 9 C++ solver. No policy refitting."""
import argparse
import collections
from fractions import Fraction as F
import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
for name in ("OPENBLAS", "MKL", "OMP", "NUMEXPR", "BLIS"):
    os.environ[name + "_NUM_THREADS"] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "study"
STAGE8 = ROOT.parent / "stage8-implementation" / "study"
sys.path[:0] = [str(STUDY), str(ROOT / "theory")]
from exact_examples import solve as rational

def solvers(tmp):
    """Use the production builders and a temporary binary128 version of the same source."""
    for version, directory in [(8, STAGE8), (9, STUDY)]:
        os.environ[f"MTI{version}_LIB"] = str(tmp / f"engine{version}.so")
        subprocess.run(["bash", str(directory / "build.sh")], check=True)
    import main9 as main
    src = (STUDY / "engine9.cpp").read_text()
    assert src.count("using R=long double;") == 1
    print("engine9.cpp sha256", hashlib.sha256(src.encode()).hexdigest())
    print("Compiler", subprocess.check_output(["g++", "--version"], text=True).splitlines()[0])
    # All structural constants in the solver are exactly representable in binary.
    # The 1e-13L assertion tolerance retains the original long-double value.
    code = src.replace("using R=long double;", """using R=__float128;
static_assert(__FLT128_MANT_DIG__ == 113);
static_assert(__DBL_MANT_DIG__ == 53);""")
    code = code.replace("max(0.L,", "max(R(0),")
    code = code.replace("abs(", "__builtin_fabsf128(").replace("isfinite(", "__builtin_isfinite(")
    cpp = tmp / "quad.cpp"
    cpp.write_text(code)
    lib = str(tmp / "quad.so")
    subprocess.run(["g++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-fPIC",
                    "-ffp-contract=off", "-shared", str(cpp), "-o", lib], check=True)
    os.environ["MTI9_LIB"] = lib
    spec = importlib.util.spec_from_file_location("quad", STUDY / "engine9.py")
    quad = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(quad)
    assert quad.lib._handle != main.solve.__globals__["lib"]._handle
    print("Significand bits: long double", np.finfo(np.longdouble).nmant + 1,
          "binary128 113, binary64 inputs and outputs")
    return main, quad.solve

def challenge(fast, quad):
    """All production fields for a distinct dyadic input near a zero threshold."""
    a = F(1, 2**80)
    x = [-1, a, F(1, 2), F(3, 2)]
    y = rational(x, 2, 0, 0)
    # At e=0 only the zero hull is available to the two width projections.
    # C0 has the same knot as C, with an additional downward shift of mu/H.
    E = y["E"]
    C0 = (y["C"][0] - sum(x)/4/F(5,8), y["C"][1])
    assert C0 == (-F(2,5)-7*a/10, F(1,2)) and y["C"][0] == -3*a/10
    assert y["l"] == y["r"] == a/4 and y["C"][0] < a
    exact = dict(E=E, C0=C0, C=y["C"], P0=E, P=E, T=y["T"], T1=y["fast"],
                 unc=y["full"], dm=y["l"], dp=y["r"], R=y["R"], R1=y["R1"],
                 cert=int(y["cut"]+y["side"] == 0), clip=int(y["R"]>0))
    actual = [f([x], 2, [[0]], 0.) for f in (fast, quad)]
    print("\nChallenge x=(-1, a, 1/2, 3/2), a=2^-80, k=2, b=e=0, C0 center 0")
    print("Fields rounded to binary64: rational | long double | binary128")
    failures = [[], []]
    for name, ref in exact.items():
        v = np.asarray(ref, dtype=np.float64)
        vals = [s[name][0,0] for s in actual]
        for i, val in enumerate(vals):
            if not np.array_equal(v, val):
                failures[i].append(name)
        print(f"{name:4s}", " | ".join(str(t.tolist()) for t in (v, *vals)))
    print("Long double mismatches", failures[0])
    print("Binary128 mismatches", failures[1])
    # Even binary128 can lose some of the last binary64 bits when restoring
    # the small free endpoint. Check the exact knot decisions separately.
    assert set(failures[1]) <= {"C"}
    err = abs(F.from_float(actual[1]["C"][0,0,0]) - y["C"][0])
    print("Binary128 C lower absolute error against exact rational", float(err))
    assert err < F(1, 2**110)

def diagnostics(y, b):
    match = lambda a, c: (y[a] == y[c]).all(axis=-1)
    return dict(cert=y["cert"], clip=y["clip"], contracts=y["R"] < b,
                negative_outer=abs(y["dm"]) > abs(y["dp"]), T_eq_C=match("T","C"),
                T_eq_T1=match("T","T1"), T_eq_P=match("T","P"), C_eq_C0=match("C","C0"))

def replay(main, quad, law_id, full):
    law = main.s.laws[law_id]
    labels = main.arms + ["unc"]
    hashes = []
    changes = collections.Counter()
    metrics = collections.Counter()
    maxima = collections.defaultdict(float)
    def track(name, x, y):
        diff = abs(x-y)
        changes[name] += int(np.count_nonzero(diff))
        maxima[name] = max(maxima[name], float(diff.max()))
    for start in range(0, 500000, 200 if full else 10000):
        sd, x, _, b, fast = main.generate(903, law_id, start)
        hashes.append(hashlib.sha256(x.tobytes()).hexdigest())
        slow = quad(x, 467, b, .1*sd)
        for arm in labels:
            track(arm, fast[arm], slow[arm])
        for name in ["dm", "dp", "R", "R1"]:
            track(name, fast[name], slow[name])
        other = diagnostics(slow, b)
        for key, u in diagnostics(fast, b).items():
            changes[key] += int(np.count_nonzero(u != other[key]))
        v, w = [main.scores(law, sd, x, y, True) for y in (fast,slow)]
        for i, name in enumerate(main.metrics):
            metrics[name] += int(np.count_nonzero(v[...,i] != w[...,i]))
            maxima[name] = max(maxima[name], float(abs(v[...,i] - w[...,i]).max()))
    digest = hashlib.sha256("".join(hashes).encode()).hexdigest()
    n = len(hashes)*200
    print(f"\n{law} N={n} SD={sd:.17g}, {main.A} actions per sample, {n*main.A} action rows")
    print("Batch hash aggregate", digest)
    print("Field      unequal values      max raw error     max error / SD")
    for name in labels + ["dm", "dp", "R", "R1"]:
        print(f"{name:7s}{changes[name]:18d}{maxima[name]:19.10g}{maxima[name]/sd:19.10g}")
    print("Mechanism decisions by action, number unequal")
    print(" ".join(f"{k}={changes[k]}" for k in diagnostics(slow, b)))
    print(f"Scored method-actions {n*main.A*len(main.arms)}, number unequal")
    print(" ".join(f"{k}={metrics[k]}" for k in main.metrics))
    print("Maximum absolute differences in SD units")
    print(" ".join(f"{k}={maxima[k]:.10g}" for k in ("width", "D", "absD")))
    if full:
        import csv
        with open(STUDY / f"{law}_diag.csv") as f:
            assert next(csv.DictReader(f))["key"] == digest

if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Replay every evaluation sample.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        main, quad = solvers(Path(tmp))
        challenge(main.solve, quad)
        print("\nStream 903,", "all samples" if args.full else "first 200 of every 10,000 per law")
        print(" ".join(main.labels))
        for i in range(2):
            replay(main, quad, i, args.full)
