"""How much does enforcing the ordinary retained mean cost on matched fits?"""
from pathlib import Path
import numpy as np
import pandas as pd
from diagnostic import Blocks, Law, REPS, BATCH, SEED, T
from scan_check import required

def ordinary(x,k,e):
    # A feasible k-block is known not to exist. If e=0 use full sample
    # by the continuous-law result. Otherwise enumerate size and start.
    n = len(x)
    best = x[-1]-x[0], x[0], x[-1], n
    if e > 0:
        v = x-x.mean()
        p = np.r_[0.,np.cumsum(v)]
        for m in range(k+1,n):
            w = x[m-1:]-x[:n-m+1]
            ok = abs(p[m:]-p[:-m]) <= e*m
            if ok.any():
                j = np.where(ok,w,np.inf).argmin()
                best = min(best,(w[j],x[j],x[j+m-1],m))
    return best[1:]

def summary(x, law, k):
    b = Blocks(x,k)
    # At this count and these laws the pilot always has a feasible k-block
    # in our draws. Stop if that changes instead of comparing unequal pilots.
    assert not b.fit(law.e)[3].any()
    scale = b.pilot(law.e)[0]
    budget = np.maximum(0.,law.e-T[0]*scale/np.sqrt(x.shape[1]))
    a,z,d,frac,_ = b.fit(budget)
    l,u = a.copy(),z.copy()
    count = np.full(len(x),k)
    for i in np.where(frac)[0]:
        l[i],u[i],count[i] = ordinary(x[i], k, budget[i])
    assert np.all((l<=a)&(z<=u))
    def evaluate(lo,hi):
        p = law.cdf(hi)-law.cdf(lo)
        shift = (law.m(hi)-law.m(lo))/p-law.mu
        return ((p>=.9)&(abs(shift)<=law.e)).astype(int)
    af = evaluate(a,z)
    bf = evaluate(l,u)
    return pd.DataFrame(dict(fractional=frac, violation=abs(d)>budget,
        original_band_miss=abs(d)>law.e, different=(l<a)|(u>z), full=count==x.shape[1],
        excess=count-k, joint_a=af, joint_b=bf, change=bf-af,
        width_a=(z-a)/law.sd,width_b=(u-l)/law.sd,cost=((u-l)-(z-a))/law.sd))

if __name__=="__main__":
    rows=[]
    for n in (500,2000,5000):
        k=required(n,".90")
        law=Law(1.25)
        rng=np.random.default_rng(SEED+n)
        data=pd.concat([summary(law.q(np.sort(rng.random((BATCH,n)),axis=1)),law,k)
                        for _ in range(REPS//BATCH)])
        rows.append(dict(n=n,k=k,reps=REPS,seed=SEED+n,**data.mean().to_dict(),
                         paired_se=data.change.sem(),cost_se=data.cost.sem()))
    table=pd.DataFrame(rows)
    print(table.to_string(index=False))
    table.to_csv(Path(__file__).with_suffix(".csv"),index=False,float_format="%.10g")
