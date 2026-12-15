import pandas as pd,numpy as np
from scan import required
def constrained(x,k,eps):
    """Rows are sorted distinct samples. Return shortest closed feasible spans."""
    N,n=x.shape
    if not (2<=k<=n and eps>=0 and (np.diff(x)>0).all()):raise ValueError
    ix=np.arange(N);a=x[:,0].copy();b=x[:,-1].copy()
    prefix=np.c_[np.zeros(N),x.cumsum(axis=1)]
    mean=prefix[:,[-1]]/n
    for m in range(k,n):
        feasible=abs((prefix[:,m:]-prefix[:,:-m])/m-mean)<=eps
        w=np.where(feasible,x[:,m-1:]-x[:,:n-m+1],np.inf)
        j=w.argmin(axis=1)
        take=w[ix,j]<b-a
        a[take]=x[ix,j][take];b[take]=x[ix,j+m-1][take]
    return a,b
if __name__=='__main__':
    rng=np.random.default_rng(151226);sd=np.sqrt(8/810)
    source=pd.read_csv('pilot.csv.gz')
    rows=[]
    for n in (100,500,1000):
        x=np.sort(rng.beta(1,8,(2000,n)))
        k=required(n,.9)
        for e in [.05,.20,.30]:
            a,b=constrained(x,k,e*sd)
            z=source[(source.n==n)&(source.eps==e)]
            s=z[z.method=='scan'].sort_values('rep')
            assert np.allclose(s.width,(x[:,k-1:]-x[:,:n-k+1]).min(axis=1)/sd)
            p=(1-a)**8-(1-b)**8
            d=abs(8/9*(a*(1-a)**8-b*(1-b)**8)/p/sd)
            ok=(p>=.9)&(d<=e)
            w=(b-a)/sd
            frame=pd.DataFrame(dict(n=n,eps=e,rep=np.arange(len(x)),width=w,mass=p,shift=d,content=p>=.9,meanpass=d<=e,joint=ok))
            for method in ['guard','scan']:
                t=z[z.method==method].sort_values('rep')
                frame['extra_'+method]=w-t.width.values
                frame['change_'+method]=ok.astype(int)-t.joint.values
            rows.append(frame)
    out=pd.concat(rows)
    out.to_csv('direct.csv.gz',index=False)
    print(out.groupby(['n','eps']).mean().round(5).to_string())
    out.groupby(['n','eps']).agg(['mean','sem']).to_csv('direct_summary.csv')
