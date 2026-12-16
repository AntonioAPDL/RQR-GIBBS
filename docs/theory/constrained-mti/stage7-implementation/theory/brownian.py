"""Independent numerical check of the stationary oracle, using exact bridge maxima."""
from pathlib import Path
from math import log,sqrt
import sys
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr
import pandas as pd

P=ndtr(2.587541688619428)
N=32000
STEPS=2048
R=[.25,1.,1.5,1.6950101544964116,1.85,2.00105758563269,2.5]
def block(g):
    def maxima():
        d=g.standard_normal((250,STEPS))/sqrt(STEPS)
        end=d.cumsum(axis=1)
        # Conditional bridge maximum using an independent unit exponential
        return end+.5*(np.sqrt(d*d+2*g.exponential(size=d.shape)/STEPS)-d)
    left,right=maxima(),maxima()
    def bound(m):
        x,y=(a.reshape(250,m,-1).max(axis=2) for a in (left,right))
        a,b=(np.maximum.accumulate(t,axis=1) for t in (x,y))
        prev=np.concatenate([np.zeros((250,1)),np.maximum(a,b)[:,:-1]],axis=1)
        steps=np.arange(m)
        lo=np.where((x>prev)&(x>b),steps,0).max(axis=1)/m
        hi=np.where(x>prev,steps+1,0).max(axis=1)/m
        return np.column_stack([lo,hi])
    w=bound(64)
    for j in (256,STEPS):
        t=bound(j)
        assert np.all((w[:,0]<=t[:,0])&(t[:,0]<=t[:,1])&(t[:,1]<=w[:,1]))
        w=t
    return w
def main(dest):
    g=np.random.default_rng([31071963,708])
    k=np.vstack([block(g) for _ in range(N//250)])
    L,U=k.T
    rr=sqrt(log(2*(len(R)+1)/.01)/(2*N))
    rows=[]
    def add(r,l,u,d,edge):
        rows.append(dict(r=r,avgL=l.mean(),avgU=u.mean(),lo=l.mean()-rr*d,hi=u.mean()+rr*d,sloped=edge))
    add('K',L,U,1.,np.nan)
    for r in R:
        f=lambda a:P*(2*ndtr(r*(1+a))-1)
        add(r,f(L),f(U),f(1)-f(0),P*(ndtr(r)+ndtr(2*r)-1))
    df=pd.DataFrame(rows)
    assert df.hi.iloc[0]<.5
    df.to_csv(dest/'brownian.csv',index=False,float_format='%.11g')
    print(df.to_string(index=False))
    print('Descriptive .95 root using averaged brackets',
          brentq(lambda r:P*(2*ndtr(r*(1+k)).mean()-1)-.95,1.,2.1))
if __name__=='__main__': main(Path(sys.argv[1]))
