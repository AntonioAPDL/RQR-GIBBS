"""Stage 2. Rational enumeration, then a diagnostic of the 1/n band law.

Run python empirical.py (NumPy for the simulation), or --exact-only (stdlib).
No imports from the article or the stage 1 solvers. All masses refer to rows.
"""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import ceil, log
import sys


def candidates(x, m):
    """Generate the knots and interpolate the zero. Ties can repeat both."""
    n = len(x)
    mu = Q(sum(x), n)
    knots = sorted({j + r for j in range(n + 1) for r in (Q(0), -m)
                    if 0 <= j + r <= n - m})

    def at(t):
        w = tuple(max(Q(0), min(i + 1, t + m) - max(i, t)) for i in range(n))
        a, b = x[int(t)], x[ceil(t + m) - 1]
        d = sum(y * z for y, z in zip(x, w)) / m - mu
        return (b - a, a, abs(d), d, w)

    last = None
    for t in knots:
        z = at(t)
        if last is not None and d < 0 < z[3]:
            yield at(last - d * (t - last) / (z[3] - d))
        yield z
        d, last = z[3], t


def boxes(x, m):
    """Independent all-pairs endpoint oracle. Allow zero endpoint allocation."""
    values = sorted(set(x))
    mu = Q(sum(x), len(x))
    for i, a in enumerate(values):
        if x.count(a) >= m:
            yield 0, a, a - mu, a - mu
        for b in values[i + 1:]:
            mid = [v for v in x if a < v < b]
            r = m - len(mid)
            u = min(r, x.count(a))
            v = max(0, r - x.count(b))
            if u < v:
                continue
            base = sum(mid) + r * b
            yield b - a, a, (base + u * (a - b)) / m - mu, (base + v * (a - b)) / m - mu


def blocks(x, m):
    """Every closed interval with endpoints on the support and count >= m."""
    values = sorted(set(x))
    mu = Q(sum(x), len(x))
    for i, a in enumerate(values):
        for b in values[i:]:
            inside = [v for v in x if a <= v <= b]
            if len(inside) >= m:
                yield b - a, a, abs(Q(sum(inside), len(inside)) - mu), len(inside)


def dual_vertices(x, m, d):
    """Enumerate all two-equality LP vertices over the aggregate atom masses."""
    z = sorted(set(x))
    y = m * (Q(sum(x), len(x)) + d)
    cap = [x.count(v) for v in z]
    if len(z) == 1:
        assert y == m * z[0]
        yield m * z[0] ** 2, (m,)
        return
    for i, a in enumerate(z):
        for j in range(i + 1, len(z)):
            b = z[j]
            other = [l for l in range(len(z)) if l not in (i, j)]
            for bound in product(*[(0, cap[l]) for l in other]):
                w = [0] * len(z)
                for l, wl in zip(other, bound):
                    w[l] = wl
                mass = m - sum(w)
                moment = y - sum(wl * xl for wl, xl in zip(w, z))
                w[i] = (mass * b - moment) / (b - a)
                w[j] = mass - w[i]
                if 0 <= w[i] <= cap[i] and 0 <= w[j] <= cap[j]:
                    yield sum(wl * xl ** 2 for wl, xl in zip(w, z)), tuple(w)


def verify(x, m, z):
    width, a, _, d, w = z
    b = a + width if width else a + Q(1, 2)  # distinct roots even for a singleton
    n = len(x)
    mu = Q(sum(x), n)
    q = m / n
    mu_w = sum(wi * v for wi, v in zip(w, x)) / m
    assert sum(w) == m and mu_w == mu + d
    atom_w = tuple(sum(wi for wi, v in zip(w, x) if v == y) for y in sorted(set(x)))
    vertices = set(dual_vertices(x, m, d))
    opt = min(v for v, _ in vertices)
    assert [u for v, u in vertices if v == opt] == [atom_w]
    res = [(v - a) * (v - b) for v in x]
    obj = sum(max(q * r, (q - 1) * r) for r in res) - m * d * (a + b - 2 * mu)
    assert obj == q * sum(v * v for v in x) + 2 * m * d * mu - opt


