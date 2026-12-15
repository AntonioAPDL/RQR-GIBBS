"""Finite standardized displacement benchmark. No population SD used to fit."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from scan import required,confidence
from fractions import Fraction as Q
from laws import law
import numpy as np,pandas as pd
rng=np.random.default_rng(7192);rows=[]
for n in (100,500,1000,2000):
    counts={}
    for e in ('.05','.10','.20','.30'):
        p=max(Q(9,10),1/(1+Q(e)**2));k=required(n,p)
        counts[float(e)]=(float(p),k,float(confidence(n,k or n,p)))
    for key in ['B18','B25','B44','EXP','LN']:
        f,F,M,mu,sd=law(key);x=np.sort(f.rvs(size=(1200,n),random_state=rng));ii=np.arange(len(x))
        for e,(target,k,conf) in counts.items():
            if k is None:
                rows.append([key,n,e,target,k,conf,0]+[np.nan]*5)
                continue
            left=x[:,:n-k+1];right=x[:,k-1:];j=(right-left).argmin(1)
            a=left[ii,j];b=right[ii,j];p=F(b)-F(a)
            d=abs((M(b)-M(a))/p-mu)/sd;w=(b-a)/sd
            assert (d<=np.sqrt((1-p)/p)+1.e-8).all()
            rows.append([key,n,e,target,k,conf,len(x),w.mean(),w.std(ddof=1)/np.sqrt(len(w)),(p>=target).mean(),((p>=.9)&(d<=e)).mean(),d.mean()])
    print(n,counts,flush=True)
pd.DataFrame(rows,columns='law n eps target k confidence_or_range reps width se_width target_success joint mean_abs'.split()).to_csv('relative.csv',index=False)
