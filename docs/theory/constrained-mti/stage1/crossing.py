"""Development diagnostic for the deterministic-design crossing theorem.
Uses sorted iid samples. No use of the manuscript production simulation.
"""
import numpy as np
import pandas as pd
from scipy.stats import beta, expon, kstest
from scipy.special import betainc
from scipy.optimize import brentq

def components(name):
    if name=='exp':
        return expon(),lambda y:1-(1+y)*np.exp(-y)
    a,b=map(int,name[1:])
    return beta(a,b),lambda y:a/(a+b)*betainc(a+1,b,y)

def diagnostic(name,n,seed,rep=3000):
    f,M=components(name)
    p=.9
    k=int(round(p*n))
    e=.10*f.std()
    rng=np.random.default_rng(seed)
    def gap(u):return (M(f.ppf(u+p))-M(f.ppf(u)))/p-f.mean()+e
    u0=brentq(gap,1.e-9,1-p-1.e-9)
    a,b=f.ppf([u0,u0+p])
    ga,gb=1/f.pdf(np.array([a,b]))
    assert gb>ga
    data=[]
    for i in range(0,rep,50):
        y=np.sort(f.rvs(size=(min(50,rep-i),n),random_state=rng))
        s=np.c_[np.zeros(len(y)),np.cumsum(y,axis=1)]
        g=s[:,k:]-s[:,:-k]-k*(s[:,[-1]]/n-e)
        width=y[:,k-1:]-y[:,:n-k+1]
        ok=(g>=0)&(g<=2*k*e)
        j=ok.argmax(axis=1)
        h=np.where(ok,width,np.inf).argmin(axis=1)
        row=np.arange(len(y))
        valid=ok.any(axis=1)&(j>0)&(j<n-k)
        indicator=((y>=a)&(y<=b))
        zp=(indicator.sum(1)-n*p)/np.sqrt(n)
        zd=((indicator*(y-f.mean()+e)/p).sum(1)-(s[:,-1]-n*f.mean()))/np.sqrt(n)
        jump=y[row,j+k-1]-y[row,j-1]
        v=g[row,j]/jump
        # Only the first forward spacing is needed for diagnostics.
        upper=n*(y[row,np.minimum(j+k,n-1)]-y[row,j+k-1])/gb
        lower=n*(y[row,j+1]-y[row,j])/ga
        saving=n*(width[row,j]-width[row,h])
        residual=g[row,h]/(b-a)-(v+h-j)
        data.append(np.c_[v,h-j,saving,upper,lower,zp,zd,residual][valid])
    z=np.vstack(data)
    v,lag,save,up,lo,zp,zd,res=z.T
    ratio=ga/gb
    pos=save>0
    rho=np.corrcoef(z.T)[0:5,5:7]
    return dict(law=name,n=n,reps=rep,used=len(v),seed=seed,p0=(lag==0).mean(),
                limit_p0=1-ratio,se_p0=np.sqrt((lag==0).mean()*(lag>0).mean()/len(v)),
                uniform_KS=kstest(v,'uniform').statistic,
                up_mean=up.mean(),lo_mean=lo.mean(),lag_median=np.median(lag),
                mean_gain_if_pos=save[pos].mean(),limit_gain_if_pos=1/(1/ga-1/gb),
                gain_KS=kstest(save[pos]*(1/ga-1/gb),'expon').statistic,
                max_abs_global_corr=abs(rho).max(),p90_abs_remainder=np.quantile(abs(res),.9))
if __name__=='__main__':
    rows=[]
    for i,law in enumerate(['exp','B18','B25']):
        for n in [500,2000,10000]:
            r=diagnostic(law,n,10572+n+100000*i)
            rows.append(r)
            pd.DataFrame(rows).to_csv('crossing.csv',index=False)
            print(law,n,r['p0'],r['limit_p0'],flush=True)
