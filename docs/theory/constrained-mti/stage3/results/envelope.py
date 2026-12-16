"""A sharp ceiling for any interval confined to the observed range."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.optimize import brentq

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'smoke'))
from range_law import Law, interval, primitive, design


def ceiling(n,c,a,b):
    return 1-(1-b)**n-(c+a)**n+c**n-n*(b-a)*c**(n-1)


def minimum_n(c,a,b,level=.95):
    lo,hi = 1,2
    while ceiling(hi,c,a,b)<level:
        lo,hi = hi,2*hi
    while hi-lo>1:
        mid = (lo+hi)//2
        if ceiling(mid,c,a,b)<level:
            lo=mid
        else:
            hi=mid
    return hi


def check(n,c,a,b):
    # Independent integral of possible starts conditional on the span.
    width = lambda p:max(0., min(b,1-p)-max(0.,a+c-p))
    value = quad(lambda p: n*(n-1)*p**(n-2)*width(p),c,1,
                 points=[a+c,1-b],epsabs=2e-12)[0]
    assert abs(value-ceiling(n,c,a,b))<1.e-10
    assert abs(value-ceiling(n,c,1-c-b,1-c-a))<1.e-10


def run(dest=here):
    cases=design()
    rows=[]
    for (key,c), part in cases.groupby(['law_id','content']):
        law=Law(key)
        left,right,_=interval(law,np.array([c]))[0]
        a,b=left,1-c-right
        assert 0<=a<b<=1-c
        def d(u):
            return float((primitive(law,u+c)-primitive(law,u))/c)
        mpi=brentq(d,0,1-c,xtol=1.e-14)
        assert a<=mpi<=b
        if a>0: assert abs(d(a)+.1)<1.e-9
        if b<1-c: assert abs(d(b)-.1)<1.e-9
        threshold=minimum_n(c,a,b)
        for job in part.itertuples():
            n=job.n
            for l,r in [(a,b),(mpi,mpi),(0,1-c)]:
                check(n,c,l,r)
            value=ceiling(n,c,a,b)
            assert (value>=.95)==(n>=threshold)
            rows.append(dict(law_id=key,n=n,content=c,k=job.k,
                             a=a,b=b,oracle=value,first_n=threshold,
                             range_mass=ceiling(n,c,0,1-c),
                             exact_mean_oracle=ceiling(n,c,mpi,mpi)))
    out=pd.DataFrame(rows)
    ranges=pd.read_csv(here.parent/'smoke/range.csv')
    res=out.merge(ranges,on=['law_id','n','content'],validate='1:1')
    assert len(out)==108 and len(res)==36
    assert (res.joint<=res.oracle+1.e-9).all()
    assert (out.exact_mean_oracle<=out.oracle+1.e-10).all()
    out.to_csv(dest/'envelope.csv',index=False,float_format='%.12g')
    print(out[out.oracle<.95].to_string(index=False))
    print(res.groupby(['n','content']).agg({'oracle':['min','max'],'joint':['min','max']}))
if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=here)
    dest = parser.parse_args().out
    dest.mkdir(exist_ok=True, parents=True)
    run(dest)
