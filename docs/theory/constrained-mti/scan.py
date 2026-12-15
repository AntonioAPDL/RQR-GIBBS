"""Full-data tolerance intervals for iid scalar data. No third party dependencies."""
from fractions import Fraction as Q
from math import comb

def confidence(n,k,c):
    """Exact rational probability all k-point spans cover content >= c.
    Pass c as a string or Fraction for exact decimal arithmetic."""
    c=Q(str(c))
    if not (Q(1,2)<=c<1 and 2<=k<=n): raise ValueError("require 1/2 <= c < 1 and 2 <= k <= n")
    h=n-k+1
    den=c.denominator
    a=den-c.numerator
    mid=den-2*a
    total=0
    # safe = number of sign strings of length m with >= h omissions throughout
    # safe(m) = 2**m - 2*sum(C(m,i),i=0..h-1) - (m-2*h+1)*C(m,h-1)
    m=2*h
    if m>n:return Q(0)
    tail=sum(comb(m,i) for i in range(h))
    point=comb(m,h-1)
    weight=comb(n,m)
    for m in range(2*h,n+1):
        safe=2**m-2*tail-(m-2*h+1)*point
        total+=weight * a**m * mid**(n-m) * safe
        tail=2*tail-point
        point=point*(m+1)//(m+2-h)
        weight=weight*(n-m)//(m+1)
    return Q(total,den**n)

def required(n,c,level='0.95'):
    level=Q(str(level))
    if n<2 or not 0<level<1:raise ValueError('invalid n or confidence')
    if confidence(n,n,c)<level:return None
    l,r=1,n
    while r-l>1:
        m=(l+r)//2
        if confidence(n,m,c)>=level:r=m
        else:l=m
    return r

def certify(data,fit,c,level='0.95'):
    """Returns the narrowest enlargement of fit covering the required count.
    Calibrate c and level BEFORE seeing data. Uses the whole line if infeasible."""
    y=sorted(data); n=len(y)
    k=required(n,c,level)
    if k is None:return (float('-inf'),float('inf'))
    L,U=fit
    if L>U:raise ValueError('fit must be ordered')
    return min(((min(L,y[i]),max(U,y[i+k-1])) for i in range(n-k+1)),key=lambda t:t[1]-t[0])

if __name__=='__main__':
    for n in [46,50,59,93,100,150,200,250,500,1000]:
        for c in ['.90','.95']:
            k=required(n,c)
            print(n,c,k, *(round(float(confidence(n,z,c)),7) for z in ([k-1,k] if k else [n])))
