"""Exact fixed-target checks for the penalty and the effect of a mass knot."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage1'))
from penalized import mode, loss

def distance(v, lo, hi):
    return max(lo-v, v-hi, F(0))

def check(x, m, t, d):
    q = (m+t)/len(x)
    a0, b0, _, dual = mode(x,q,d,d,t)
    s0, v0 = a0+b0, a0*b0
    assert dual == loss(x,q,d,a0,b0,t)
    integer = m.denominator==1
    j = int(m)
    r = min(m-j,1-m+j) if not integer else F(1)
    def limits(s):
        z = sorted((u*(s-u) for u in x), reverse=True)
        return z[j], z[j-1] if integer else z[j]
    low, high = limits(s0)
    assert low <= v0 == high
    count = 0
    for a,b in combinations(sorted({*x,a0,b0,x[0]-2,x[-1]+2}),2):
        s,v = a+b,a*b
        gap = loss(x,q,d,a,b,t)-dual
        assert gap >= t*(s-s0)**2/2 + r*distance(v,*limits(s))
        bound = gap/r + max(map(abs,x))*abs(s-s0)
        assert distance(v,low,high) <= bound
        count += 1
    return count

if __name__=="__main__":
    t=F(1,4)
    x=list(map(F,[-10,-1,1,10]))
    for q in (F(9,16)-F(1,2**53),F(9,16),F(9,16)+F(1,2**53)):
        a,b,d,dual=mode(x,q,0,0,t)
        radius=10 if q>F(9,16) else 1
        assert a==-radius and b==radius
        for h in (1,10):
            gap=loss(x,q,d,-h,h,t)-dual
            assert gap==abs(4*q-t-2)*abs(h*h-radius*radius)
        print('target',q,'mass displacement',4*q-t-2,'width',b-a)
    total=sum(check(list(map(F,s)),m,t,d) for s,m,d in product(
        combinations(range(-3,5),4),
        [F(3,2),F(2),F(2)+F(1,2**45),F(3),F(7,2)], [F(-1,3),F(0),F(4,5)]))
    print(total,'exact objective gap comparisons passed')
    print('500 * binary64(.9985) - 1/4 - 499 =',500*F(.9985)-F(1,4)-499)
