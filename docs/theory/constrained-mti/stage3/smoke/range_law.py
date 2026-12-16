"""Integrate content and mean success when the count forces the sample range."""
import numpy as np
import pandas as pd
from scipy.special import roots_legendre
from scipy.optimize import brentq
from laws import HERE,Law,design

E = .1

def primitive(law,t):
    """Integral of the standardized quantile from 0 to t."""
    v = np.asarray(t)
    mid = (v>0)&(v<1)
    out = law.stats(law.q(np.where(mid,v,.5)))[-1]
    return np.where(mid,out,0.)


def interval(law,p):
    """Conditional on uniform span p, measure of admissible starts."""
    def shift(u):
        return (primitive(law,u+p)-primitive(law,u))/p
    left = shift(0)
    right = shift(1-p)
    def root(target):
        mask = (left<target)&(right>target)
        # Saturated endpoints do not need inversion.
        total = np.where(left>=target,0.,1-p)
        if mask.any():
            lo = np.zeros(mask.sum())
            length = p[mask]
            hi = 1-length
            for _ in range(50):
                u = (lo+hi)/2
                smaller = primitive(law,u+length)-primitive(law,u) < length*target
                lo = np.where(smaller,u,lo)
                hi = np.where(smaller,hi,u)
            total[mask] = (lo+hi)/2
        return total
    lower = root(-E)
    upper = 1-p-root(E)
    ok = (1-p)-lower-upper
    assert np.min(ok)>=-1e-14
    return np.stack([lower,upper,ok],axis=-1)


def integrate(law,n,c,order):
    # Split where either boundary crosses the respective allowed shift.
    h = lambda p:-primitive(law,p)/p-E
    g = lambda p:-primitive(law,1-p)/p-E
    breaks = sorted([c,1]+[brentq(f,c,1,xtol=1e-14) for f in (h,g) if f(c)>0])
    t,w = roots_legendre(order)
    result = np.zeros(3)
    for a,b in zip(breaks,breaks[1:]):
        if (b-a)<1e-15:
            continue
        p = (b-a)*t/2+(a+b)/2
        weight = w*(b-a)/2*n*(n-1)*p**(n-2)
        result += weight @ interval(law,p)
    return result


def uniform_check():
    class Uniform:
        @staticmethod
        def q(u):
            return np.sqrt(12)*(u-.5)
        @staticmethod
        def stats(x):
            u = x/np.sqrt(12)+.5
            return u,1-u,np.sqrt(3)*u*(u-1)

    radius = 2*E/np.sqrt(12)
    for n,c in [(50,.90),(100,.95),(500,.99)]:
        d = max(c,1-radius)
        high = 1-d**n-n*(1-d)*d**(n-1)
        exact = high+n*radius*(d**(n-1)-c**(n-1))
        assert abs(integrate(Uniform(),n,c,96)[2]-exact)<1.e-12


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    dest = parser.parse_args().out
    dest.mkdir(exist_ok=True, parents=True)
    uniform_check()
    tab = design()
    rows = []
    for row in tab[tab.n==tab.k].itertuples():
        law = Law(row.law_id)
        n,c = row.n,row.content
        expected = 1-c**n-n*(1-c)*c**(n-1)
        prev = integrate(law,n,c,48)
        vals = integrate(law,n,c,96)
        err = float(max(abs(prev-vals)))
        assert abs(vals.sum()-expected)<1.e-10 and err<1.e-8, (law.key,vals,err)
        rows.append([row.panel,law.key,n,c,E,expected,*vals,err])
    out = pd.DataFrame(rows, columns=['panel','law_id','n','content','e','mass',
                                      'mass_low','mass_high','joint','order_delta'])
    out.to_csv(dest/'range.csv', index=False, float_format='%.11g')
    print(out.to_string(index=False))
