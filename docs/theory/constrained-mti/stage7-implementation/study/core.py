"""Complete MTI path. Distinct binary64 responses, supplied count and absolute tolerance."""
from pathlib import Path
from fractions import Fraction
from math import sqrt, isfinite, inf
from itertools import groupby
import sys
import numpy as np
from scipy.special import ndtr,ndtri
from scipy.optimize import brentq
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'stage5-implementation/stress'))
from transfer_laws import score, moments
from model import Scan, Z, T0, studentized_t, required
P0=.95/ndtr(Z)
R0=ndtri(.5*(1+P0))
RO=brentq(lambda r: ndtr(r)+ndtr(2*r)-1-P0,1.,3.,xtol=1e-14)

def profile(s):
    """Strict improvements in (width,start), with exact first allowances."""
    d=s.k*s.n*s.den
    i,j=s.select(0.)
    best=(s.z[j]-s.z[i],i)
    out=[(Fraction(0),(i,j))]
    for r,items in groupby(sorted((abs(b),i) for i,b in enumerate(s.res) if b),lambda p:p[0]):
        key=min((s.widths[i],i) for _,i in items)
        if key<best:
            best=key
            i=key[1]
            out.append((Fraction(r,d),(i,i+s.k-1)))
    assert out[-1][1]==s.select()
    return out

def critical(path,mass,disp,c=.9):
    """Supply Fractions for exact populations. An empty minimum is infinite."""
    return min((max(t,abs(d)) for (t,_),p,d in zip(path,mass,disp,strict=True)
                if p>=c),default=inf)

def adjusted(e,n,v):
    r=sqrt(n)*e/v
    if r<=R0: return 0.
    # Solve in the inward correction, avoiding an unstable root near infinity.
    f=lambda t:ndtr(t)+ndtr(2*r-t)-1-P0
    t=brentq(f,0.,min(r,R0+1.e-10),xtol=1.e-13) if f(min(r,R0+1.e-10))>0 else min(r,R0)
    return max(0.,e-v*t/sqrt(n))

def budgets(s,e):
    if not isfinite(e) or e<0: raise ValueError('invalid allowance')
    I=s.select(e)
    v=s.influence(I)
    if v==0: return {'zero':0.,'two':0.,'plugin':e}
    if not isfinite(v) or v<0: raise ArithmeticError('invalid scale')
    rho=min(1-1/s.n,.9*abs(s.shift(I))/(.3*v))
    t=min(T0,studentized_t(rho))
    return {'zero':0.,'two':adjusted(e,s.n,v),'plugin':max(0.,e-t*v/sqrt(s.n))}
