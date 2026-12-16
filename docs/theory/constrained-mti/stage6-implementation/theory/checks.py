"""Deterministic checks for the Stage 6 expansion. No simulation streams."""
from argparse import ArgumentParser
from csv import DictReader
from math import exp, inf, log, pi, sqrt
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gammainc, ndtr, ndtri

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE / "stage4-implementation/theory"))
from limits import C, DISTS, GAMMA, T0, Z, scale
from model import Scan, studentized_t


def phi(x):
    return exp(-0.5*x*x) / sqrt(2*pi)


def integral(f, a, b):
    val, err = quad(f, a, b, epsabs=1e-12, epsrel=1e-12, limit=180)
    assert err < 1e-9
    return val


def root(f, a, b):
    assert f(a) <= 0 <= f(b)
    t = brentq(f, a, b, xtol=2e-14)
    assert abs(f(t)) < 1e-11
    return t


def close(a, b, tol=2e-10):
    assert abs(a-b) < tol * max(1., abs(b)), (a, b)


def scan_threshold():
    # Integrate the scan convolution once over the chi and once over the normal.
    a = sqrt((2*C-1)/(2*C))
    b = 1/sqrt(2*C)
    f = lambda z: integral(lambda x: 2*x*x*phi(x)*ndtr((z-b*x)/a), 0, inf)
    h = lambda z: integral(lambda x: phi(x)*gammainc(1.5, 0.5*((z-a*x)/b)**2), -inf, z/a)
    z1 = root(lambda z: f(z)-GAMMA, 1, 5)
    z2 = root(lambda z: h(z)-GAMMA, 1, 5)
    close(z1, z2)
    close(z1, Z)
    close(ndtri(GAMMA / ndtr(z1)), T0)


def gaussian(r):
    s = sqrt(1-r*r)
    # Φ₂ by both orders of conditioning. Transform X to split the root of
    # t-rX explicitly when r is near one (the second conditional is smooth
    # over t below Z in our design).
    def g(t):
        u = min(Z, t/r) if r else Z
        f = lambda x: phi(x)*ndtr((t-r*x)/s)
        breaks = [-inf] + sorted(set(x for x in (u-10*s, u, u+10*s) if -12 < x < Z)) + [Z]
        return sum(integral(f, a, b) for a, b in zip(breaks, breaks[1:]))

    dg = lambda t: phi(t)*ndtr((Z-r*t)/s)
    h = lambda t: integral(dg, -inf, t)
    tau = root(lambda t: g(t)-GAMMA, 1.5, 2.)
    close(tau, root(lambda t: h(t)-GAMMA, 1.5, 2.))
    close(tau, studentized_t(r))
    assert ndtri(GAMMA)-1e-12 <= tau <= T0+1e-12
    # Supporting line, with separate endpoint and centered finite differences.
    close((g(tau+1e-5)-g(tau-1e-5))/2e-5, dg(tau), 1e-8)
    for x in [0., .25, 1., tau-.1, tau, tau+.1, 2., 4.]:
        assert g(x) <= GAMMA + dg(tau)*(x-tau) + 1e-11
    return tau, g, dg


def constants():
    old = {}
    with (BASE / 'stage5-implementation/theory/local.csv').open() as f:
        for row in DictReader(f):
            if row['menu'] == 'full' and float(row['target']) == GAMMA:
                old[row['law']] = row
    lines = ['law,z,t0,rho,tau,slope,A_sd,common_success,oracle_sd,guard_gap_sd,'
             'plug_gain_sd,residual_sd,fraction,loose_fraction,shell_limit']
    for name, law in DISTS.items():
        v, rho, wd = scale(law)
        a, b, _ = law.oracle(C)
        # Local derivative of width with respect to retained mean, independently
        # computed as a ratio of finite differences along the probability scale.
        u = law.cdf(a)
        def wd_pair(r):
            lo, hi = law.q(r), law.q(r+C)
            return np.array([hi-lo, (law.m(hi)-law.m(lo))/C])
        step = min(2e-6, .002*min(u, 1-C-u))
        p, q = wd_pair(u+step) - wd_pair(u-step)
        close(p/q, wd, 1e-6)
        A = v * wd / law.sd
        tau, g, dg = gaussian(rho)
        # Direct truncated moment vs integrated CDF dual.
        oracle = A*integral(lambda t: t*dg(t), 0., tau)
        close(oracle, A*(tau*GAMMA - integral(g, 0., tau)))
        close(oracle, float(old[name]['increment_sqrt_n_over_sigma']))
        close(A, float(old[name]['A_over_sigma']))
        gap = A*T0 - oracle
        gain = A*(T0 - tau)
        loose = A*(T0-ndtri(GAMMA))/gap
        assert 0 < gain/gap < loose < .034
        vals = [Z, T0, rho, tau, dg(tau), A, g(T0), oracle, gap,
                gain, gap-gain, gain/gap, loose, A*law.sd*tau/(b-a)]
        lines.append(name + ',' + ','.join(f'{x:.10f}' for x in vals))
    return '\n'.join(lines)+'\n'


def pareto():
    # Quantile fixtures reflecting the conditional outlier construction in §4.
    n, k, e = 5000, 4555, .10
    for alpha in (2.1, 2.25, 2.5):
        mu = alpha / (alpha-1)
        dmax = mu * (C**(-1/alpha)-1)
        dmin = mu * (1-(1-C)**(1-1/alpha))/C - mu
        assert dmin < -e < 0 < dmax
        for frac in (.65, .75, .85):
            a = dmax + frac*e
            assert e/ndtri(GAMMA) < a < dmax + e
            x = np.r_[(1-(np.arange(n-1)+.5)/(n-1))**(-1/alpha), n*a]
            for y in (x, -x):
                s = Scan(y, k)
                raw = s.select(e)
                v = s.influence(raw)
                rho = min(1-1/n, C*abs(s.shift(raw))/sqrt(C*(1-C))/v)
                assert e - studentized_t(rho)*v/sqrt(n) < 0
                inside = lambda ij: n*a in abs(s.x[ij[0]:ij[1]+1])
                assert not inside(raw) and inside(s.select(0))
                width = lambda ij: s.x[ij[1]]-s.x[ij[0]]
                assert width(s.select(0)) - width(raw) > n*a/2
    print("18 reflected Pareto fixtures passed.")


def main(write):
    scan_threshold()
    rgrid = [0., .01, .2, .5, .8, .95, .99, .999, .9999, .99999, .999999, 1-1e-9]
    assert np.max(np.diff([gaussian(r)[0] for r in rgrid])) < 1e-11
    pareto()
    text = constants()
    file = HERE / "constants.csv"
    if write:
        file.write_text(text)
    else:
        assert file.read_text() == text
    print("Checked scan, 12 correlations and 4 laws by independent integrations.")


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--write', action='store_true')
    main(parser.parse_args().write)
