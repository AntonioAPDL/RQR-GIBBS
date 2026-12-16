"""Direct order statistic simulation independent of the count-penalty integration."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtr,ndtri
D=Path(__file__).resolve().parent
tab=pd.read_csv(D/'ceiling.csv')
assert len(tab)==108
excluded=tab.with_count<.95
assert excluded.sum()==27 and (excluded==(tab.full_range<.95)).all()
assert ((tab.with_count-.95).abs()>.001).all()
assert ((tab.full_range-.95).abs()>.001).all()
assert np.allclose(tab.query("k==n").with_count,tab.query("k==n").full_range,atol=1e-12,rtol=0)
n=100
R=200000
# Independent exponential spacings for first and last three uniform ranks.
g=np.random.default_rng([31071963,401,n])
a=g.exponential(size=(R,7))
a[:,3]=g.gamma(n-5,size=R)
u=(np.cumsum(a,axis=1)/a.sum(axis=1)[:,None])[:,[0,1,2,3,4,5]]
assert np.allclose(u.mean(0), np.array([1,2,3,98,99,100])/101, atol=.00015)
def B(u):
    return (ndtr(ndtri(u)-1.25)-u)/np.sqrt(np.expm1(1.25**2))
def d(l,r):
    return (B(r)-B(l))/(r-l)
target=tab.query("law_id=='lognormal_hard' and n==100 and k==98").iloc[0]
for y in (u,1-u[:,::-1]):
    def shift(l,r):
        return d(l,r) if y is u else -d(1-r,1-l)
    l,v=y[:,0],y[:,-1]
    allowed=(v-l>=.90)
    ok=allowed & (shift(np.minimum(v-.90,y[:,2]),v)>=-.1) & (shift(l,np.maximum(l+.90,y[:,3]))<=.1)
    actual=np.zeros(R,dtype=bool)
    for i in range(3):
        for j in range(3+i,6):
            actual |= (y[:,j]-y[:,i]>=.90)&(abs(shift(y[:,i],y[:,j]))<=.1)
    full=allowed&(abs(shift(l,v))<=.1)
    assert np.all(~full|actual) and np.all(~actual|ok)
    if y is u:
        orig=ok,actual,full
    else:
        assert all(np.array_equal(p,q) for p,q in zip(orig,(ok,actual,full)))
for flag,truth in [(ok,target.with_count),(full,target.full_range)]:
    print(flag.mean(),truth)
    assert abs(flag.mean()-truth)<5*np.sqrt(truth*(1-truth)/R)
print("n=100 k=98 lognormal 1.25. Continuous, observed endpoints, range, out of",R)
print(ok.sum(),actual.sum(),full.sum())
