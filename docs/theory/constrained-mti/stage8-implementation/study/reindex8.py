"""Exact two-boundary map and empirical competitor. Fraction arithmetic for modest samples."""
from fractions import Fraction as F
from itertools import accumulate

def bridge(data,k,b,t=.25,H=.25,D=0,nominal=False):
    """Return minimum-width pair and input limits for h'(s)=H*s-D.
    Nominal=False (R) maps an empirical band to a mode band. True (W) uses
    the empirical representation with the nominal restriction. None = open infinity.
    """
    x=sorted(F(float(y)) for y in data)
    n=len(x)
    t,H,D,b=map(F,(t,H,D,b))
    if not (len(set(x))==n and 1<k<n and 0<t<n-k and H>t/2 and b>=0):
        raise ValueError('distinct sample, interior mass, positive definite penalty and nonnegative allowance required')
    p=list(accumulate(x,initial=F(0)))
    mu=p[-1]/n
    m=[p[i+k]-p[i] for i in range(n-k+1)]
    l=k+t
    def edge(sign):
        y=k*(mu+sign*b)
        if sign<0:
            if y<=m[0]:return None
            i=next(j for j,z in enumerate(m) if z>=y)
            s=x[i-1]+x[i+k-1]
        else:
            if y>=m[-1]:return None
            i=max(j for j,z in enumerate(m) if z<=y)
            s=x[i]+x[i+k]
        return (y+H*s-D)/l-mu
    lo,hi=(-b,b) if nominal else (edge(-1),edge(1))
    candidates=[]
    def add(a,z): candidates.append((z-a,a,z))
    for i,M in enumerate(m):
        j=i+k-1
        a,z=x[i],x[j]
        s=a+z
        # Intersection with the permitted sum interval. Infinite box faces are omitted.
        lower=[];upper=[]
        if i: lower.append(x[i-1]+z)
        if j+1<n: upper.append(a+x[j+1])
        if lo is not None: lower.append((l*(mu+lo)+D-M)/H)
        if hi is not None: upper.append((l*(mu+hi)+D-M)/H)
        if not lower or not upper or max(lower)<=min(upper):
            q=max([s]+lower)
            q=min([q]+upper)
            add(min(a,q-z),max(z,q-a))
        if j+1<n:
            v=H*(a+x[j+1])-D
            if (hi is None or M+v<l*(mu+hi)) and (lo is None or m[i+1]+v>l*(mu+lo)):
                add(a,x[j+1])
    _,a,z=min(candidates)
    return (a,z),(lo,hi)
