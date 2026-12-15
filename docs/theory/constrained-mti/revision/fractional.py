"""Exact unpenalized MTI over a continuum of tilts at integer mass.
The width is measured on the closed hull. Distinct sorted rows only."""
import numpy as np, pandas as pd
from laws import law
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from scan import required

def solve(x,k,e):
    n=x.shape[1]
    if not (2<=k<=n and np.all(np.diff(x)>0)):raise ValueError
    row=np.arange(len(x))
    eps=np.broadcast_to(e,len(x))
    s=np.c_[np.zeros(len(x)),x.cumsum(axis=1)]
    d=(s[:,k:]-s[:,:-k])/k-s[:,[-1]]/n
    w=x[:,k-1:]-x[:,:n-k+1]
    good=np.abs(d)<=eps[:,None]
    single=np.where(good,w,np.inf)
    if k==n:
        return x[:,0],x[:,-1],np.zeros(len(x)),np.zeros(len(x)),eps>=0
    bracket=(d[:,:-1]<=eps[:,None])&(d[:,1:]>=-eps[:,None])
    pair=np.where(bracket,x[:,k:]-x[:,:n-k],np.inf)
    i=single.argmin(1);j=pair.argmin(1)
    use=pair[row,j]<single[row,i]
    idx=np.where(use,j,i)
    lo=d[row,idx];hi=d[row,np.minimum(idx+1,n-k)]
    target=np.clip(0.,lo,hi)
    t=np.where(use,(target-lo)/np.where(hi>lo,hi-lo,1.),0.)
    ok=((np.isfinite(single[row,i]))|use)&(eps>=0)
    return x[row,idx],x[row,idx+k-1+use.astype(int)],lo+t*(hi-lo),t,ok

def run():
    rng=np.random.default_rng(91214);rows=[]
    for n in [500,1000,2000]:
        k=required(n,.9);print(n,k,flush=True)
        for dist in ['B18','B25','B44','EXP','LN']:
            f,F,M,mu,sd=law(dist)
            x=np.sort(f.rvs(size=(1200,n),random_state=rng))
            lo,hi,_,_,_=solve(x,k,.1*sd)
            z=(x>=lo[:,None])&(x<=hi[:,None])
            avg=(x*z).sum(1)/z.sum(1)
            psi=z*(x-avg[:,None])/z.mean(1,keepdims=True)-(x-x.mean(1,keepdims=True))
            se=psi.std(1)/np.sqrt(n)
            for method,e in [('mpi',0.),('plain',.1*sd),('inward',.1*sd-1.645*se),('loose',np.inf)]:
                a,b,d,t,ok=solve(x,k,e)
                p=F(b)-F(a);D=abs((M(b)-M(a))/p-mu)/sd
                w=(b-a)/sd
                assert (np.abs(d[ok])<=np.broadcast_to(e,len(x))[ok]+1e-10).all()
                assert (np.sum((x>=a[:,None])&(x<=b[:,None]),axis=1)==k+(t>0).astype(int))[ok].all()
                rows.append([dist,n,k,method,len(x),ok.mean(),np.mean(w[ok]),np.mean((t>0)[ok]),np.mean(ok&(p>=.9)),np.mean(ok&(D<=.1)),np.mean(ok&(D<=.1)&(p>=.9)),np.mean(D[ok])])
            pd.DataFrame(rows,columns='law n k method reps returned width fractional mass shift joint mean_abs'.split()).to_csv('fractional.csv',index=False)
if __name__=='__main__':run()
