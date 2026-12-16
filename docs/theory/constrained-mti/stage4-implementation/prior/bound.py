"""Algebra checks and a reference certificate for observed endpoints.

Called directly, run tiny exact calculations only. The certificate requires
a genuine external unconditional variance bound. Inputs are exact numbers
or strings. Never estimate that bound from the same data and call it known.
"""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path
from math import prod
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "stage2"))
from scan_check import required, confidence


def observed(y, c, gamma, e, v, counts):
    """Return the shortest certified pair, or None denoting the real line.

    counts must be a fixed set of allowed closed counts, independent of data.
    The matching depends on unsorted row numbers. Input data must be iid in
    their original order. Value-sorting inputs before calling breaks the proof.
    """
    x = tuple(map(Q, y))
    n = len(x)
    c, gamma, e, v = map(Q, (c, gamma, e, v))
    assert 0 < gamma < 1 and Q(1, 2) <= c < 1 and e > 0 and v > 0
    if len(set(x)) < n:
        return None
    hs = sorted(set(counts))
    assert hs and all(isinstance(h, int) and 2 <= h <= n for h in hs)
    budget = confidence(n, hs[0], c) - gamma
    if budget <= 0:
        return None
    windows = sum(n-h+1 for h in hs)
    ratio = 1 - c*e**2/(v*(1-c))
    lam = c*e/v
    idx = sorted(range(n), key=x.__getitem__)
    best = None
    for h in hs:
        for i in range(n-h+1):
            left, right = x[idx[i]], x[idx[i+h-1]]
            inside = sorted(idx[i+1:i+h-1])
            outside = sorted(idx[:i] + idx[i+h:])
            w = [x[a]-x[b] for a, b in zip(inside, outside)]
            if ratio > 0 and any(
                budget*prod((1-sign*lam*z)**2 for z in w) < windows*ratio**len(w)
                for sign in (-1, 1)
            ):
                continue
            candidate = (right-left, left, right)
            if best is None or candidate < best:
                best = candidate
    return None if best is None else best[1:]


def identities():
    # Finite probability laws test only moment identities. The observed endpoint
    # theorem uses a continuous law to exclude ties in the random rank counts.
    fixed = selected = 0
    for weights in product((1, 2, 5), repeat=4):
        law = [(Q(i), Q(w, sum(weights))) for i, w in zip((-4, -1, 0, 3), weights)]
        mu = sum(t*q for t, q in law)
        v = sum(q*(t-mu)**2 for t, q in law)
        for i, j in combinations(range(5), 2):
            p = sum(q for t,q in law[i:j])
            if p == 1:
                continue
            e = Q(1, 10)
            J = lambda t: int(any(t == u for u,_ in law[i:j]))
            d = sum(t*q for t,q in law[i:j])/p-mu
            terms = [(q*r, (t-u)*(J(t)-J(u))/2, Q(J(t)+J(u),2))
                     for t,q in law for u,r in law]
            assert sum(q*z for q,z,a in terms) == p*d
            assert sum(q*z*z for q,z,a in terms) <= v/2
            assert all(z*a == z/2 for q,z,a in terms)
            for s in (-1, 1):
                if s*d < e:
                    continue
                assert sum(q*(s*z-e*a)**2 for q,z,a in terms) <= v/2
                fixed += 1
                for c in (Q(1,2), Q(3,4), Q(9,10)):
                    if p < c:
                        continue
                    lam = c*e/v
                    ratio = 1 - c*e*e/(v*(1-c))
                    pooled = [(q*r/(p*(1-p)), t-u) for t,q in law[i:j]
                              for u,r in law if not J(u)]
                    assert sum(q*w for q,w in pooled) == d/(1-p)
                    assert sum(q*w*w for q,w in pooled)*p*(1-p) <= v
                    assert sum(q*(1-s*lam*w)**2 for q,w in pooled) <= ratio
                    selected += 1
    print("Tested sign nulls (fixed, conditional)", fixed, selected)
    for n in range(3,9):
        # Count spans by unsorted row labels on a bounded collection of permutations.
        for perm in permutations(range(n)) if n <= 6 else [tuple(reversed(range(n)))]:
            tally = [0]*(n+1)
            for i,j in combinations(range(n),2):
                h = sum(min(perm[i],perm[j])<=u<=max(perm[i],perm[j]) for u in perm)
                tally[h] += 1
            assert tally[2:] == list(range(n-1,0,-1))


if __name__ == "__main__":
    identities()
    c, level, e = Q(9,10), Q(95,100), Q(1,10)
    for n in (100, 500, 1000, 5000):
        k = required(n,c,level)
        budget = confidence(n,k,c)-level
        threshold = (2*(n-k)+1)/budget
        max_flat = Q(100,91)**(n-k)
        print(n, k, float(budget), float(threshold), float(max_flat))
    # Exact count and predeclared design at n=100. These deterministic arrays
    # test the arithmetic of the procedure, not iid probability statements.
    x = [Q(i, 100) for i in range(100)]
    assert observed(x,c,level,e,1,(98,99)) is None
    assert observed(x,c,level,1,1,(98,99)) == (x[0],x[97])
    assert observed(x,c,level,Q(33,100),1,(98,99)) == (x[0],x[97])
    print("Observed-endpoint return checks passed.")
