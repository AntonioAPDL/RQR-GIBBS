"""Diagnostic of Theorem 8. No historical comparison seeds or target-data tuning."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'revision'))
from fractional import solve
from laws import law
from scan_limit import required,calibration
import numpy as np
import pandas as pd

def main():
    c=.90
    # For the constant conservative version use rho=0. For the plug-in version
    # interpolate the one-dimensional continuous population root on a fine grid.
    grid=np.linspace(0,.9999,101)
    from scan_limit import bvn,brentq
    z=calibration(c,0.)[1]
    table=np.array([brentq(lambda b:bvn(z,b,r)-.95,1.,3.) for r in grid])
    results=[]
    reps=2000
    for n in (500,2000,5000):
        k=required(n,c)
        for ix,dist in enumerate(['B18','B25','EXP','LN','B44']):
            seed=812935+n+ix*10000
            rng=np.random.default_rng(seed)
            f,F,M,mu,sd=law(dist)
            e=.1*sd
            data=[]
            for _ in range(reps//40):
                x=np.sort(f.rvs(size=(40,n),random_state=rng))
                a,b,_,_,ok=solve(x,k,e)
                assert ok.all()
                j=(x>=a[:,None])&(x<=b[:,None])
                m=(x*j).sum(1)/j.sum(1)
                d=m-x.mean(1)
                influence=j*(x-m[:,None])/j.mean(1,keepdims=True)-(x-x.mean(1,keepdims=True))
                scale=influence.std(1)
                r=np.minimum(c*abs(d)/(np.sqrt(c*(1-c))*scale),1-1/n)
                for label,t in [('uncorrected',0.),('common',table[0]),('plugin',np.interp(r,grid,table))]:
                    budget=e-scale*t/np.sqrt(n)
                    l,u,_,_,valid=solve(x,k,np.maximum(0.,budget))
                    assert valid.all() and ((x>=l[:,None])&(x<=u[:,None])).sum(1).min()>=k
                    p=F(u)-F(l);D=(M(u)-M(l))/p-mu
                    data.append(pd.DataFrame(dict(method=label,width=(u-l)/sd,zero=budget<=0,
                                                  mass=p>=c,meanpass=abs(D)<=e,joint=(p>=c)&(abs(D)<=e))))
            df=pd.concat(data)
            for method,v in df.groupby('method'):
                results.append([dist,n,k,seed,method,reps,v.zero.mean(),v.width.mean(),v.mass.mean(),
                                v.meanpass.mean(),v.joint.mean(),v.joint.sem()])
            pd.DataFrame(results,columns='law n k seed method reps clipped width mass meanpass joint se_joint'.split()).to_csv('calibration.csv',index=False)
            print(n,dist,k,flush=True)
if __name__=='__main__':main()
