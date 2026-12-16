"""Exact count gate for c >= 1/2 in one forward sweep. See scan.md.

Usage: python scan_check.py 500 .9 .95
       python scan_check.py             # independent regression checks
       python scan_check.py --pilot     # optional paired bounded diagnostic
All API probabilities are decimal strings or fractions. Floats get str().
"""
from fractions import Fraction as Q
from itertools import product
from math import comb
from operator import index
from pathlib import Path
import sys


def _divide(p, q):
    quotient, remainder = divmod(p, q)
    if remainder:
        raise ArithmeticError("expected exact integer division")
    return quotient


def numerators(n, c):
    """Yield (k, numerator, denominator) from k=n down to floor/ceiling cut.

    All remaining numerators are zero. Denominator common to the sweep.
    """
    n, c = index(n), Q(str(c))
    if n < 2 or not Q(1, 2) <= c < 1:
        raise ValueError("require n >= 2 and 1/2 <= c < 1")
    d = c.denominator
    a = d - c.numerator
    b = d - 2*a
    denom = d**n
    central, row, diag = denom, (b+a)**n, b**n
    for j in range(n//2):
        central = central - 2*row + diag
        h = j+1
        if b:
            neighbor = _divide(a*(n-2*j)*diag, h*b)
            next_row = _divide(a*((n-j)*b*(row-diag) - a*(n-2*j)*diag),
                               h*b*(a+b))
            next_diag = _divide((n-2*j)*(n-2*j-1)*a*a*diag, h*h*b*b)
        else:
            neighbor = 0
            next_row = _divide((n-j)*row, h)
            next_diag = next_row if 2*h == n else 0
        safe = central - h*(next_row-row+diag+neighbor)
        if not 0 <= safe <= central <= denom:
            raise ArithmeticError("invalid probability")
        yield n-j, safe, denom
        row, diag = next_row, next_diag


def required(n, c, level="0.95"):
    """Least k such that all k-point spans are safe with given confidence."""
    level = Q(str(level))
    if not 0 < level < 1:
        raise ValueError("require 0 < level < 1")
    previous = None
    for k, value, denom in numerators(n, c):
        if value*level.denominator < denom*level.numerator:
            break
        previous = k
    return previous


def confidence(n, k, c):
    """Exact rational probability of simultaneous content protection."""
    if not 2 <= index(k) <= n:
        raise ValueError("require 2 <= k <= n")
    for count, value, denom in numerators(n, c):
        if count == k:
            return Q(value, denom)
    return Q(0)


def exhaustive(n, c):
    """Enumerate folded-label paths with their rational weights, no reflection."""
    result = [Q(0)]*(n+1)
    for m in range(n+1):
        mass = comb(n, m)*(1-c)**m*(2*c-1)**(n-m)
        for signs in product((-1, 1), repeat=m):
            count = min_count = signs.count(-1)
            for step in signs:
                count += step
                min_count = min(count, min_count)
            for k in range(n-min_count+1, n+1):
                result[k] += mass
    return result


def rank_charge(n, k, c, cuts):
    """Return (one-side crossing probability, upper bound for crossing AND safe scan).

    cuts are nondecreasing rational upper limits for U_(1),...,U_(h).
    Quantized limits are exact for the provided grid, not beta approximations.
    """
    from math import lcm
    c = Q(str(c))
    cuts = [Q(str(x)) for x in cuts]
    if not (Q(1, 2) <= c < 1 and 2 <= k <= n and len(cuts) == n-k+1
            and cuts == sorted(cuts) and 0 <= cuts[0] <= cuts[-1] <= 1):
        raise ValueError("invalid cuts or scan parameters")
    d = lcm(c.denominator, *(x.denominator for x in cuts))
    C = int(c*d)
    limits = [int(x*d) for x in cuts]
    volume, before, after = [1], 0, 0
    for j, u in enumerate(limits):
        coefficient = comb(n, j)*volume[j]
        before += coefficient*(d-u)**(n-j)
        if C < d-u:
            safe = confidence(n-j, k, Q(C, d-u))
            after += coefficient*_divide(safe.numerator*(d-u)**(n-j), safe.denominator)
        volume.append(u**(j+1) - sum(comb(j+1, i)*volume[i]*(u-limits[i])**(j+1-i)
                                   for i in range(j+1)))
    return Q(before, d**n), Q(after, d**n)


def downward_cuts(n, k, side="0.0075", d=10**10):
    """Legacy one-sided Bonferroni upper rank cuts, rounded down."""
    h = n-k+1
    p = Q(str(side))/h
    cuts = []
    for i in range(1, h+1):
        l, r = 0, d
        while r-l > 1:
            u = (l+r)//2
            term = acc = (d-u)**n
            for v in range(1, i):
                term = _divide(term*(n-v+1)*u, v*(d-u))
                acc += term
            if acc*p.denominator >= p.numerator*d**n:
                l = u
            else:
                r = u
        cuts.append(Q(l, d))
    return cuts


def rank_enumeration(n, k, c, cuts):
    """Direct joint probability for cuts inside the left strip via ordered labels."""
    from math import factorial, prod
    from itertools import combinations_with_replacement
    breaks = sorted(set([Q(0), *cuts, 1-c]))
    crossing = overlap = Q(0)
    for m in range(n+1):
        for bins in combinations_with_replacement(range(1, len(breaks)), m):
            mass = (comb(n, m)*factorial(m)*(2*c-1)**(n-m) *
                    prod(breaks[i]-breaks[i-1] for i in bins) /
                    prod(factorial(bins.count(i)) for i in set(bins)))
            for signs in product((-1, 1), repeat=m):
                left = [breaks[i] for i, label in zip(bins, signs) if label == 1]
                if all(i < len(left) and left[i] <= cut for i, cut in enumerate(cuts)):
                    continue
                count = min_count = signs.count(-1)
                for step in signs:
                    count += step
                    min_count = min(count, min_count)
                crossing += mass
                if n-min_count < k:
                    overlap += mass
    return crossing, overlap


def test():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import scan
    comparisons = paths = thresholds = 0
    for n in range(2, 43):
        for c in map(Q, ("1/2", "0.50001", "5/8", "3/4", "9/10", ".99", "22/23")):
            reference = exhaustive(n, c) if n <= 10 else None
            last = Q(0)
            for k in range(2, n+1):
                current = confidence(n, k, c)
                assert current == scan.confidence(n, k, c)
                assert last <= current
                if reference is not None:
                    assert current == reference[k]
                    paths += 1
                if current > last:
                    assert required(n, c, current) == k
                last = current
                comparisons += 1
            assert last == 1 - c**n - n*(1-c)*c**(n-1)
            for level in ("1/20", "9/10", ".95", ".9999"):
                assert required(n, c, level) == scan.required(n, c, level)
                thresholds += 1
    for n, c in ((100, ".9"), (500, ".9"), (1000, ".99"), (2000, ".95"),
                 (5000, ".9"), (1000, ".5")):
        k = required(n, c)
        assert k is not None
        a, b = [scan.confidence(n, j, c) for j in (k-1, k)]
        assert a < Q(19, 20) <= b
        assert a == confidence(n, k-1, c) and b == confidence(n, k, c)
        print(n, c, k, f"{float(a):.9f}", f"{float(b):.9f}")
    checks = 0
    for n in range(2, 8):
        for c in map(Q, ("1/2", "3/4")):
            for k in range(n//2+1, n+1):
                h = n-k+1
                cuts = [(1-c)*i/(h+1) for i in range(1, h+1)]
                before, after = rank_charge(n, k, c, cuts)
                u, v = rank_enumeration(n, k, c, cuts)
                assert before == u and v <= after <= before
                checks += 1
    print(checks, "first-crossing charges checked by enumeration.")
    print("n c k  scan failure  original one-side charge  restricted charge  "
          "original extra  revised extra")
    for n, c in [(100, ".90"), (200, ".90"), (500, ".90"), (1000, ".90"),
                 (500, ".95"), (1000, ".99")]:
        k = required(n, c, ".975")
        s = 1-confidence(n, k, c)
        old, new = rank_charge(n, k, c, downward_cuts(n, k))
        old = min(old, Q(".0075"))
        new = min(new, old)
        available = (Q(".04")-s)/2
        print(n, c, k, *(f"{float(value):.8f}" for value in
                         (s, old, new, available-old, available-new)))
    print(comparisons, "exact CDF checks,", paths, "full enumeration checks,",
          thresholds, "threshold checks and six larger critical pairs passed.")


def pilot():
    """Paired development check with the parent bounded rule, optional NumPy/SciPy."""
    from unittest.mock import patch
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import methods
    from compare import draw
    rng = np.random.default_rng(951375)
    print("n law allowance old_width new_width saved_mcse shorter old_fail new_fail")
    N = 2000
    for n, k in ((100, 98), (200, 192), (500, 469)):
        assert k == methods.design(n, .9, .05)[0]
        s = 1-confidence(n, k, ".9")
        _, t = rank_charge(n, k, ".9", downward_cuts(n, k))
        t = min(t, Q(".0075"))
        revised = (float(s), float(t), float((Q(".04")-s)/2-t))
        assert revised[2] >= methods.reserve(n, k, .9, .05)[2]
        for name in ("B1_5", "B2_5", "rare"):
            x, fm = draw(n, N, name, rng)
            for e in (.025, .05):
                def evaluate():
                    l, u = methods.select(x, 0, 1, e, methods=["nested"])["nested"]
                    fl, ml = fm(l)
                    fu, mu = fm(u)
                    p = fu-fl
                    gap = abs((mu-ml)/p-fm(1.)[1])
                    return u-l, np.sum((p < .9) | (gap > e))
                if (n, name, e) == (100, "B1_5", .05):
                    lower = np.maximum(0., x.mean(axis=1, keepdims=True)
                                       - np.sqrt(np.log(2/.01)/(2*n)))
                    edge = methods.bet_side(x, n-k+1, lower, e, "edge")[:, 1, 1]
                    mix = methods.bet_side(x, n-k+1, lower, e, "mix")[:, 1, 1]
                    scores = .9*np.exp(edge) + .1*np.exp(mix)
                    print("Median range evidence, old and new cutoffs",
                          np.median(scores), 1/methods.reserve(n, k, .9, .05)[2],
                          1/revised[2], file=sys.stderr)
                old, miss = evaluate()
                with patch.object(methods, "reserve", return_value=revised):
                    new, miss2 = evaluate()
                saved = old-new
                assert saved.min() >= -1e-12
                print(n, name, e, *(f"{v:.6f}" for v in
                      (old.mean(), new.mean(), saved.std(ddof=1)/np.sqrt(N))),
                      np.sum(saved > 1e-12), miss, miss2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--pilot"]:
        pilot()
    elif len(sys.argv) == 1:
        test()
    else:
        n, c, level = sys.argv[1:]
        k = required(int(n), c, level)
        print(k if k is not None else "NA")
