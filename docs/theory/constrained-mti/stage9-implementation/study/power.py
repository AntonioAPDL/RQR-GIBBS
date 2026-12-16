"""Retrospective pilot resampling. Conditional on 901 effects, no test data."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm
from analysis9 import lower, gate, laws, pairs

def check(path,B=1000,N=500000):
    checks=[]
    for j,law in enumerate(laws):
        x=np.load(path/f'pilot{j}.npz')
        z=dict(zip(x['names'],x['X'].transpose(1,0,2)))
        rng=np.random.default_rng([31071963,901,j,99])
        n=len(z['fit_T'])
        # Within each study cell the same multinomial frequencies apply to every fit.
        K=rng.multinomial(N,np.ones(n)/n,size=B).astype(float)/N
        def low(v,tails):
            return np.array([lower(y,N,tails) for y in v])
        s=np.log(152/.02)
        d=np.log(4*2*len(pairs)/.015)
        for a,b in gate:
            p=low(K@z[a][:,0],s)
            q=low(K@z[b][:,0],s)
            J,W=(z[a][:,:2]-z[b][:,:2]).T
            l=low(K@np.maximum(J,0.),d)+low(1-K@np.maximum(-J,0.),d)-1
            w=K@W
            r=norm.isf(.015/12)*np.sqrt(np.maximum(0,K@W**2-w**2)/(N-1))
            ok=(w+r<=-.20) if b=='fit_E' else ((l>-.003)&(w+r<.05))
            checks.append([(p>=.95)&(q>=.95),ok])
    a,b=np.asarray(checks).transpose(1,0,2)
    tab=[]
    for name,idx in zip(['fixed','refitted','gain','all'],[[0,3],[1,4],[2,5],list(range(6))]):
        r=a[idx].all(0)
        u=b[idx].all(0)
        tab.append(dict(comparison=name,B=B,N=N,both_reliable=r.sum(),paired=u.sum(),joint=(r&u).sum()))
    pd.DataFrame(tab).to_csv(path/'power.csv',index=False)
if __name__=='__main__':check(Path(sys.argv[1]))
