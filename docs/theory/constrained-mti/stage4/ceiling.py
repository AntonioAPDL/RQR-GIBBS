"""Count-restricted feasibility under the Stage 3 law definitions."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import roots_legendre,betainc
from scipy.optimize import brentq
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'stage3/smoke'))
from range_law import Law,primitive,interval,design,E

def penalty(law,c,a,pairs,reflect,order):
    if a<=0:
        return np.zeros(len(pairs))
    def B(u):
        return primitive(law,1-u if reflect else u)
    # Conditional on the maximal rank v. Split where no trimming is needed.
    start=c+a
    stop=brentq(lambda v: float(B(v)+E*v),start,1,xtol=1e-14)
    t,w=roots_legendre(order)
    v=start+(t+1)*(stop-start)/2
    target=B(v)+E*v
    l=np.zeros_like(v)
    h=v-c
    for _ in range(48):
        m=(l+h)/2
        left=B(m)+E*m>target
        l,h=np.where(left,m,l),np.where(left,h,m)
    q=(l+h)/(2*v)
    return np.array([w@(n*v**(n-1)*betainc(n-k+1,k-1,q))*(stop-start)/2
                     if k>1 else 0 for n,k in pairs])

def run():
    frames=[]
    for (key,c),part in design().groupby(['law_id','content']):
        law=Law(key)
        a,r,_=interval(law,np.array([c]))[0]
        b=1-c-r
        n=part.n.to_numpy()
        H=1-(1-b)**n-(a+c)**n+c**n-n*(b-a)*c**(n-1)
        pairs=list(zip(n,part.k))+list(zip(n,n))
        def compute(order):
            return np.array([penalty(law,c,x,pairs,bool(i),order) for i,x in enumerate((a,r))])
        g=compute(96)
        diff=np.abs(g-compute(48))
        assert diff.max()<1e-7,(key,c,diff)
        size=len(n)
        loss=g.sum(axis=0)
        out=part[['law_id','n','content','k']].copy()
        out['span']=H
        out['low_cost'],out['high_cost']=g[:,:size]
        out['with_count']=H-loss[:size]
        out['full_range']=H-loss[size:]
        out['order_delta']=np.maximum(diff[:,:size],diff[:,size:]).max(axis=0)
        frames.append(out)
    tab=pd.concat(frames,ignore_index=True)
    assert (tab.full_range<=tab.with_count+1e-11).all()
    def match(path,field,other):
        x=tab.merge(pd.read_csv(D.parent/'stage3'/path),on=['law_id','n','content'],validate='1:1',suffixes=('','_old'))
        err=abs(x[field]-x[other]).max()
        print(path,len(x),err)
        assert len(x)==(36 if other=='joint' else 108) and err<1e-8
    match('smoke/range.csv','full_range','joint')
    match('results/envelope.csv','span','oracle')
    print(tab.order_delta.max())
    print(tab[['span','with_count','full_range']].lt(.95).sum())
    print(tab[(tab.with_count<.95)&(tab.n>tab.k)].to_string(index=False))
    tab.to_csv(D/'ceiling.csv',index=False,float_format='%.13g')
if __name__=='__main__':
    run()
