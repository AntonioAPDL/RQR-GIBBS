"""Directed elementary bounds for standardized partial first moments on rational ranks.

All transcendental proposals from SciPy are bracket-checked during certification.
Integers encode endpoints in units 10^-40. Decimal.exp and .ln round to nearest
and are widened before conversion. No external interval package is required.
"""
from decimal import Decimal, localcontext
from math import isqrt
from functools import lru_cache
import math
from scipy.special import ndtr, ndtri, stdtrit
from scipy.optimize import brentq

S = 10**40
R = 100 * 2**32


class Box:
    __slots__ = ('l', 'h')
    def __init__(self,l,h):
        assert type(l) is int and type(h) is int and l<=h
        self.l,self.h=l,h

    def __add__(self,y):
        y=box(y)
        return Box(self.l+y.l,self.h+y.h)

    __radd__=__add__

    def __neg__(self):
        return Box(-self.h,-self.l)

    def __sub__(self,y):
        return self+(-y)

    def __rsub__(self,y):
        return -self+y

    def __mul__(self,y):
        y=box(y)
        p=(self.l*y.l,self.l*y.h,self.h*y.l,self.h*y.h)
        return Box(min(p)//S,-(-max(p)//S))

    __rmul__=__mul__

    def __truediv__(self,y):
        y=box(y)
        assert y.l>0
        return self*Box(S*S//y.h,-(-S*S//y.l))

    def __rtruediv__(self,y):
        return box(y)/self


def box(x):
    if isinstance(x,Box):
        return x
    assert type(x) is int
    return Box(x*S,x*S)


def frac(p,q):
    assert q>0
    return Box(p*S//q,-(-p*S//q))


def sqrt(x):
    x=box(x)
    return Box(isqrt(S*x.l),isqrt(S*x.h)+1)


def elementary(x,op):
    with localcontext() as ctx:
        ctx.prec=60
        def edge(t,low):
            assert abs(t)<10**60
            z=op(Decimal(t)/S)
            if z.is_zero():
                assert t==S and op==Decimal.ln
                return 0
            p,q=(z.next_minus() if low else z.next_plus()).as_integer_ratio()
            return p*S//q if low else -(-p*S//q)
        return Box(edge(x.l,True),edge(x.h,False))


def exp(x):
    return elementary(x,Decimal.exp)


def log(x):
    return elementary(x,Decimal.ln)


def atan(x):
    # Two half-angle reductions give a series ratio below 0.18.
    for _ in range(2):
        x=x/(1+sqrt(1+x*x))
    square=x*x
    assert square.h<S//4
    value=t=x
    for i in range(1,150):
        t=-t*square
        value=value+t/(2*i+1)
        if max(abs(t.l),abs(t.h))<=1000:
            return 4*(value+Box(-1000,1000))
    raise ArithmeticError("atan tail")


pi=16*atan(frac(1,5))-4*atan(frac(1,239))
rt=sqrt(2*pi)


def phi(z):
    return exp(-z*z/2)/rt


def Phi(z):
    # Phi(z) = 1/2 + phi(z) * sum z^(2j+1)/(2j+1)!!
    square=z*z
    value=t=z
    for j in range(1,500):
        t=t*square/(2*j+1)
        value=value+t
        if max(abs(t.l),abs(t.h))<=1000 and square.h<(2*j+3)*S//2:
            return frac(1,2)+phi(z)*(value+Box(-1000,1000))
    raise ArithmeticError("Phi tail")


def propose_ig(p):
    # Solve for the square root of an inverse Gaussian variate with shape .25.
    return brentq(lambda r: ndtr((r-1/r)/2)+math.exp(.5)*ndtr(-(r+1/r)/2)-p,.01,30.)


def bracket(x,p,cdf):
    # The proposal is disposable. Only the outward CDF checks matter.
    for eps in (1e-12,1e-10,1e-8,1e-6):
        radius=eps*max(1,abs(x))
        l=math.floor((x-radius)*S)
        h=math.ceil((x+radius)*S)
        if cdf(Box(l,l)).h<p.l and cdf(Box(h,h)).l>p.h:
            return Box(l,h)
    raise ArithmeticError(('inverse CDF',x,p.l,p.h))


def normal(p):
    return bracket(ndtri((p.l+p.h)/(2*S)),p,Phi)


def student(x):
    return frac(1,2)+(atan(x)+x/(1+x*x))/pi


def ig(r):
    return Phi((r-1/r)/2)+exp(frac(1,2))*Phi(-(r+1/r)/2)


@lru_cache(maxsize=16000)
def B(law,i):
    assert 0<=i<=R
    if i==0 or i==R:
        return box(0)
    p=frac(i,R)
    s=1-p
    if law=='uniform':
        return -sqrt(3)*p*s
    if law=='normal':
        return -phi(normal(p))
    if law=='student_t3':
        x=bracket(stdtrit(3,i/R)/math.sqrt(3),p,student)
        return -1/(pi*(1+x*x))
    if law=='exponential':
        return s*log(s)
    if law=='beta18':
        return -sqrt(80)*s*(1-exp(log(s)/8))
    if law=='gamma05':
        z=normal((1+p)/2)
        return -sqrt(2)*z*phi(z)
    if law.startswith("lognormal_"):
        h=frac(5,4) if law=="lognormal_hard" else frac(3,2)
        return (Phi(normal(p)-h)-p)/sqrt(exp(h*h)-1)
    if law=='invgauss_shape025':
        r=bracket(propose_ig(i/R),p,ig)
        return -exp(frac(1,2))*Phi(-(r+1/r)/2)
    if law=='lomax_shape350':
        return -sqrt(21)*s*(exp(-2*log(s)/7)-1)/2
    if law=='weibull_shape050':
        h=-log(s)
        return -s*h*(h+2)/sqrt(20)
    if law=='asym_laplace_tau010':
        if 10*i<=R:
            return p*(log(10*p)-9)/sqrt(82)
        return -s*(9*log(frac(9,10)/s)+1)/sqrt(82)
    if law=='two_piece_normal_1_12':
        mu=11*sqrt(2/pi)
        sd=sqrt(133-mu*mu)
        if 13*i<=R:
            return (-2*phi(normal(13*p/2))/13-mu*p)/sd
        return (mu*s-288*phi(normal((11+13*p)/24))/13)/sd
    raise KeyError(law)


def approx(law,p):
    """Floating proposal only. Marching brackets are checked with B before use."""
    if p<=0 or p>=1:
        return 0.
    s=1-p
    if law=='uniform':
        return -math.sqrt(3)*p*s
    if law=='normal':
        return -math.exp(-ndtri(p)**2/2)/math.sqrt(2*math.pi)
    if law=='student_t3':
        return -1/(math.pi*(1+stdtrit(3,p)**2/3))
    if law=='exponential':
        return s*math.log(s)
    if law=='beta18':
        return -math.sqrt(80)*s*(1-s**.125)
    if law=='gamma05':
        z=ndtri((1+p)/2)
        return -z*math.exp(-z**2/2)/math.sqrt(math.pi)
    if law.startswith('lognormal_'):
        h=1.25 if law=='lognormal_hard' else 1.5
        return (ndtr(ndtri(p)-h)-p)/math.sqrt(math.expm1(h*h))
    if law=='invgauss_shape025':
        r=propose_ig(p)
        return -math.exp(.5)*ndtr(-(r+1/r)/2)
    if law=='lomax_shape350':
        return -math.sqrt(21)/2*s*(s**(-2/7)-1)
    if law=='weibull_shape050':
        h=-math.log(s)
        return -s*h*(h+2)/math.sqrt(20)
    if law=='asym_laplace_tau010':
        if p<=.1:
            return p*(math.log(10*p)-9)/math.sqrt(82)
        return -s*(9*math.log(.9/s)+1)/math.sqrt(82)
    if law=='two_piece_normal_1_12':
        mu=11*math.sqrt(2/math.pi)
        sd=math.sqrt(133-mu**2)
        if p<=1/13:
            return (-2*math.exp(-ndtri(6.5*p)**2/2)/(13*math.sqrt(2*math.pi))-mu*p)/sd
        return (mu*s-288*math.exp(-ndtri((11+13*p)/24)**2/2)/(13*math.sqrt(2*math.pi)))/sd
    raise KeyError(law)
