"""Exact audit for unpenalized mean-tilted interval (MTI) fits.

This is a reference implementation, independent of the numerical pilot.
Use integers, Fraction or decimal strings for intended rational input.
Float values, when provided, refer to their exact binary representation.
The sample must be distinct. For mass n the full range is a boundary rule.
No imports beyond Python's standard library are required.

Execute: python check_stage.py
"""
from fractions import Fraction as R
from heapq import merge
from itertools import groupby, combinations
from math import ceil, floor, comb, inf
from typing import NamedTuple


class Hull(NamedTuple):
    a: R
    b: R
    tilt: R
    start: R
    weights: tuple  # sorted-data order, one entry per observation

    @property
    def width(self):
        return self.b-self.a


def _exact(x):
    """Convert values that have an exact integer ratio, including binary floats."""
    if hasattr(x, "as_integer_ratio"):
        return R(*x.as_integer_ratio())
    return R(x)


def exact_fit(y, mass, epsilon=0):
    """Return the narrowest tight hull with fractional tilt in [-epsilon,epsilon].

    mass is nq in observation units, and may be nonintegral. epsilon is
    in response units. Pass None or positive infinity for unrestricted tilt.
    Sorting uses O(n log n) comparisons. The scan uses O(n) rational
    operations after sorting. Bit costs depend on the input.
    """
    x = sorted(_exact(v) for v in y)
    n = len(x)
    m = _exact(mass)
    e = None if epsilon is None or epsilon == inf else _exact(epsilon)
    if not 1 < m <= n or (e is not None and e < 0):
        raise ValueError("Require 1 < mass <= n and nonnegative allowance")
    if len(set(x)) != n:
        raise ValueError("This reference implementation requires distinct values")
    prefix = [R(0)]
    for v in x:
        prefix.append(prefix[-1]+v)
    mu = prefix[-1]/n

    def integral(t):
        j = floor(t)
        return prefix[j] if j == n else prefix[j]+(t-j)*x[j]

    def tilt(t):
        return (integral(t+m)-integral(t))/m-mu

    def key(t, d):
        a, b = x[floor(t)], x[ceil(t+m)-1]
        return (b-a, a, abs(d), t, a, b, d)

    # A slice means the intersection of [t,t+m] with bins [i,i+1].
    # Its mean is increasing and affine between breakpoints. Its tight hull
    # stays constant on each open piece and may contract at a breakpoint.
    # Feasible breakpoints plus the sole zero crossing suffice for a
    # symmetric band (including the nearest-to-zero tie convention).
    starts = map(R, range(floor(n-m)+1))
    ends = (i-m for i in range(ceil(m), n+1))
    best = None
    last_t = None
    for t, _ in groupby(merge(starts, ends)):
        d = tilt(t)
        if last_t is not None and last_d < 0 < d:
            root = last_t-last_d*(t-last_t)/(d-last_d)
            candidate = key(root, R(0))
            best = candidate if best is None else min(candidate, best)
        if e is None or abs(d) <= e:
            candidate = key(t, d)
            best = candidate if best is None else min(candidate, best)
        last_t, last_d = t, d

    assert best is not None
    _, _, _, t, a, b, d = best
    weights = tuple(max(R(0), min(t+m, R(i+1))-max(t, R(i))) for i in range(n))
    return Hull(a, b, d, t, weights)


def _endpoint_boxes(x, m):
    """All observed endpoint pairs with each pair's extreme KKT tilts.

    Enumeration uses the subgradient conditions directly, without slicing.
    Endpoints with zero allocation are allowed. Dropping such points
    can only improve the tight hull.
    """
    mu = sum(x)/len(x)
    for i, j in combinations(range(len(x)), 2):
        r = m-(j-i-1)
        if not 0 <= r <= 2:
            continue
        inside = sum(x[i+1:j])

        def shift(left):
            return (inside+left*x[i]+(r-left)*x[j])/m-mu

        lo, hi = shift(min(r, R(1))), shift(max(R(0), r-1))
        yield x[j]-x[i], x[i], lo, hi


