"""Round all positive operations down to obtain an upper bound on success."""
from decimal import Decimal as D, ROUND_FLOOR, localcontext
from fractions import Fraction
import sys
from pathlib import Path

N=200_000
K=180_347
P=23_000
STEP=5_070
SHIFTS=range(-3,4)


def binomial(n,x,y):
    # x,y are integers, success probability x/(x+y). Positive operations only.
    q=D(y)/D(x+y)
    b=D(1)
    for _ in range(n):
        b*=q
    yield b
    for i in range(n):
        b=b*(x*(n-i))/(y*(i+1))
        yield b


def failure(t):
    """Under an equal prior for t labelled tail signs, lower-bound Bayes loss."""
    ordered=[]
    for j in SHIFTS:
        ordered.append(list(binomial(t,4*P+j*STEP,4*P-j*STEP)))
    # Adjacent overlaps sum to at most mass minus maximum, pointwise.
    return sum(sum(map(min,l,r)) for l,r in zip(ordered,ordered[1:]))/len(SHIFTS)


def certificate(check_count):
    if check_count:
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"stage2"))
        from scan_check import required
        assert required(N,'.90')==K
    # T~Bin(N,.023). More signs cannot increase Bayes failure.
    with localcontext() as c:
        c.prec=32
        c.rounding=ROUND_FLOOR
        c.Emin=-999_999
        for n in (1,8,40):
            z=list(binomial(n,7,11))
            import math
            exact=[Fraction(math.comb(n,i)*7**i*11**(n-i),18**n) for i in range(n+1)]
            assert all(0<=e-Fraction(g)<Fraction(1,10**26) for e,g in zip(exact,z))
        bins={}
        for k,val in enumerate(binomial(N,P,10**6-P)):
            if k>5200: break
            if k<=4000: continue
            end=((k+19)//20)*20
            bins[end]=bins.get(end,D(0))+val
        floor=sum(weight*failure(end) for end,weight in bins.items())
    penalty=Fraction(1,10**8)+Fraction(2,10**9)
    upper=1-Fraction(floor)+penalty
    assert upper<Fraction(95,100)
    assert sum(Fraction(196,10)**k/math.factorial(k) for k in range(50)) > 2*10**8
    print("Bayes error lower",floor)
    print("Count-cap upper, rounded up", -(-upper*10**9//1),"/ 10^9")


if __name__=='__main__':
    certificate("--check-count" in sys.argv)
