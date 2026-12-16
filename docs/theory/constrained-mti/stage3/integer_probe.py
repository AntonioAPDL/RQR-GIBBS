"""Development-only exact endpoint probe. Distinct binary64 rows, integer mass."""
from fractions import Fraction
from math import isfinite, nextafter, inf, ldexp
from random import Random
from statistics import median
from timeit import repeat
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'stage1'))
from check_stage import exact_fit

def hull(y,k,e):
    x = sorted(y)
    n = len(x)
    assert 2 <= k <= n and len(set(x)) == n and all(map(isfinite,x))
    assert isfinite(e) and e >= 0
    ratios = [v.as_integer_ratio() for v in x+[e]]
    powers = [b.bit_length()-1 for a,b in ratios]
    M = max(powers)
    z = [a << (M-j) for (a,_),j in zip(ratios,powers)]
    bound = n*k*z.pop()
    r = n*sum(z[:k])-k*sum(z)
    best = cross = None
    for i in range(n-k+1):
        if abs(r)<=bound:
            w = z[i+k-1]-z[i]
            if best is None or w<best[0]:
                best = w,i
        if i<n-k:
            new = r+n*(z[i+k]-z[i])
            if r<0<new:
                cross = i
            r = new
    if best is None:
        assert cross is not None
        return x[cross],x[cross+k]
    i = best[1]
    return x[i],x[i+k-1]

def main():
    rng = Random(391701)
    cases = 0
    for j in range(320):
        n = rng.randint(3,22)
        k = rng.randint(2,n)
        x = sorted(set(ldexp(rng.uniform(-1,1),rng.randint(-970,970) if j%2 else 0)
                       for _ in range(n)))
        assert len(x)==n
        f = list(map(Fraction,x))
        e = float(abs(sum(f[:k])/k-sum(f)/n))
        for a in (0.,e,nextafter(e,inf),nextafter(e,0.)):
            v = exact_fit(x,k,a)
            assert hull(x,k,a)==(v.a,v.b)
            cases+=1
    print(cases,'checks passed')
    for n,k in [(100,98),(500,467),(2000,1835),(5000,4555)]:
        x = [rng.lognormvariate(0,1.25) for _ in range(n)]
        print(n,k,round(median(repeat(lambda:hull(x,k,.4),number=20,repeat=5))/20*1000,3),'ms')

if __name__=='__main__':
    main()
