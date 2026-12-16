"""Numerical MPI moments and local thresholds for the prespecified populations."""
import csv
import io
import sys
from argparse import ArgumentParser
from math import sqrt, exp, inf, pi, log
from pathlib import Path
from scipy.integrate import quad
from scipy.special import ndtri, ndtr
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE/'stage5-implementation/stress'))
from transfer_laws import BASE as LAWS, Q, X, P, MQ, moments, score
from model import Z as SCAN_Z

C = .90
GAMMA = .95
KEYS = ('LN', 'Matched', 'stretch', 'EXP', 'Normal')


def phi(t):
    return exp(-.5*t*t)/sqrt(2*pi)


def quant(key, u):
    if key == 'Normal':
        return ndtri(u)
    if key == 'stretch':
        x = X.q(u)
        return x+2*max(0, x-Q)
    return LAWS[key].q(u)


def qprime(key, u):
    if key == 'Normal':
        return 1/phi(ndtri(u))
    if key == 'EXP':
        return 1/(1-u)
    F = X if key == 'stretch' else LAWS[key]
    t = ndtri(u*ndtr(F.t))
    jac = 3 if key == 'stretch' and u > P else 1
    return jac*F.q(u)*F.h*ndtr(F.t)/phi(t)


def raw2(key, y):
    if key == 'Normal':
        return ndtr(y)-y*phi(y)
    if key != 'stretch':
        return LAWS[key].m(y, 2)
    if y <= Q:
        return X.m(y, 2)
    x = Q+(y-Q)/3
    return (X.m(Q, 2)+9*(X.m(x, 2)-X.m(Q, 2))
            -12*Q*(X.m(x)-MQ)+4*Q**2*(X.cdf(x)-P))


def analytic(key):
    label = key if key != 'Normal' else 'normal'
    mu, sd = moments(label)

    def tilted(u):
        return score(label, quant(key, u+C))[1]-score(label, quant(key, u))[1]

    u = brentq(tilted, 1e-10, 1-C-1e-10, xtol=1e-16)
    a, b = quant(key, u), quant(key, u+C)
    l, h = score(label, a), score(label, b)
    assert abs(h[0]-l[0]-C) < 1e-12 and abs(tilted(u)) < 1e-11
    inside = raw2(key, b)-raw2(key, a)-C*mu**2
    v = sqrt(sd**2 + ((1/C-1)**2-1)*inside)
    slope = qprime(key, u+C)-qprime(key, u)
    if key == 'Normal':
        assert abs(slope) < 1e-10
        slope = 0.
    else:
        assert slope > 0
    return dict(law=key, v=v, sd=sd, mu=mu, v_over_sd=v/sd, u=u,
                lo=a, hi=b, width=b-a, slope=slope, D_slope=(b-a)/C)


def integrate(f, a, b):
    value, err = quad(f, a, b, epsabs=3e-13, epsrel=3e-13, limit=200)
    assert err < 1e-10*(1+abs(value))
    return value


def near(x, y, tol=1e-10):
    assert abs(x-y) < tol*max(1., abs(y)), (x, y)


def thresholds():
    a = sqrt((2*C-1)/(2*C))
    b = 1/sqrt(2*C)
    prob = lambda z: integrate(lambda t: 2*t*t*phi(t)*ndtr((z-b*t)/a), 0., inf)
    z = brentq(lambda z: prob(z)-GAMMA, 1., 5., xtol=1e-15)
    near(z, SCAN_Z, 1e-11)
    z = SCAN_Z  # synchronize downstream calculations with earlier stages
    m = lambda r: ndtr(z)*(2*ndtr(r)-1)
    o = lambda r: ndtr(z)*(ndtr(r)+ndtr(2*r)-1)
    r0 = ndtri((1+GAMMA/ndtr(z))/2)
    r1 = brentq(lambda r: o(r)-GAMMA, 0., 4., xtol=1e-15)
    for f, xmax, target in [(m, 1, r0), (o, 2, r1)]:
        val = lambda r: integrate(phi, -inf, z)*integrate(phi, -r, xmax*r)
        for r in (0., .01, 1.5, r1, 1.85, r0, 2.5, 10.):
            near(val(r), f(r))
        root = brentq(lambda r: val(r)-GAMMA, 1., 3., xtol=1e-14)
        near(root, target, 1e-12)
    assert m(r1) < GAMMA < o(r0) and r1 < r0
    return dict(z=z, Phi_z=ndtr(z), r_oracle=r1, r_minimax=r0,
                M_at_oracle=m(r1), O_at_minimax=o(r0), ratio2=(r0/r1)**2)


