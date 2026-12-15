"""Nonnegative responses with known tail bound P(Y>y)<=exp(-y) for y>=T."""
import numpy as np
from methods import select
from joint import joint
import csv

def transform(x,T):
    x=np.asarray(x,float)
    if np.min(x)<0:raise ValueError("Nonnegative data required")
    v=np.maximum(x-T,0)
    return np.minimum(x,T)+v/(1+v)
def inverse(z,T):
    z=np.asarray(z,float); h=np.maximum(0,z-T)
    with np.errstate(divide='ignore'):
        return np.where(z>=T+1,np.inf,np.minimum(T,z)+h/(1-h))
def tail_fit(x,eps,methods=('nested',),baseline=False):
    if not 0<eps<1:raise ValueError("Use 0 < eps < 1")
    T=np.log(4/eps)
    z=transform(x,T)
    fits=select(z,0.,T+1,.75*eps,methods=methods)
    if baseline:fits['prior']=joint(z,0.,T+1,.75*eps)[:2]
    return {m:(inverse(l,T),inverse(u,T)) for m,(l,u) in fits.items()}
if __name__=='__main__':
    g=np.random.default_rng(406)
    with open('tail.csv','w') as f:
        w=csv.writer(f);w.writerow('n eps method finite median_width success mean_gap'.split())
        for n in (200,500,1000):
            for eps in (.1,.2):
                z={}
                for _ in range(20):
                    x=g.exponential(size=(100,n))
                    for name,(a,b) in tail_fit(x,eps,('guard','nested','count'),True).items():
                        p=np.exp(-a)-np.exp(-b)
                        d=np.abs((a*np.exp(-a)-np.where(np.isfinite(b),b,0)*np.exp(-b))/p)
                        z.setdefault(name,[]).append(np.stack([b-a,(p>=.9)&(d<=eps),d],axis=1))
                for name,rows in z.items():
                    lens,success,gap=np.vstack(rows).T
                    w.writerow([n,eps,name,np.isfinite(lens).mean(),np.median(lens),success.mean(),gap.mean()])
