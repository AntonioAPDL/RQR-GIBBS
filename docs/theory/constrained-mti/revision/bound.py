"""Necessary extension toward upper support under uniform joint guarantees."""
from scipy.optimize import brentq
import numpy as np,pandas as pd
from laws import law
rows=[]
for lawid in ('B18','B25','B44'):
    f,F,M,mu,sd=law(lawid)
    for mult in [.05,.20,.3]:
        for n in [100,500,1000]:
            def gap(pi):
                p=.9/(1-pi)
                top=(mu-M(f.ppf(1-p)))/p
                return pi*(1-mu)-mult*sd-(top-mu)
            if gap(.0999999)<0:continue
            threshold=brentq(gap,0,.0999999)
            lower=max(0,1-.05/(1-threshold)**n)
            width=max(0,1-f.ppf(.1))*max(0,lower-.05)/sd
            rows.append([lawid,n,mult,threshold,lower,width])
pd.DataFrame(rows,columns='law n eps threshold upper_boundary_prob_lower width_lower'.split()).to_csv('bounds.csv',index=False)
