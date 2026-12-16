"""Two-budget implementation check for the uniform-mixture proof. Stream 506, suffix 20."""
from pathlib import Path
import sys
from math import sqrt
import pandas as pd
import numpy as np
from experiment import D,Scan,required
from model import Z
from scipy.special import ndtr
from scipy.stats import beta

def one(n):
    k=required(n,'.90')
    b=.01*(500/n)**.25
    w=2/n
    e=.5
    mu=e+1/n
    m=mu/w
    prob=(1-w)**n
    rows=[]
    assert b<e
    for bulk,reps in [(True,4000),(False,2000)]:
        checks=[]
        for i in range(reps):
            g=np.random.default_rng([31071963,506,20,n,int(bulk),i])
            x=g.random(n)-.5
            if not bulk:
                r=0
                while r==0: r=g.binomial(n,w)
                x[:r]+=m
            s=Scan(x,k)
            pairs=[s.select(0.),s.select(b)]
            lo,hi=s.x[np.array(pairs)].T
            # Uniform contributions to mass and moment.
            p=np.zeros(2)
            t=np.zeros(2)
            for center,weight in [(0.,1-w),(m,w)]:
                a=np.maximum(lo,center-.5)
                d=np.minimum(hi,center+.5)
                q=weight*np.maximum(0.,d-a)
                p+=q
                t+=q*(a+d)/2
            assert (p>.1).all()
            P=p>=.90
            M=abs(t/p-mu)<=e
            J=P&M
            if bulk:
                assert not np.any(J & (abs(t/p+mu)<=e))
            if i<8:
                v=Scan(-x,k)
                assert [(n-1-u,n-1-l) for l,u in pairs]==[v.select(0.),v.select(b)]
            checks.append([*P,*M,*J,M.all(),P.all(),J.any()])
        a=np.asarray(checks)
        z=dict(n=n,k=k,N=reps,b=b,m=m,w=w,bulk=bulk,prob=prob if bulk else 1-prob)
        z.update(zip(['p0','pb','m0','mb','j0','jb','m_both','p_both','either'],a.mean(axis=0)))
        hits=a[:,-1].sum()
        z['lower']=beta.ppf(.05/4,hits,reps+1-hits) if hits else 0.
        rows.append(z)
    print(n,'two-choice success',sum(r['prob']*r['either'] for r in rows),
          'lower',sum(r['prob']*r['lower'] for r in rows),'unknown at most',1-prob/2,flush=True)
    return rows

if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    rows=one(500)+one(5000)
    t=pd.DataFrame(rows)
    print(t.to_string(index=False))
    print('Known lower limit',ndtr(Z)*(1-.25*np.exp(-2)),'unknown upper',1-.5*np.exp(-2))
    out=(Path(sys.argv[1]) if len(sys.argv)>1 else D)
    out.mkdir(parents=True,exist_ok=True)
    t.to_csv(out/'example.csv',index=False,float_format='%.10g')