def exact():
    counts = dict(designs=0, candidates=0, bands=0, integer_distinct=0, finite_C=0)
    for n in range(3, 7):
        for x in combinations_with_replacement(range(6), n):
            for m in [Q(j, 2) for j in range(3, 2 * n + 1)] + [Q(4, 3)]:
                counts['designs'] += 1
                cand = list(candidates(x, m))
                box = list(boxes(x, m))
                ordinary = list(blocks(x, m))
                for z in cand:
                    verify(x, m, z)
                    counts['candidates'] += 1
                edges = sorted({Q(0)} | {z[2] for z in cand + ordinary}
                               | {abs(z) for _, _, lo, hi in box for z in (lo, hi)})
                for e in edges + [(a + b) / 2 for a, b in zip(edges, edges[1:])]:
                    A = min(z[:3] for z in cand if z[2] <= e)
                    oracle = min((w, a, max(0, lo, -hi))
                                 for w, a, lo, hi in box if lo <= e and hi >= -e)
                    assert A == oracle, (x, m, e, A, oracle)
                    B = min((w, a) for w, a, d, k in ordinary if d <= e)
                    C = [(w, a) for w, a, d, k in ordinary if d <= e and k == ceil(m)]
                    assert A[0] <= B[0]
                    counts['bands'] += 1
                    if m.denominator == 1 and len(set(x)) == n:
                        counts['integer_distinct'] += 1
                        if C:
                            assert A[:2] == B == min(C)
                            counts['finite_C'] += 1
                        else:
                            assert 2 * m * e < x[-1] - x[0]
                            # With no feasible k-block every B candidate contains A.
                            assert all(a <= A[1] and a + w >= sum(A[:2])
                                       for w, a, d, k in ordinary if d <= e)
    print("rational checks", counts)
    for x, m, e, expected in [
            ((0, 0, 1, 4, 5), Q(2), Q(3, 2), (1, 3, 3)),
            ((0, 1, 3), Q(3, 2), Q(2, 3), (1, 2, 2)),
            ((0, 1, 2, 10), Q(2), Q(1, 10), (9, 10, None)),
            ((-100, 0, 1, 2, Q(203, 2)), Q(2), Q(1, 20), (2, Q(403, 2), None))]:
        A = min(w for w, _, d, _, _ in candidates(x, m) if d <= e)
        B = min(w for w, _, d, _ in blocks(x, m) if d <= e)
        C = min((w for w, _, d, k in blocks(x, m) if d <= e and k == ceil(m)),
                default=None)
        assert (A, B, C) == expected
    print("four exceptional designs passed")


def arc_length(theta, t, d):
    """Length of a union of arcs, each of radius t, on the unit circle."""
    centers = sorted((j * theta) % 1 for j in range(d + 1))
    return sum(min(2 * t, b - a)
               for a, b in zip(centers, centers[1:] + [1 + centers[0]]))


def simulate(reps=4000, t=.12, c=.8):
    import numpy as np
    print("law n w theta P(C) P(A<B) P(M<=1) P(M<=4) KS(lambda)")
    for i, law in enumerate(('uniform', 'exp')):
        if law == 'uniform':
            w = c
            theta = .5
        else:
            # p = 1-u, p log p = (p-c) log(p-c) at the exponential MPI.
            lo, hi = c, 1.
            for _ in range(48):
                p = (lo + hi) / 2
                if p * log(p) > (p - c) * log(p - c):
                    hi = p
                else:
                    lo = p
            w = log(p / (p - c))
            theta = (-log(p - c) - 1) / w
        theory = [min(1, 2 * t), max(0, theta - 2*t) + max(0, 1-theta - 2*t),
                  arc_length(theta, t, 1), arc_length(theta, t, 4)]
        print(law, "limit", "%.5f %.5f" % (w, theta), *["%.5f" % y for y in theory])
        for n in (200, 2000, 10000):
            k = int(c * n)
            e = t * w / (c * n)
            rng = np.random.default_rng(3512839 + 10 * n + i)
            sums = np.zeros(4)
            phase = []
            for start in range(0, reps, 50):
                size = min(50, reps - start)
                draw = rng.random if i == 0 else rng.exponential
                x = np.sort(draw(size=(size, n)))
                prefix = np.column_stack((np.zeros(size), np.cumsum(x, axis=1)))
                mu = prefix[:, -1:] / n
                hits = []
                for d in range(5):
                    j = k + d
                    D = (prefix[:, j:] - prefix[:, :-j]) / j - mu
                    hits.append((abs(D) <= e).any(axis=1))
                    if d == 0:
                        crossing = (D < 0).sum(axis=1) - 1
                        ix = np.arange(size)
                        v = D[ix, crossing]
                        phase.extend(-v / (D[ix, crossing+1] - v))
                    if d == 1:
                        gap = ~hits[0] & (abs(D[ix, crossing]) > e)
                sums += np.sum([hits[0], gap, hits[0] | hits[1], np.any(hits, axis=0)], axis=1)
            ordered = np.sort(phase)
            assert ordered[0] >= 0 and ordered[-1] <= 1
            diff = ordered - np.arange(reps) / reps
            ks = max(diff.max(), 1 / reps - diff.min())
            print(law, n, "%.5f %.5f" % (w, theta),
                  *["%.5f" % y for y in [*list(sums / reps), ks]])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to preserve exact assertions")
    exact()
    if '--exact-only' not in sys.argv:
        simulate()
