"""Rational checks of the proof examples, independent of the mode solvers."""
from fractions import Fraction as Q
from itertools import combinations, product


def check_loss(x, k, lwr, upr):
    q = Q(k, len(x))
    residual = [(y-lwr)*(y-upr) for y in x]
    return sum(q*r + max(0, -r) for r in residual)


def check_weights(x, l, d, t, roots, weights, derivative):
    # Penalty h(L+U)-t*LU. The derivative argument is h'(L+U).
    a, b = roots
    assert a < b
    for xi, p in zip(x, weights, strict=True):
        assert 0 <= p <= 1
        if xi not in roots:
            assert p == int(a < xi < b)
    assert sum(weights) == l - t
    assert sum(y*p for y, p in zip(x, weights)) + derivative == l*(sum(x)/len(x) + d)


def gaussian():
    x = list(map(Q, range(10, 14)))
    rows = [(2, Q(1, 4), 0, (8, 11), (1, Q(3, 4), 0, 0)),
            (Q(9, 4), Q(1, 4), 0, (Q(17, 2), 11), (1, 1, 0, 0)),
            (Q(9, 4), Q(1, 4), Q(23, 18), (11, 12), (0, 1, 1, 0))]
    for t in (Q(1, 7), Q(1, 100), Q(1, 10**9)):
        rows.append((2, t, 0, (10, 12), (5*t, 1, 1-6*t, 0)))
    for l, t, d, roots, weights in rows:
        for shift in [0, -11, 10**10]:
            a, b = [u + shift for u in roots]
            check_weights([u+shift for u in x], l, d, t, (a, b), weights,
                          t*(a+b-shift))
    assert (x[3]+x[2]+x[1]/4)/Q(9, 4) - sum(x)/4 == Q(5, 6)
    # At fixed input an untrimmed mode set contains the k+2 case.
    for pair in [(0, 3), (1, 2)]:
        check_weights([Q(i) for i in range(4)], Q(9, 4), Q(1, 6), Q(1, 4),
                      pair, (0, 1, 1, 0), Q(3, 4))
    return len(rows)*3 + 2


def mpi_limits():
    # Nested pairs with an outward step size of 1/(2r).
    count = 0
    for n in range(4, 16):
        for k in range(2, n-1):
            r = n-k-1
            larger = 1+Q(1, 2*r)
            for upper, other in [(larger, 1), (1, larger)]:
                for eps in (Q(1, 100), Q(1, 10**8), Q(0)):
                    inward = upper > other
                    middle = [Q(i, 100*n*k) for i in range(1, k)]
                    if not inward:
                        middle = [upper-y for y in reversed(middle)]
                    beta = eps if inward else 1-eps
                    avg = (sum(middle)+beta*upper)/k
                    outside = (n*avg - sum(middle) - upper)/r
                    tail = [outside + Q(2*i+1-r, 100*r*r) for i in range(r)]
                    assert max(tail) < 0 if inward else min(tail) > larger
                    x = tail + [Q(0)] + middle + [Q(upper)]
                    assert len(set(x)) == len(x) == n
                    assert sum(x) == n*avg
                    weights = [0]*r + [1-beta] + [1]*(k-1) + [beta]
                    check_weights(x, k, 0, 0, (0, upper), weights, 0)
                    gap = check_loss(x, k, 0, other) - check_loss(x, k, 0, upper)
                    assert gap >= 0 and (gap == 0) == (eps == 0)
                    count += 1
    return count


def sum_bands():
    # Smooth strict and smooth non-strict convex h with proper priors.
    t = Q(1, 4)
    derivatives = [lambda s: s**3 + t*s,
                   lambda s: max(s-3, 0)**3 - max(-s-3, 0)**3]
    count = 0
    for x, k, hp in product(combinations(map(Q, range(-3, 4)), 5),
                            (2, 3, 4), derivatives):
        n = len(x)
        mu = sum(x)/n
        last = None
        for j in range(n-k+1):
            moment = sum(x[j:j+k])
            w = [0]*j + [1]*k + [0]*(n-j-k)
            left = x[j-1] if j else x[0]-1000
            right = x[j+k] if j+k < n else x[-1]+1000
            inputs = []
            for a, b in [(left, x[j+k-1]), (x[j], x[j+k-1]), (x[j], right)]:
                inp = (moment+hp(a+b))/(k+t)-mu
                check_weights(x, k+t, inp, t, (a, b), w, hp(a+b))
                inputs.append(inp)
            assert inputs == sorted(inputs)
            if last is not None:
                assert inputs[0] == last
            if j < n-k:
                slope = x[j+k]-x[j]
                s = x[j]+x[j+k]
                segment = [(moment+u*slope+hp(s))/(k+t)-mu
                           for u in (0, Q(1, 2), 1)]
                assert inputs[2] == segment[0] < segment[1] < segment[2]
                last = segment[2]
            count += 1
    return count


if __name__ == "__main__":
    print("Gaussian witnesses", gaussian())
    print("Zero-tilt nested comparisons", mpi_limits())
    print("Transformed knot bands", sum_bands())
