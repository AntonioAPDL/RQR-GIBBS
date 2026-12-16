"""Frozen transfer designs and exact population evaluation for stream 505."""
from pathlib import Path
import sys
from math import sqrt
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr, stdtr

S=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(S/'stage3/pilot'))
from model import DISTS, old, contact

BASE={**DISTS, "middle":old.Law(.95)}
MIX={"rare002":(.002,12.), "rare010":(.01,12.), "pair200":(.011,29.), "pair500":(.004,24.)}
INDEX={name:i+1 for i,name in enumerate(("LN","Matched","LNlight","EXP","middle","stretch",
                                         "normal","t3","contact","rare002","rare010","pair200","pair500"))}
X=BASE["LN"]
Q=X.q(.99)
P=X.cdf(Q)
MQ=X.m(Q)
UP1=X.mu-MQ
UP2=X.m(np.inf,2)-X.m(Q,2)
# T(x)=x+2(x-Q)+, for X~severe LN.
STMU=MQ+3*UP1-2*Q*(1-P)
STSD=sqrt(X.m(Q,2)+9*UP2-12*Q*UP1+4*Q*Q*(1-P)-STMU**2)

def moments(key):
    if key in BASE: return BASE[key].mu,BASE[key].sd
    if key=="stretch": return STMU,STSD
    if key=="contact": return contact.mu,contact.sd
    if key=="t3": return 0.,sqrt(3)
    if key=="normal": return 0.,1.
    w,m=MIX[key]
    return w*m,sqrt(1+w*(1-w)*m*m)

def draw(key,n,i,none=False,test=False):
    assert not none or key in MIX
    seed=[31071963,505,INDEX[key],n,i,int(none)]+([3] if test else [])
    g=np.random.default_rng(seed+[0])
    boot=int(np.random.default_rng(seed+[1]).integers(1,2**62))
    if key in BASE: x=BASE[key].q(g.random(n))
    elif key=="stretch":
        z=X.q(g.random(n))
        x=z+2*np.maximum(0,z-Q)
    elif key=="contact": x=contact.Q(g.random(n))
    elif key=="t3": x=g.standard_t(3,n)
    elif key=="normal": x=g.standard_normal(n)
    else:
        w,m=MIX[key]
        z=g.standard_normal(n)
        x=z if none else z+m*(g.random(n)<w)
    return x,boot

def pdf(x):
    return np.exp(-.5*x*x)/sqrt(2*np.pi)

def score(key,x):
    """Vector CDF and first centered lower partial moment. Inputs are on support."""
    mu,_=moments(key)
    if key in BASE:
        law=BASE[key]
        p=law.cdf(x)
        return p,law.m(x)-mu*p
    if key=="stretch":
        y=np.where(x>Q,Q+(x-Q)/3,x)
        p=X.cdf(y)
        m=X.m(y)
        return p,np.where(x>Q,MQ+3*(m-MQ)-2*Q*(p-P),m)-mu*p
    if key=="contact":
        u=.4+np.sinh(np.arcsinh(3*sqrt(3)*x)/3)/sqrt(3)
        return u,contact.primitive(u)-contact.primitive(0.)-mu*u
    if key=="t3": return stdtr(3,x),-sqrt(3)/np.pi/(1+x*x/3)
    if key=="normal": return ndtr(x),-pdf(x)
    w,m=MIX[key]
    p=(1-w)*ndtr(x)+w*ndtr(x-m)
    return p,-(1-w)*pdf(x)-w*pdf(x-m)+m*w*(1-w)*(ndtr(x-m)-ndtr(x))

def designs():
    """Jobs include reflection only as an invariance test, never as new data."""
    for key in INDEX:
        n=200 if key=="pair200" else 500
        yield key,n,False
        if key in MIX: yield key,n,True
        if key in ("LN","Matched"): yield key,5000,False

def budgets(key,n):
    mu,sd=moments(key)
    if key=="contact":
        return [("contact",mu), ("local",mu-.30/n**.25), ("interior",mu-.10)]
    if key in ("pair200","pair500"):
        return [("pair",sd*(.10 if key=="pair200" else .05))]
    out=[("sd10",.10*sd)]
    if n==500 and key in ("LN","Matched","rare010","rare002"):
        out+=[("sd05",.05*sd),("sd20",.20*sd)]
    if n==500 and key in ("LN","Matched","middle","stretch"):
        out+=[("abs025",.25),("abs050",.50)]
    return out

def verify():
    """Integrate independently under Gaussian, exponential, uniform and Student laws."""
    for key in INDEX:
        mu,sd=moments(key)
        x,_=draw(key,500,0,test=True)
        quant=np.quantile(x,[.03,.50,.94,.997])
        p,M=score(key,quant)
        assert np.all(np.diff(p)>0)
        if key in BASE and BASE[key].h:
            law=BASE[key]
            low,high=-12,min(law.t,12)
            transform=lambda t: np.exp(law.h*t)
            density=lambda t: pdf(t)/ndtr(law.t)
        elif key=="stretch":
            low,high=-12,12
            transform=lambda t: np.exp(X.h*t)+2*max(np.exp(X.h*t)-Q,0)
            density=pdf
        elif key=="EXP":
            low,high=0,80
            transform=lambda t:t
            density=lambda t:np.exp(-t)
        elif key=="contact":
            low,high=0,1
            transform=contact.Q
            density=lambda t:1.
        elif key=="t3":
            low,high=-np.pi/2,np.pi/2
            transform=lambda t:sqrt(3)*np.tan(t)
            density=lambda t:2/np.pi*np.cos(t)**2
        else:
            w,m=MIX.get(key,(0.,0.))
            low,high=-12,m+12
            transform=lambda t:t
            density=lambda t:(1-w)*pdf(t)+w*pdf(t-m)
        from scipy.optimize import brentq
        for z in range(len(quant)+1):
            stop=brentq(lambda t:transform(t)-quant[z],low,high) if z<len(quant) else high
            for r,target in enumerate([p[z],M[z]] if z<len(quant) else [1.,0.,sd**2]):
                cuts=[t for t in (0.,2.3263478740408408,12.,24.,29.) if low<t<stop]
                ans,err=quad(lambda t:(transform(t)-mu)**r*density(t),low,stop,
                             points=cuts,epsabs=1e-11,epsrel=1e-11)
                assert abs(ans-target)<1e-8*(1+abs(target)),(key,z,r,ans,target)
                assert err<1e-8*(1+abs(target))
    print("13 population CDFs, centered partial means and variances checked by quadrature")

if __name__=="__main__":
    verify()
    print(len(list(designs())),"streams",sum(len(budgets(k,n)) for k,n,_ in designs()),"cells")
