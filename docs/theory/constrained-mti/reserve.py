"""Conservative rational evaluation of one legacy tail crossing probability."""
from functools import lru_cache
from fractions import Fraction as Q
from math import comb
from scan import confidence

@lru_cache(None)
def reserve(n,k,c,alpha):
    K=n-k+1; den=10**10; a=Q(str(alpha))
    prob=3*a/(20*K)
    # Round each old beta quantile DOWN by exact binomial inversion.
    # At u the event U_(i)>u is Bin(n,u) <= i-1.
    cuts=[]
    total=den**n
    for i in range(1,K+1):
        l=0;r=den
        while r-l>1:
            u=(l+r)//2
            # compare binomial cdf to target by integer recurrence
            term=(den-u)**n; val=term
            for j in range(1,i):
                term=term*(n-j+1)*u//(j*(den-u))
                val+=term
            if val*prob.denominator>=total*prob.numerator:l=u
            else:r=u
        cuts.append(l)
    vol=[1]
    for m,h in enumerate(cuts,1):
        vol.append(h**m-sum(comb(m,j)*vol[j]*(h-cuts[j])**(m-j) for j in range(m)))
    fail=Q(sum(comb(n,j)*vol[j]*(den-h)**(n-j) for j,h in enumerate(cuts)),total)
    t=min(fail,3*a/20)
    s=1-confidence(n,k,str(c))
    return float(s),float(t),float(max(Q(0),(a-s-a/5-2*t)/2))
