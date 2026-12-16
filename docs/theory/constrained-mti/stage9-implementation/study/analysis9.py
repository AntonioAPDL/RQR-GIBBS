"""Monte Carlo limits conditional on frozen selectors. Width contrasts are asymptotic."""
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm
from scipy.special import xlogy
from pathlib import Path
laws=['Matched','LN']
gate=[('fixC_T','fixC_C'),('fit_T','fit_C'),('fit_T','fit_E')]
extra=[('fixC_C','fixC_C0'),('fit_C','fit_C0'),('fit_T','fit_T1'),('fixC_T','fixC_T1'),
       ('fit_EP','fit_E'),('fit_T','fit_EP'),('fixC_T','fixC_P'),('fit_T','fit_C0'),
       ('zero_T','zero_E'),('plugin_T','plugin_E'),('two_T','two_E')]
pairs=gate+extra
def lower(x,n,tau):
    x=min(1.,max(0.,x))
    if x==0:return 0.
    if x==1:return np.exp(-tau/n)
    f=lambda v:xlogy(x,x/v)+xlogy(1-x,(1-x)/(1-v))-tau/n
    if x<=1e-18 or f(1e-18)<=0:return 0.
    return max(0.,brentq(f,1e-18,x,xtol=1e-15)-2e-15)
def kl(x,n,tau):return lower(x,n,tau),1-lower(1-x,n,tau)
def delta_ci(d):
    # joint success differences split into nonnegative components in [0,1]
    a,b=kl(np.maximum(d,0.).mean(),len(d),np.log(4*2*len(pairs)/.015))
    c,f=kl(np.maximum(-d,0.).mean(),len(d),np.log(4*2*len(pairs)/.015))
    return a-f,b-c
def save(rows,path):
    pd.DataFrame(rows).to_csv(path,index=False,float_format='%.12g')
def summary(dest,j,N,names,X,diags,tail,h,stream):
    from main9 import metrics,diag_names
    if stream==901:np.savez(dest/('pilot%d.npz'%j),X=X,names=names)
    law=laws[j];base=dict(law=law,N=N)
    def write(rows,label):save(rows,dest/(law+'_'+label+'.csv'))
    z={name:X[:,k,:] for k,name in enumerate(names)}
    rows=[]
    for name,a in z.items():
        assert a[:,0].min()>=0 and a[:,0].max()<=1+1e-14 and np.isfinite(a).all()
        stats=a.mean(0)
        lo,hi=kl(stats[0],N,np.log(2*2*len(z)/.02))
        rows.append(dict(**base,name=name,**dict(zip(metrics,stats)),lo=lo,hi=hi,
           width_se=a[:,1].std(ddof=1)/np.sqrt(N)))
    write(rows,'rates')
    rows=[]
    for left,right in pairs:
        d=z[left][:,:2]-z[right][:,:2]
        J,w=d.mean(0);sj,sw=d.std(0,ddof=1)/np.sqrt(N)
        jlo,jhi=delta_ci(d[:,0])
        span=norm.isf(.015/(4*len(gate)))*sw if (left,right) in gate else None
        batch=d[:,1].reshape(20,-1).mean(1)
        rows.append(dict(**base,left=left,right=right,deltaJ=J,jlo=jlo,jhi=jhi,
            J_se=sj,deltaW=w,W_se=sw,wlo=w-span if span else None,whi=w+span if span else None,
            batch_se=batch.std(ddof=1)/np.sqrt(20),max_abs=max(abs(d[:,1])),
            q99=np.quantile(abs(d[:,1]),.99),min_batch=batch.min(),max_batch=batch.max()))
    write(rows,'contrasts')
    dec=[]
    def avg(x):return x.mean(0)
    for a in ['C0','C','T']:
        y00=z['fixE_E'][:,:2]
        y01=z['fixE_'+a][:,:2]
        y10=z['fixC_E'][:,:2]
        y11=z['fixC_'+a][:,:2]
        for key,d in [('total',y11-y00),('selector_first',y10-y00),('then_fit',y11-y10),
                      ('fit_first',y01-y00),('then_selector',y11-y01),('interaction',(y11-y10)-(y01-y00))]:
            dec.append(dict(**base,arm=a,step=key,dJ=d[:,0].mean(),dW=d[:,1].mean(),
                        seJ=d[:,0].std(ddof=1)/np.sqrt(N),seW=d[:,1].std(ddof=1)/np.sqrt(N)))
    write(dec,'decomposition')
    write([dict(**base,stream=stream,key=h,**dict(zip(diag_names,diags.mean(0))))],'diag')
    rows=[]
    for key,items in zip(['fixC_C0','fixC_C','fixC_T','fit_E','fit_C','fit_T','plugin_T','two_T','zero_T'],zip(*tail),strict=True):
        w,r=np.concatenate(items,axis=1)
        order=np.argsort(w)
        assert abs(r.sum()-N)<1e-7 and abs(w@r/N-z[key][:,1].mean())<1e-9
        q=w[order][np.searchsorted(np.cumsum(r[order]),N*np.array([.5,.95,.99,.999]))]
        rows.append(dict(**base,name=key,median=q[0],p95=q[1],p99=q[2],p999=q[3],max=w.max()))
    write(rows,'tails')
def planning(path):
    rows=[]
    for j in range(2):
        x=np.load(path/('pilot%d.npz'%j))
        z=dict(zip(x['names'],x['X'].transpose(1,0,2)))
        rng=np.random.default_rng([31071963,901,j,98])
        R=500000
        # Paired nonparametric bootstrap to quantify pilot SD instability.
        W=np.stack([(z[u]-z[v])[:,1] for u,v in gate],1)
        v=np.array([W[rng.integers(0,len(W),len(W))].std(0,ddof=1) for _ in range(500)])
        sd=np.maximum(W.std(0,ddof=1)*1.15,np.quantile(v,.95,axis=0))
        for k,(u,w) in enumerate(gate):
            d=z[u][:,0]-z[w][:,0]
            a,b=[np.maximum(t,0).mean() for t in (d,-d)]
            tau=np.log(4*2*len(pairs)/.015)
            budget=norm.isf(.015/(4*len(gate)))*sd[k]
            rows.append(dict(law=laws[j],contrast=u+'-'+w,sd=W[:,k].std(ddof=1),sd_plan=sd[k],
                      width_n=np.ceil((budget/.01)**2),width_half=budget/np.sqrt(R),
                      prob_half=a-b-lower(a,R,tau)+1-lower(1-b,R,tau)))
    save(rows,path/'precision.csv')
if __name__=='__main__':
    import sys
    planning(Path(sys.argv[1]))