def _verify_global(x, m, fit):
    """Exact primal-dual equality for the returned, fixed tilt."""
    a, b, d, _, weights = fit
    assert sum(weights) == m
    assert all(0 <= w <= 1 for w in weights)
    mu = sum(x)/len(x)
    assert sum(w*v for w, v in zip(weights, x)) == m*(mu+d)
    q = m/len(x)
    residuals = [(v-a)*(v-b) for v in x]
    objective = sum(max(q*u, (q-1)*u) for u in residuals)-m*d*(a+b-2*mu)
    # At any ordered pair the check loss dominates the affine lower
    # bound obtained by replacing rho_q(r_i) with (q-w_i)r_i.
    # The mass and first-moment equations remove both root coordinates.
    dual = sum((q-w)*v*v for w, v in zip(weights, x))+2*m*d*mu
    assert objective == dual


def test_hulls():
    integer, fractional = 0, 0
    for n in range(3, 7):
        for sample in combinations(range(7), n):
            x = tuple(map(R, sample))
            for m in sorted({R(j) for j in range(2, n+1)} |
                            {R(j, 2) for j in range(3, 2*n, 2)} |
                            {R(4, 3), R(8, 3)}):
                oracle = list(_endpoint_boxes(x, m))
                tolerances = sorted({R(0), R(1, 5), R(3, 4)} |
                                    {abs(v) for _, _, l, h in oracle for v in (l, h)})
                for e in tolerances+[inf]:
                    fit = exact_fit(x, m, e)
                    optimum = min((width, a, abs(max(lo, min(R(0), hi))))
                                  for width, a, lo, hi in oracle
                                  if lo <= e and hi >= -e)
                    assert (fit.width, fit.a, abs(fit.tilt)) == optimum
                    assert abs(fit.tilt) <= e
                    _verify_global(x, m, fit)
                    if m.denominator == 1:
                        integer += 1
                    else:
                        fractional += 1
    # An exact boundary. Floating arithmetic evaluates 8/3-28/6 < -2.
    f = exact_fit([0, 1, 2, 5, 8, 12], 3, 2)
    assert (f.a, f.b, f.tilt) == (1, 5, -2)
    # Fractional balance need not give ordinary balance, even when k is integer.
    f = exact_fit([0, 1, 2, 10], 2, 0)
    assert (f.a, f.b, f.tilt) == (1, 10, 0)
    assert R(1+2+10, 3) != R(13, 4)
    print(f"Primal-dual identity and exhaustive endpoint search passed on "
          f"{integer} integer and {fractional} noninteger-mass cases.")
    print("Exact-boundary and closed-mean counterexamples passed.")


def test_ladder():
    """Check a finite-horizon ballot identity for the strict active limit.

    Positive and negative steps are labels for the two Poisson clocks.
    N counts positives before the walk reaches -1. For h>=1, P(N>=h)
    also equals the probability the first h positive arrivals precede
    their corresponding negative arrivals. Agreement at finite h does
    not prove the separate weak convergence assertion.
    """
    for p in (R(1, 7), R(1, 4), R(2, 5), R(49, 100)):
        q = 1-p
        tail = R(1)
        for h in range(1, 41):
            l = h-1
            tail -= R(comb(2*l, l), l+1)*p**l*q**(l+1)
            # Ballot paths with h-1 positives and j negatives before
            # the hth positive, staying weakly nonnegative throughout.
            race = sum((comb(h-1+j, j) - (comb(h-1+j, j-1) if j else 0))
                       *p**h*q**j for j in range(h))
            assert race == tail
    print("Exact ballot identity passed for 4 drift levels and 40 horizons.")


if __name__ == "__main__":
    test_hulls()
    test_ladder()
