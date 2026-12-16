"""Deployment takes x, k, e, a resampling seed and fixed design constants only."""
import sys
from pathlib import Path
import numpy as np
from math import sqrt
from fractions import Fraction
from itertools import groupby
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'stage4-implementation/study'))
from main import Scan, T0, PROB, score, roots, quantile

NAMES=['common','midC','project','midL','lower']+[f'grid{i}' for i in range(1,8)]+['raw','boot','zero']

def make(s,e,seed,t0=T0,prob=PROB):
    if not (np.isfinite(e) and e>0): raise ValueError("fixed positive allowance required")
    phi=score(s,s.select(e))
    v=float(np.std(phi))
    if not (np.isfinite(v) and v>0): raise ValueError('invalid score scale')
    T=max(t0,quantile(roots(phi,seed,399),prob))
    c=max(0.,e-t0*v/sqrt(s.n))
    lo=max(0.,e-t0*v/s.n**.25)
    b=max(0.,e-T*v/sqrt(s.n))
    p=max(b,lo)
    grid=[min(c,lo+(c-lo)*(i/8)) for i in range(1,8)]
    budgets=dict(zip(NAMES,[c,(c+p)/2,p,(p+lo)/2,lo,*grid,e,b,0.],strict=True))
    sol={q:s.select(q) for q in set(budgets.values())}
    pairs={a:sol[q] for a,q in budgets.items()}
    def W(q):
        i,j=sol[q]
        return s.x[j]-s.x[i]
    z=phi-phi.mean()
    features=np.array([(W(lo)-W(c))/W(c),float(b==0),np.max(abs(z))/np.linalg.norm(z)])
    assert 0<=lo<=p<=c<=e and np.isfinite(features).all()
    return pairs,budgets,features

def trajectory(s,lo,hi):
    """Yield exact witnesses in order, grouping simultaneous knots. Distinct data."""
    assert 0<=lo<=hi
    denom=s.k*s.n*s.den
    def bound(q):
        a,b=q.as_integer_ratio()
        return a*denom//b
    low,high=bound(lo),bound(hi)
    best=s.select(lo)
    yield Fraction(lo),best
    def key(pair):
        i,j=pair
        return s.z[j]-s.z[i],i
    events=sorted((abs(d),i) for i,d in enumerate(s.res) if low<abs(d)<=high)
    for r,g in groupby(events,lambda t:t[0]):
        v=min(((i,i+s.k-1) for _,i in g),key=key)
        if key(v)<key(best):
            best=v
            yield Fraction(r,denom),best
    assert best==s.select(hi)

def path(s,lo,hi):
    return [ij for _,ij in trajectory(s,lo,hi)]

def code(policy,features):
    p,c,l=features
    return f"{int(p>policy['price'])}{int(c)}{int(l>policy['leverage'])}"

def decide(policy,features):
    return policy['rows'][code(policy,features)]

def select(x,k,e,seed,policy,u):
    """u is an independent uniform variate on [0,1). Defaults to c=.90, γ=.95."""
    if not 0<=u<1: raise ValueError('invalid randomization')
    s=Scan(x,k)
    pairs,b,f=make(s,e,seed)
    probs=decide(policy,f)
    cum=0.
    for a in NAMES:
        if probs.get(a,0.)>0:
            cum+=probs[a]
            if cum>u: break
    else:
        a=next(j for j in reversed(NAMES) if probs.get(j,0)>0)
    i,j=pairs[a]
    return a,b[a],s.x[i],s.x[j]