def rows():
    limits = thresholds()
    for key in KEYS:
        row = analytic(key)
        row.update(limits)
        if key == 'Normal':
            for k in ['r_oracle', 'M_at_oracle', 'O_at_minimax', 'ratio2']:
                row[k] = ''
        e = .50 if key == 'stretch' else .05*row['sd']
        r = sqrt(500)*e/row['v']
        M = ndtr(SCAN_Z)*(2*ndtr(r)-1)
        O = ndtr(SCAN_Z)*(ndtr(2*r)+ndtr(r)-1)
        row.update(e500=e,r500=r,M500=M,O500=O if row['slope'] else '')
        yield row


def table():
    result = list(rows())
    fp = io.StringIO()
    writer = csv.DictWriter(fp, fieldnames=result[0].keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerows(result)
    return fp.getvalue()


def latent_check(row):
    """Independent quadrature of the original variables and of the squared score."""
    key = row['law']
    if key == 'EXP':
        lo, hi = 0., 100.
        weight = lambda x: exp(-x)
        y = lambda x: x
        rank = lambda u: -log(1-u)
        cuts = [2., 4., 8., 20., 40., 70.]
    else:
        lo, hi = -16., (3.5 if key == 'Matched' else 16.)
        norm = integrate(phi, lo, hi)
        weight = lambda x: phi(x)/norm
        rank = lambda u: ndtri(u*norm)
        hinge = ndtri(.99)
        cuts = [-8., -4., 0., 1., 2., hinge, 3., 4., 6., 8., 12.]
        if key == 'Normal':
            y = lambda x: x
        elif key == 'stretch':
            y = lambda x: exp(1.25*x)+2*max(exp(1.25*x)-exp(1.25*hinge), 0.)
        else:
            h = LAWS['Matched'].h if key == 'Matched' else 1.25
            y = lambda x: exp(h*x)

    def moment(f, lower=lo, upper=hi):
        knots = [lower]+[x for x in cuts if lower < x < upper]+[upper]
        return sum(integrate(lambda t: f(y(t))*weight(t), left, right)
                   for left, right in zip(knots, knots[1:]))

    one = lambda x: 1.
    mu = moment(lambda x: x)
    centered = lambda x: x-mu
    square = lambda x: (x-mu)**2
    sd = sqrt(moment(square))
    near(moment(one), 1.)
    near(mu, row['mu'])
    near(sd, row['sd'])
    if key in ('LN','Matched'):
        skew = moment(lambda x: (x-mu)**3)/sd**3
        near(skew, LAWS['LN'].skew)
    # Re-solve the mean condition in latent coordinates.
    balance = lambda u: moment(centered, rank(u), rank(u+C))
    u = brentq(balance, .001, .0999, xtol=1e-16)
    left, right = rank(u), rank(u+C)
    near(moment(one, left, right), C)
    near(balance(u), 0.)
    near(u, row['u'])
    near(y(left), row['lo'])
    near(y(right), row['hi'])
    # The displacement score equals -(Y-mu) outside and (1/C-1)(Y-mu) inside.
    v = sqrt(moment(square, lo, left)
             + moment(lambda x: ((1/C-1)*(x-mu))**2, left, right)
             + moment(square, right, hi))
    near(v, row['v'])
    cross = C*moment(centered, lo, left)+(1-C)*(1/C-1)*balance(u)+C*moment(centered, right, hi)
    near(cross, 0.)
    width = lambda p: y(rank(p+C))-y(rank(p))
    # Four-point finite differences in rank space.
    for f, target in [(width, row['slope']), (lambda p: balance(p)/C, row['D_slope'])]:
        d = 1.e-6
        estimate = (8*(f(u+d)-f(u-d))-(f(u+2*d)-f(u-2*d)))/(12*d)
        near(estimate, target, 5.e-9)


def main(write=False):
    for row in rows():
        latent_check(row)
    path = HERE/'scales.csv'
    if write:
        path.write_text(table())
    else:
        assert path.read_text() == table()
    print("Checked MPI endpoints, score scales, slopes, and Gaussian thresholds for five populations.")


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--write', action='store_true')
    main(parser.parse_args().write)
