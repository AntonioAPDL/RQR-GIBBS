"""Global MTI Gaussian-prior mode, original root density.
Exact rational reference. Distinct roots, largest atom < n*q - penalty < n.
At fixed tilt pass lo=hi=delta. Band selection minimizes width.
"""
from fractions import Fraction as F
from math import floor,ceil,inf
from itertools import groupby
from heapq import merge

def mode(y,q,lo,hi,penalty=F(1,4)):
    x=sorted(map(F,y))
    n=len(x)
    q,t,lo,hi=map(F,(q,penalty,lo,hi))
    l=n*q;m=l-t
    if not (0<q<1 and t>0 and lo<=hi and m>max(len(list(g)) for _,g in groupby(x))):
        raise ValueError('Require 0<q<1, positive penalty, ordered finite band, largest atom < nq-penalty')
    sums=[F(0)]
    for v in x:sums.append(sums[-1]+v)
    mu=sums[-1]/n
    def integral(z):
        i=floor(z)
        return sums[i]+(z-i)*x[i] if i<n else sums[n]
    low,high=l*(mu+lo),l*(mu+hi)
    best=None
    last=None
    def offer(a,b,z,M):
        nonlocal best
        delta=(M+t*(a+b))/l-mu
        assert lo<=delta<=hi and a<b
        obj=(b-a,a,abs(delta),delta,z)
        if best is None or obj<best[0]:best=obj,(a,b,delta,z)
    # Each knot, then open segment to its left.
    for z,_ in groupby(merge(map(F,range(floor(n-m)+1)),(i-m for i in range(ceil(m),n+1)))):
        i=floor(z);j=ceil(z+m)-1
        a,b=x[i],x[j]
        M=integral(z+m)-integral(z)
        total=M+t*(a+b)
        if low<=total<=high:offer(a,b,z,M)
        elif total>high and z==i:
            aa=a-(total-high)/t
            if i==0 or aa>=x[i-1]:offer(aa,b,z,M)
        elif total<low and z+m==j+1:
            bb=b+(low-total)/t
            if j==n-1 or bb<=x[j+1]:offer(a,bb,z,M)
        if last is not None:
            u,M0=last
            A=x[floor(u)];B=x[ceil(z+m)-1]
            start=M0+t*(A+B);end=M+t*(A+B)
            if start<high and end>low:
                # Midpoint of intersection, covers a singleton tilt too.
                target=(max(low,start)+min(high,end))/2
                zz=u+(z-u)*(target-start)/(end-start)
                offer(A,B,zz,target-t*(A+B))
        last=z,M
    assert best is not None
    a,b,d,z=best[1]
    weights=[max(F(0),min(z+m,i+1)-max(z,i)) for i in range(n)]
    M=sum(w*v for w,v in zip(weights,x))
    assert sum(weights)==m and M+t*(a+b)==l*(mu+d)
    for w,v in zip(weights,x):
        if v<a or v>b:assert w==0
        elif a<v<b:assert w==1
    dual=sum((q-w)*v*v for w,v in zip(weights,x))+2*l*d*mu-t*(a+b)**2/2
    return a,b,d,dual

def loss(y,q,d,a,b,t):
    r=[(x-a)*(x-b) for x in y]
    return sum((q-int(u<0))*u-q*d*(a+b-2*x) for u,x in zip(r,y))+t*(a*a+b*b)/2

if __name__=='__main__':
    from itertools import combinations_with_replacement
    count=0
    for x in combinations_with_replacement(range(7),5):
        if len(set(x))<4:continue
        for q in [F(3,5),F(13,20),F(4,5)]:
            for l,h in [(-3,-3),(0,0),(3,3),(-1,1)]:
                a,b,d,g=mode(x,q,l,h)
                assert loss(x,q,d,a,b,F(1,4))==g
                count+=1
    print(count,'exact Gaussian mode KKT and dual checks passed')
