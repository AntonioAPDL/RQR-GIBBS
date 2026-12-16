"""Build small independent rational and floating-point checks for test_mti.R."""
import csv
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations
import random
import sys

import numpy as np
root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root/'stage1'), str(root/'revision'), str(root)]
from check_stage import exact_fit
from scan import required
from fractional import solve
from scan_limit import calibration

def write(path, rows):
    with path.open("w", newline="") as out:
        csv.writer(out).writerows(rows)

def fits():
    rng = random.Random(918)
    for n in range(3, 8):
        for sample in combinations(range(9), n):
            x = [Q(i, 3) for i in sample]
            rng.shuffle(x)
            for m in (Q(rng.randrange(2, n+1)), Q(2*rng.randrange(1,n)+1,2)):
                k = int(m)
                e = abs(sum(sorted(x)[:k])/k - sum(x)/n)
                for band in (0, e, Q(1,5), None):
                    h = exact_fit(x,m,band)
                    yield " ".join(map(str,x)), m, "Inf" if band is None else band, h.a,h.b,h.tilt,h.start

def pairs():
    rng = np.random.default_rng(364131)
    for n in [100,500]:
        k = required(n,".90")
        x = np.sort(rng.lognormal(0,1.25,(18,n)))
        e = .42
        a,b,_,_,valid = solve(x,k,e)
        assert valid.all()
        j = (x>=a[:,None]) & (x<=b[:,None])
        m = np.sum(x*j,axis=1)/j.sum(1)
        d = m-x.mean(1)
        v = (j*(x-m[:,None])/j.mean(1,keepdims=True) - (x-x.mean(1,keepdims=True))).std(1)
        rho = np.clip(.9*abs(d)/(.3*v),0,1-1/n)
        for rule in ("plugin","common"):
            t = np.array([calibration(.9,r if rule=="plugin" else 0)[3] for r in rho])
            l,u,_,_,ok = solve(x,k,np.maximum(0,e-t*v/np.sqrt(n)))
            assert ok.all()
            for i, row in enumerate(x):
                yield " ".join(map(str,row)),rule,k,l[i],u[i],rho[i],v[i],t[i]

if __name__ == "__main__":
    dest = Path(sys.argv[1])
    write(dest/"exact.csv",fits())
    write(dest/"counts.csv",[(n,c,g,required(n,c,g)) for n in (2,3,6,11,16,38,73,100,501)
         for c in ("0.5","0.50001","0.75","0.9","0.99") for g in (".01",".5",".9",".95")])
    write(dest/"pairs.csv",pairs())
