"""Analyze stream 507 once using validation prices and a predeclared error budget."""
import json
import numpy as np
import pandas as pd
from scipy.special import kl_div
from scipy.optimize import brentq
from witness import bet_lower, H, TAIL

def lower(x,n):
    if x<=0: return 0.
    return max(0.,brentq(lambda t: n*(kl_div(x,t)+kl_div(1-x,1-t))+np.log(.0025),0,x)-3e-12)

def weakest(contrast,price):
    # Invert only if a contrast might reduce the current minimum.
    lo=np.inf
    for j,f in [(1,.12),(0,.20)]:
        b=H[j]+price
        d=contrast[j]
        for k in np.argsort(d.mean(0)):
            x=np.maximum(d[:,k],-b)
            m=lo+TAIL[j]
            if np.isfinite(m) and m>-b and np.log1p(f*(x-m)/(b+m)).sum()+np.log(.01)>1e-7:
                continue
            new=bet_lower(x,b,f,.01)-TAIL[j]
            if new<lo:
                lo=new
                where=j,int(k)
    return lo,where

def analyze(ln,mat,prices,out,G,ACTIONS,LAWS,CFG_HASH,R):
    cfg=json.loads(prices.read_text())
    assert cfg['policy']==CFG_HASH
    costs=np.stack([ln[0][:,2:],mat[0][:,2:]])
    ok=np.stack([ln[0][:,:2],mat[0][:,:2]])
    assert costs.shape==ok.shape==(2,R,2)
    perf=[]
    results=[]
    for i,name in enumerate(['C','E']):
        for j,law in enumerate(LAWS):
            w=costs[j,:,i]
            r=ok[j,:,i].mean()
            perf.append(dict(policy=name,law=law,n=500,N=R,joint=r,lower=lower(r,R),
                             mean_width=w.mean(),width_se=w.std(ddof=1)/np.sqrt(R),
                             sha=(ln,mat)[j][1]))
        for goal in ['matched','target95']:
            price=cfg['prices'][i if goal=='matched' else 2]
            target=ok[1,:,i] if goal=='matched' else np.full(R,.95)
            # min{width, width_success - price} is exact for price >=0.
            base=np.minimum(mat[2],mat[3]-price)+price*target[:,None]
            d=base[None,:,:]-costs[:,:,i,None]
            lower_gap,(j,k)=weakest(d,price)
            sample=d.mean(1)
            results.append(dict(policy=name,goal=goal,price=price,relaxed_estimate=sample.min(),
                                lower=lower_gap,limiting_law=LAWS[j],
                                limiting_action=ACTIONS[k-G] if k>=G else 'bin'+str(k),
                                max_tail_count=int((d<-(H[:,None,None]+price)).sum(axis=1).max())))
            print(results[-1],flush=True)
            del d,base
    for table,rows in [('gaps',results),('rates',perf)]:
        df=pd.DataFrame(rows)
        df.to_csv(out/(table+'.csv'),index=False,float_format='%.12g')
        print(df.to_string(index=False))
