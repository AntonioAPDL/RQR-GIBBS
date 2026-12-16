"""Deterministic population geometry at nominal c=.90. No simulation results enter."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import gammaincinv, gammainc
from scipy.stats import gamma
from scipy.optimize import brentq
import pandas as pd
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'stage7-implementation/theory'))
import scales as s

def characterize(key):
    c=.9
    if key=='gamma25':
        h=2.5
        mu,sd=h,np.sqrt(h)
        def Q(u):return gammaincinv(h,u)
        def M(u):return h*(gammainc(h+1,Q(u))-u)
        def qd(u):return 1/gamma.pdf(Q(u),h)
    else:
        old='Normal' if key=='normal' else key
        mu,sd=s.moments(key)
        def Q(u):return s.quant(old,u)
        def M(u):return s.score(key,Q(u))[1] if 0<u<1 else 0.
        def qd(u):return s.qprime(old,u)
    def d(u):return (M(u+c)-M(u))/(c*sd)
    def mid(u):return (Q(u)+Q(u+c)-2*mu)/sd
    def score(u):return qd(u+c)-qd(u)
    u=0. if key=='EXP' else brentq(score,1.e-17,.1-1.e-13,xtol=1.e-17)
    for q in np.linspace(.000001,.099999,100):
        assert score(q)*(q-u)>=-1.e-10
    for b in [0.,.05,.1]:
        def solve(x):return brentq(lambda u:d(u)-x,0.,.1,xtol=2.e-16)
        assert d(0)<-b
        left=solve(-b)
        right=solve(b) if d(.1)>b else None
        coef=.25*b+.625*mid(left)
        if right is not None:coef=max(coef,.25*b-.625*mid(right))
        yield dict(law=key,b=b,u_short=u,shift_short=d(u),dmin=d(0.),dmax=d(.1),
            lower_rank=left,upper_rank=right,coefficient=coef,
            approx=.25*b+.625*abs(mid(min(max(u,left),right if right is not None else .1))))

if __name__=='__main__':
    tab=pd.DataFrame([row for k in ('Matched','LN','EXP','normal','stretch','gamma25') for row in characterize(k)])
    print(tab.round(6).to_string(index=False))
