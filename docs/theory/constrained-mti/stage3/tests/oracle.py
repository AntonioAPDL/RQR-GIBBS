"""Exact feasible endpoint boxes and primal-dual certificates, independent of MTI solvers.

Usage: python tests/oracle.py /path/to/output.csv
R receives the input rows as doubles, including near-boundary values in hex.
All expected results are exact fractions, even for the subnormal fixtures.
"""
from collections import Counter
from csv import writer
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import inf, nextafter
from random import Random
import sys


def enumerate_hulls(x, m):
    """Enumerate endpoint pairs with full capacity inside and allocation on each edge."""
    mu = sum(x)/len(x)
    values = sorted(set(x))
    boxes, whole = [], []
    for j, a in enumerate(values):
        for b in values[j:]:
            included = [y for y in x if a <= y <= b]
            if len(included) < m:
                continue
            shift = sum(included)/len(included)-mu
            whole.append((b-a, a, b, len(included), shift, x.index(a)))
            if a == b:
                boxes.append((a,b,shift,shift,0))
                continue
            inner = [y for y in x if a < y < b]
            mass = m-len(inner)
            if mass < 0:
                continue
            left_min, left_max = max(0,mass-x.count(b)), min(x.count(a),mass)
            total = sum(inner)+b*mass
            low = (total-(b-a)*left_max)/m-mu
            high = (total-(b-a)*left_min)/m-mu
            boxes.append((a,b,low,high,total))
    return boxes,whole


def solve(x, m, boxes, e, target=None):
    choices = []
    n = len(x)
    mu = sum(x)/n
    for a,b,lo,hi,total in boxes:
        if target is None:
            d = max(lo,min(hi,Q(0)))
            if abs(d) > e:
                continue
        elif lo <= target <= hi:
            d = target
        else:
            continue
        start = x.index(a) if b == a else x.index(a)+x.count(a)-(total-m*(d+mu))/(b-a)
        choices.append((b-a,a,abs(d),start,b,d))
    width,a,_,t,b,d = min(choices)
    # Check the primal-dual equality at the selected fixed tilt.
    w = [max(0,min(i+1,t+m)-max(i,t)) for i in range(n)]
    assert sum(w)==m and sum(wi*xi for wi,xi in zip(w,x))==m*(mu+d)
    assert t>=0 and t+m<=n
    assert [min(xi for wi,xi in zip(w,x) if wi),max(xi for wi,xi in zip(w,x) if wi)]==[a,b]
    q = m/n
    residual = [(v-a)*(v-b) for v in x]
    objective = sum(max(q*r,(q-1)*r) for r in residual)-m*d*(a+b-2*mu)
    assert objective==sum((q-wi)*v*v for v,wi in zip(x,w))+2*m*d*mu
    included = [v for v in x if a<=v<=b]
    return (a,b,width,d,t,len(included),sum(included)/len(included)-mu,m)


def thresholds(boxes,ordinary):
    values = sorted({abs(y) for _,_,lo,hi,_ in boxes for y in (lo,hi)} |
                    {abs(z[4]) for z in ordinary} | {Q(0)})
    return sorted(values+[(a+b)/2 for a,b in zip(values,values[1:])])


def cases():
    rng = Random(35297411)
    for n in (3,4):
        for x in combinations_with_replacement([0,1,3],n):
            for m in [Q(3,2),Q(n-1),Q(n)]:
                yield x,m
    for x in [(0,1,2,5,8,12),(0,1,2,10),(0,0,1,4,5),(0,1,3),(0,1,2,3,4),
              (-2**50,2**50-1,2**50,2**50+1,2**50+2),(-1.,0.,1.,2.),
              (-1.e300,-1.e-200,0.,1.e-260,1.e300),
              (0.,2.**-1074,2.**-1073,2.**-1071)]:
        for m in sorted({Q(3,2),Q(2),Q(3),Q(len(x)-1),Q(len(x))}):
            yield x,m
    for i in range(52):
        n = rng.randrange(4,13)
        x = [rng.randrange(-8,8) for _ in range(n)] if i%4==0 else rng.sample(range(-70,70),n)
        m = Q(rng.randrange(2,n+1)) if i%3 else Q(3*rng.randrange(1,n)+1,3)
        yield x,m
        if i<10:
            yield [-v for v in x],m


def generate(path):
    rng = Random(8843)
    totals = Counter()
    with open(path,'w',newline='') as f:
        out = writer(f)
        out.writerow('id x m mode arg a b width tilt start closed shift mass'.split())
        for num,(raw,m) in enumerate(cases()):
            vals = list(map(float,raw))
            rng.shuffle(vals)
            # R's hexadecimal scanner on some hosts rounds subnormal hexadecimal
            # literals to zero. Use a 17-digit decimal for these specific fixtures.
            def show(a):
                return format(a,'.17g') if abs(a)<sys.float_info.min else a.hex()
            tsv = " ".join(show(a) for a in vals)
            x = sorted(map(Q,vals))
            boxes,whole = enumerate_hulls(x,m)

            def check(mode,arg,fit):
                totals[mode] += 1
                out.writerow([num,tsv,m,mode,arg]+list(fit))

            last = None
            for e in thresholds(boxes,whole):
                fit = solve(x,m,boxes,e)
                check('band',e,fit)
                if fit!=last:
                    check('change',e,fit)
                last = fit
                if m.denominator==1:
                    feasible = [z for z in whole if abs(z[4])<=e]
                    for exact in (False,True):
                        cand = [z for z in feasible if not exact or z[3]==m]
                        if cand:
                            width,a,b,size,shift,t = min(cand)
                            row=(a,b,width,shift,t,size,shift,size)
                        else:
                            row=['empty']*8
                        check('exact' if exact else 'ordinary',e,row)
                    if len(set(x))==len(x):
                        if cand:
                            assert min(feasible)==min(cand)
                            assert fit[:3]==(a,b,width)
                        else:
                            assert all(z[1]<=fit[0] and z[2]>=fit[1] for z in feasible)
            check('band','Inf',solve(x,m,boxes,inf))
            # Test all attainable tilt breakpoints plus a generic interior target.
            lower = min(lo for _,_,lo,_,_ in boxes)
            upper = max(hi for _,_,_,hi,_ in boxes)
            targets = sorted({y for _,_,lo,hi,_ in boxes for y in (lo,hi)} |
                             {(2*upper+lower)/3})
            for d in targets:
                check('fixed',d,solve(x,m,boxes,None,d))
            if m.denominator==1:
                e = float(abs(lower))
                for v in [nextafter(e,0.),e,nextafter(e,inf)]:
                    check('binary',show(v),solve(x,m,boxes,Q(v)))
    print('Independent exact comparison counts',dict(totals),'designs',num+1)


if __name__=='__main__':
    generate(sys.argv[1])
