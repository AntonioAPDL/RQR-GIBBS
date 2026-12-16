"""Rational checks for the two-law information obstruction. Run without -O."""
from fractions import Fraction as Q
from math import comb, factorial
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'stage2'))
from scan_check import confidence

# Verify bounds on 1/sqrt(2 pi) from Machin's identity and alternating sums.
def atan(t,m):
    return sum((-1)**j*t**(2*j+1)/(2*j+1) for j in range(m+1))

A,B = Q('0.39894'),Q('0.39895')
pi_lo = 16*atan(Q(1,5),11)-4*atan(Q(1,239),10)
pi_hi = 16*atan(Q(1,5),10)-4*atan(Q(1,239),11)
assert 2*pi_hi*A**2<1<2*pi_lo*B**2

def normal(x):
    """For positive x, rational lower and upper bounds on Phi(x), phi(x)."""
    assert 0<x<=Q('2.5')
    # Exponential Taylor polynomial of odd degree lies below exp(-t),
    # even lies above, for t>=0 by Taylor's remainder.
    def series(m,integral):
        return sum((-x*x/2)**j/factorial(j)/(2*j+1 if integral else 1)
                   for j in range(m+1))
    lo,hi = A*series(31,False), B*series(32,False)
    u,v = Q(1,2)+x*A*series(31,True), Q(1,2)+x*B*series(32,True)
    assert 0<u<v<1 and 0<lo<hi<1
    return u,v,lo,hi

def binlt(n,j,p):
    return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(j))

def check(n,k,j,w,m,eta,l,h,v,a,b,t,guarantee,limit):
    w,eta,l,h,v,a,b,t,guarantee,limit = map(Q,(w,eta,l,h,v,a,b,t,guarantee,limit))
    gamma = Q('.95')
    c = Q('.9')
    assert confidence(n,k-1,c)<gamma<=confidence(n,k,c)
    assert n-j+1>=k and v-h>=c
    mu = w*m
    e2 = eta**2*(1+m*m*w*(1-w))
    assert m>=24 and 0<e2<mu*mu

    # Both laws. Mills upper bound at 6 and the much smaller shifted tails.
    q,d = Q('3e-9'),Q('1e-35')
    assert sum(Q(1,factorial(i)) for i in range(6))>Q('2.7')
    assert 2*B*Q('2.7')**(-18)/6<q
    assert B*Q('2.7')**(-162)<d
    # |m_+(I)-m_-(I)| <=4*6*w*d/c, whereas band separation is 2*(mu-e).
    assert mu-12*w*d/c>0 and (mu-12*w*d/c)**2>e2
    p = ((1-w)*(1-q))**n
    assert 1-p/2 < limit < gamma

    # F+ on the good order-rank event. Bound the lower quantile between
    # -a and -b, and the upper quantile below by t.
    assert 0<b<a<=3 and 0<t<=3
    assert (1-w)*(1-normal(a)[0])+w*d<l
    assert (1-w)*(1-normal(b)[1])>h
    assert (1-w)*normal(t)[1]+w*d<v
    # E(X|-a..t) >= E[X 1(-a..t)] by positivity and mass <=1.
    low = (1-w)*(normal(a)[2]-normal(t)[3])-3*w*d
    # E(X|-b..infinity) <= upper; use the CDF there, not h.
    upper = (mu+(1-w)*normal(b)[3]+w*d)/(1-(1-w)*(1-normal(b)[0])-w*d)
    assert 0<low<mu<upper
    assert (mu-low)**2<e2 and (upper-mu)**2<e2
    success = binlt(n,j,l)-binlt(n,j,h)-v**n
    assert success>guarantee>gamma
    print(n, "law-aware lower bound",float(success),
          "unknown-sign ceiling",float(1-p/2),"necessary escape",float(p-2*(1-gamma)))
    print("conditional mean brackets", float(low),float(upper))

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(500,467,11,'.004',24,'.05','.010','.038','.990','2.35','1.77','2.50','.96345','.932604')
    check(200,191,8,'.011',29,'.10','.015','.075','.975','2.17','1.43','2.19','.96743','.945270')
