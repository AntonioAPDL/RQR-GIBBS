"""Deterministic examples for the Stage 9 asymptotic appendix."""
from math import exp, expm1, log1p, isclose
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri

C, H, T = .90, .625, .25


def truncated_exponential(rate):
    """Population width optimum is at the negative edge by convexity of Q."""
    b = .02
    z = -expm1(-rate)
    q = lambda u: -log1p(-z*u)/rate
    # Primitive of Q, zero at u=0.
    G = lambda u: u/rate - (1-z*u)*q(u)/z
    mu = G(1.)
    d = lambda u: (G(u+C)-G(u))/C-mu
    assert d(0) < -b < b < d(1-C)
    coeff = []
    for sign in [-1, 1]:
        p = brentq(lambda u: d(u)-sign*b, 0., 1.-C, xtol=1e-15)
        l, r = q(p), q(p+C)
        f = lambda x: rate*exp(-rate*x)/z
        assert abs(quad(f, l, r)[0]-C) < 1.e-12
        assert abs(quad(lambda x: x*f(x),l,r)[0]/C-mu-sign*b) < 1.e-12
        assert f(l) > f(r)
        coeff.append(T*b-sign*H*(l+r-2*mu))
        if sign == -1:
            first = T*b+H*abs(l+r-2*mu)
    return [*coeff, max(coeff), first]


def heavy_tail():
    def shifts(alpha):
        mu = alpha/(alpha-1)
        return mu*((1-(1-C)**(1-1/alpha))/C-1), mu*(C**(-1/alpha)-1)
    lo, hi = shifts(2.5), shifts(2.4)
    assert hi[0] < lo[0] < -.27
    assert .071 < lo[1] < hi[1] < .077
    assert .279-.077 > .2 > H*.287/C
    assert ndtri(.95)*.279 > .25 > .287-.05
    print('Pareto endpoint shifts and leverage bounds passed')


def local():
    z = 2.587541688619428
    target = .95
    t0 = ndtri(target/ndtr(z))
    r0 = ndtri(.5*(1+target/ndtr(z)))
    assert t0 < r0
    for r in (0., 1., t0, 1.8, r0, 2.15, 2.5, 3.):
        joint = lambda u: ndtr(z)*(ndtr(r+u)+ndtr(r-u)-1)
        a = max(0.,r-t0)
        assert joint(a) < target
        if a > 0.:
            assert isclose(joint(a),target-ndtr(z)*ndtr(t0-2*r),abs_tol=1.e-14)
        if r <= r0:
            assert joint(0.) <= target+1.e-14
        else:
            u = brentq(lambda x: joint(x)-target,0.,r)
            assert 0 < u < a and isclose(joint(u),target,abs_tol=1.e-12)
    print('MPI local probability checks passed')


if __name__ == '__main__':
    for rate, expected in [(.10,[-.01160,-.02847,-.01160,.02160]),
                           (.50,[.02104,-.06274,.02104,.02104])]:
        actual = truncated_exponential(rate)
        assert [round(v,5) for v in actual] == expected
        print('Truncated exponential',rate,actual)
    heavy_tail()
    local()
