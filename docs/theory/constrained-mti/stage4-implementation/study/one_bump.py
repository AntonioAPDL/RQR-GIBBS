"""Conditional check for the unit-variance known-variance counterexample in theory."""
from main import *
from scipy.stats import beta
import pandas as pd

def run():
    rows=[]
    for n in (500,5000):
        w=.1/n
        k=required(n,'.90')
        h=sqrt(1.9)
        delta=3*sqrt(n/(1-w))
        prob=n*w*(1-w)**(n-1)
        cnt={'anchor':0,'upper':0}
        total=2000
        for i in range(total):
            g=np.random.default_rng([31071963,414,3,n,i])
            m,sd=8/9,sqrt(82)/9
            x=(g.exponential(size=n-1)-g.exponential(1/9,n-1)-m)/sd
            s=Scan(np.r_[x,-delta+sqrt(7)*(2*g.beta(3,3)-1)],k)
            e=.10*h
            a,b=s.select(e)
            v=sqrt(max(0,1.9-(2-1/C)*np.var(s.x[a:b+1])))
            for name,scale in [('anchor',v),('upper',h)]:
                l,r=refit(s,e,scale)[0]
                assert s.x[l]>-delta+sqrt(7)
                def stats(x):
                    y=m+sd*x
                    if y<0:
                        p=.1*np.exp(9*y)
                        moment=p*(y-1/9)
                    else:
                        sf=.9*np.exp(-y)
                        p=1-sf
                        moment=m-sf*(y+1)
                    return p,(moment-m*p)/sd
                u0,m0=stats(s.x[l])
                u1,m1=stats(s.x[r])
                cnt[name]+=int((1-w)*(u1-u0)>=.9 and abs((m1-m0)/(u1-u0)+w*delta)<=e)
        for name,j in cnt.items():
            rows.append(dict(n=n,method=name,N=total,hits=j,conditional=j/total,prob_one=prob,
                contribution=prob*(1-j/total),lower=prob*(1-beta.ppf(.975,j+1,total-j))))
    f=pd.DataFrame(rows)
    print(f.to_string(index=False))
    f.to_csv(Path(__file__).with_suffix('.csv'),index=False,float_format='%.10g')
if __name__=='__main__': run()
