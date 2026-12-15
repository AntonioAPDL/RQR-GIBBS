import numpy as np, pandas as pd
from scipy.stats import beta
from scipy.optimize import brentq
from scipy.special import ndtr
from methods import select,confidence,required
rng=np.random.default_rng(151226)
mu=1/9
sd=np.sqrt(8/810)
summary=[]; sim=[]
for n,c in sorted(set(zip(*[pd.read_csv('primary_cells.csv')[z].round(3) for z in ['n','content']]))):
    k=required(n,c)
    j=required(n,c,.975)
    g=.996 if (n,c)==(1000,.99) else .995
    B=lambda s:beta.sf(c,s,n+1-s)
    r=brentq(lambda s:B(s)-g,1,n+.99999)
    h=int(r)
    A=lambda m:float(confidence(n,m,c))
    summary.append([n,c,k,j,g,r,B(k),A(h),A(k-1),A(k),B(round(n*c))])
pd.DataFrame(summary,columns='n c k j gamma r Bk Ah Akminus Ak fixed'.split()).to_csv('design.csv',index=False)
for n in (100,500,1000):
    c=.9;k=required(n,c)
    for i in range(0,2000,50):
        x=np.sort(rng.beta(1,8,(50,n)))
        def scan(k):
            a=x[:,:n-k+1];b=x[:,k-1:];idx=np.arange(len(x)),(b-a).argmin(1)
            return a[idx],b[idx]
        for e in [.05,.20,.30]:
            out=select(x,0,1,e*sd,c,methods=['guard','nested','content'])
            out['scan']=scan(k)
            out['nominal']=scan(91*n//100 if n==100 else int(n*c)+1)
            for method,(a,b) in out.items():
                p=(1-a)**8-(1-b)**8
                d=8/9*(a*(1-a)**8-b*(1-b)**8)/p/sd
                for z in range(50):
                    sim.append([n,e,method,i+z,(b[z]-a[z])/sd,p[z],abs(d[z]),p[z]>=c,abs(d[z])<=e,p[z]>=c and abs(d[z])<=e,a[z]==0 and b[z]==1,b[z]==1])
df=pd.DataFrame(sim,columns='n eps method rep width mass displacement attained within joint full right'.split())
df.to_csv('pilot.csv.gz',index=False)
df.groupby(['n','eps','method']).mean().drop(columns='rep').to_csv('summary.csv')
