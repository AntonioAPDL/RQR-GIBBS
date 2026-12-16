"""Scalar decision rules in response units. Run with the frozen Stage 3 optimizer."""
from pathlib import Path
import sys
import numpy as np
from math import sqrt
from scipy.special import ndtr
from kernel import roots,quantile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"stage3/pilot"))
from model import Scan, DISTS, ORACLE, C, T0, Z, studentized_t, required
PROB=.95/ndtr(Z)

def score(scan,pair):
    i,j=pair
    r=scan.x-scan.p[-1]/(scan.n*scan.den)
    psi=-r
    d=scan.shift(pair)
    psi[i:j+1]+=(r[i:j+1]-d)*(scan.n/(j+1-i))
    return np.sort(-psi if d>0 else psi)

def refit(s,e,v,t=T0,ordinary=False):
    b=max(0.,e-t*v/sqrt(s.n))
    return s.select(b,ordinary),b,t,v

def variance_fit(s,e,inside,variance):
    r=variance-(2-1/C)*inside
    return refit(s,e,sqrt(max(0.,r))),r<0

def fit(scan,e,seed,variance=None,details=None,nested=False,ordinary=True):
    s=scan
    A=s.select(e)
    phi=score(s,A)
    v=float(np.std(phi))
    assert abs(v-s.influence(A))<1e-12*(v+1) and v>0
    out={'raw':(A,e,0.,v),'common':refit(s,e,v),
         'zero':(s.select(0.),0.,0.,0.)}
    i,j=A
    inside=float(np.var(s.x[i:j+1]))
    p=(j+1-i)/s.n
    emp=float(np.var(s.x))
    assert abs(emp-(2-1/p)*inside-v*v)<1.e-11*(1+emp)
    y=roots(phi,seed,1999 if nested else 399)
    u=quantile(y[:399],PROB)
    out['boot']=refit(s,e,v,max(T0,u))
    if nested:
        out['largeB']=refit(s,e,v,max(T0,quantile(y,PROB)))
    if ordinary:
        B=s.select(e,True)
        out['ordinary']=refit(s,e,s.influence(B),ordinary=True)
    rho=min(1-1/s.n,C*abs(s.shift(A))/(sqrt(C*(1-C))*v))
    out['plugin']=refit(s,e,v,studentized_t(rho))
    out['empirical']=variance_fit(s,e,inside,emp)[0]
    if variance is not None:
        out['anchor']=variance_fit(s,e,inside,variance)[0]
    if details is not None:
        details.update(inside=inside,emp=emp,floor=int(u<=T0),
                       inf_count=int(np.isinf(y).sum()),raw_t=u)
    return out
