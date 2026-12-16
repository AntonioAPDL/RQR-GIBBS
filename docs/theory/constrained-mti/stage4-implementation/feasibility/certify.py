"""Classify continuous endpoints with the empirical count and full-range events."""
import csv
import heapq
from functools import lru_cache
from math import comb, floor
from pathlib import Path
from enclose import B, R, S, Box, approx, frac
from scipy.optimize import brentq

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
TARGET=95*S//100


@lru_cache(maxsize=16000)
def cutoff(law,flip,c,e,v):
    """Return 'all', 'uncertain' or the bracket for rank threshold r(v).

    The first two values apply when the mass-c window on the right fails
    the lower test or its sign cannot be verified. Integers c,v use grid R.
    """
    def primitive(u):
        return B(law,R-u if flip else u)
    P=primitive(v)
    def gap(u):
        return P-primitive(u)+frac(e*(v-u),100*R)
    if gap(0).l>=0:
        return 0,0
    right=v-c
    window=gap(right)
    if window.h<0:
        return 'all'
    if window.l<0:
        return 'uncertain'
    # Here the root exists or is saturated at zero.
    def A(t):
        return approx(law,1-t if flip else t)
    x=v/R
    def h(t):
        return A(x)-A(t)+(x-t)*e/100
    if h(0)>=0:
        m=0
    elif h(right/R)<=0:
        m=right
    else:
        m=floor(R*brentq(h,0.,right/R))
    # Only the analytic outward bounds determine whether a bracket is used.
    for delta in (16,1024,2**16,2**24,R):
        lo=max(0,m-delta)
        hi=min(m+delta,right)
        if (lo==0 or gap(lo).h<=0) and gap(hi).l>=0:
            return lo,hi
    raise ArithmeticError("could not enclose cutoff")


@lru_cache(maxsize=10000)
def tail(n,k,r,v):
    """Exact binomial upper tail rounded outward to fixed-point endpoints."""
    if r==0:
        return Box(0,0)
    w=v-r
    den=v**(n-1)
    part=sum(comb(n-1,i)*r**i*w**(n-1-i) for i in range(n-k+1))
    return frac(den-part,den)


def classify(law,n,content,k,e,accuracy=None):
    """Inputs content and e in integer percentage units. Outputs two enclosures."""
    assert 0<content<100 and 2<=k<=n and 0<=e
    c=R*content//100
    denom=R**n
    b=n*c**(n-1)
    def mass(l,h):
        return frac(h**n-l**n-(h-l)*b,denom)
    def cost(flip,l,h):
        right=cutoff(law,flip,c,e,h)
        if right=='all':
            return mass(l,h)
        left=cutoff(law,flip,c,e,l)
        if isinstance(left,str) or isinstance(right,str):
            return Box(0,mass(l,h).h)
        # Bound every integrand on [l,h] by the two endpoint tails.
        return frac(h**n-l**n,denom)*Box(tail(n,k,right[0],h).l,tail(n,k,left[1],l).h)
    queue=[]
    def push(side,l,h):
        x=cost(side,l,h)
        heapq.heappush(queue,(x.l-x.h,side,l,h,x))
        return x
    a=push(0,c,R)
    d=push(1,c,R)
    total=mass(c,R)
    low=total.l-a.h-d.h
    high=total.h-a.l-d.l
    for _ in range(50000):
        tol=S//10000 if low<=TARGET+S//500 and high>=TARGET-S//500 else S//200
        if ((accuracy is None and (low>=TARGET or high<TARGET) and high-low<=tol) or
            (accuracy is not None and high-low<=accuracy)):
            return Box(max(0,low),min(S,high)),len(queue)
        _,side,l,h,x=heapq.heappop(queue)
        mid=(l+h)//2
        assert l<mid<h
        y=push(side,l,mid)+push(side,mid,h)
        low+=x.h-y.h
        high+=x.l-y.l
    raise RuntimeError((law,n,content,k,e,low/S,high/S))


def mismatch(law,n,content,e,panels=128):
    """Upper bound on success lost by requiring endpoints at observations.

    If the full range misses low but a continuous solution exists, attainability
    at the maximum only requires some observation in [r(v),s(v)] among the
    first n-k+1 observations. The first point in that band has the required
    order because otherwise the continuous solution would not exist.
    """
    c=R*content//100
    total=Box(0,0)
    denom=R**n
    assert (R-c)%panels==0
    step=(R-c)//panels
    for side in range(2):
        def P(i):
            return B(law,R-i if side else i)
        for l in range(c,R,step):
            h=l+step
            right=cutoff(law,side,c,e,h)
            left=cutoff(law,side,c,e,l)
            if right=='all' or left==(0,0):
                continue
            q=frac(h**n-l**n,denom)
            if isinstance(left,str):
                total+=q
                continue
            # Lower bound for the upper endpoint of the acceptable start band.
            # For all x<=t and v in [l,h], d(x,v)<=d(t,h)<=e and v-x>=c.
            t=0
            u=l-c
            if (P(h)-frac(e*h,100*R)).h>0:
                total+=q
                continue
            for _ in range(12):
                m=(t+u+1)//2
                if (P(h)-P(m)-frac(e*(h-m),100*R)).h<=0:
                    t=m
                else:
                    u=m-1
            width=max(0,t-left[1])
            total+=q*frac((h-width)**(n-1),h**(n-1))
    return total.h


def endpoint(t,lower):
    scale=10**10
    value=t*scale//S if lower else -(-t*scale//S)
    return f"{value//scale}.{value%scale:010d}"


def verify():
    grid=list(csv.DictReader((BASE/'stage3/smoke/design.csv').open()))
    assert len(grid)==108
    prior={(r['law_id'],int(r['n']),round(100*float(r['content']))):r
           for r in csv.DictReader((BASE/'stage4/ceiling.csv').open())}
    rows=[]
    for e in (10,5,20):
        count=restrict=range_count=0
        for row in grid:
            law=row['law_id']
            n,k=int(row['n']),int(row['k'])
            c=int(row['content'].split('.')[1])
            x,m=classify(law,n,c,k,e)
            y,q=classify(law,n,c,n,e) if n>k else (x,m)
            assert x.h>=y.l
            flag=x.h<TARGET
            short=y.h<TARGET
            assert not flag or short
            count+=flag
            restrict+=short and not flag
            range_count+=short
            if e==10:
                for u,name in ((x,'with_count'),(y,'full_range')):
                    v=float(prior[law,n,c][name])
                    assert u.l/S-1e-11<=v<=u.h/S+1e-11,(law,n,c,v,u.l/S,u.h/S)
            status='excluded' if flag else 'range_ok' if not short else 'observed_repair'
            witness=y.l
            if status=='observed_repair':
                witness=max(witness, x.l-mismatch(law,n,c,e))
                print(law,c,'observed lower bound',witness/S)
                assert witness>=TARGET
            rows.append([law,n,c,k,e,status,endpoint(witness,True),endpoint(x.l,True),endpoint(x.h,False),
                         endpoint(y.l,True),endpoint(y.h,False),m,q])
        print('Budget',e,'excluded',count,'range below',range_count,'gap',restrict,flush=True)
        if e==10:
            assert count==range_count==27
    with (HERE/'bounds.csv').open('w',newline='') as out:
        f=csv.writer(out,lineterminator='\n')
        f.writerow(['law','n','content_pct','k','e_pct','classification','observed_lower','lower_k','upper_k',
                    'lower_range','upper_range','partitions_k','partitions_range'])
        f.writerows(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    verify()
