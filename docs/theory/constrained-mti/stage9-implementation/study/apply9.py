"""Use the trained direct rule on a single sample. No simulated population inputs."""
import json
import sys
import csv
from pathlib import Path
from bisect import bisect_left,bisect_right
from functools import lru_cache
from fractions import Fraction
import numpy as np
ROOT=Path(__file__).resolve().parent
SIX=ROOT.parents[1]/'stage6-implementation/study'
sys.path.insert(0,str(SIX))
import menu6

class Direct:
    """All rank decisions for T are exact at the supplied binary64 inputs."""
    def __init__(self,scan):
        self.s=s=scan
        k,n=s.k,s.n
        # Scale the graph by 8*n*den. On bridge i both pinned endpoints are fixed.
        self.offset=[5*(n*(s.z[i]+s.z[i+k])-2*s.p[-1]) for i in range(n-k)]
        self.ends=[8*r+h for r,h in zip(s.res[1:],self.offset)]
        self.scale=8*n*k*s.den
        self.factor=(8*k+2)*n*s.den
    def radius(self,b,e):
        if not (0<=b<=e and np.isfinite(e)):raise ValueError("require 0 <= b <= e")
        a,d=float(b).as_integer_ratio()
        c,f=float(e).as_integer_ratio()
        s=self.s
        def edge(q):
            i=bisect_left(self.ends,-(-q//d))
            r=8*d*s.res[i]
            if i==len(self.ends):return r
            return max(r,q-d*self.offset[i])
        g=self.factor*a
        r=max(-edge(-g),edge(g))
        if r*f>self.scale*c*d:return c,f
        return r,d*self.scale
    def ranks(self,b,e):
        s=self.s
        r,v=self.radius(b,e)
        lim=r*s.n*s.k*s.den//v
        i,j=bisect_left(s.res,-lim),bisect_right(s.res,lim)
        if i==j:return i-1,i+s.k-1
        h=s.widths.index(min(s.widths[i:j]),i,j)
        return h,h+s.k-1

@lru_cache(None)
def configuration():
    with (ROOT/'lock.csv').open() as f:
        records=[r for r in csv.DictReader(f) if r['name']=='fit_T']
    return (json.loads((SIX/'locked.json').read_text())['rate'],
            json.loads((SIX/'screen.json').read_text())['a'],records)

def apply(x,e,bootstrap_seed,u):
    """For this research experiment only, n=500, c=.9, gamma=.95.
    Supply an independent bootstrap seed and an independent Uniform[0,1) draw.
    Returning all conditional options makes the randomization explicit.
    """
    x=np.array(x,dtype=float)
    e=float(e)
    if x.shape!=(500,) or not np.isfinite(x).all() or not np.isfinite(e) or e<=0 or not 0<=u<1:
        raise ValueError('need 500 finite values, positive finite tolerance and u in [0,1)')
    if not __debug__:raise ValueError('enable Python assertions')
    def fallback(reason):
        return dict(interval=(float(x.min()),float(x.max())),count=500,status=reason)
    if len(np.unique(x))!=500:return fallback('ties, returned range')
    policy,a,records=configuration()
    try:
        s=menu6.Scan(x,467)
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            _,b,features,_=menu6.make(s,e,int(bootstrap_seed),a)
        code=menu6.code(policy,features)
        path=Direct(s)
        options=[]
        for row in records:
            if not code.startswith(row['leaf']):continue
            v=b[row['action']]
            i,j=path.ranks(v,e)
            L,U=float(s.x[i]),float(s.x[j])
            count=int(np.sum((x>=L)&(x<=U)))
            if count<467:return fallback('count check failed, returned range')
            r=Fraction(*path.radius(v,e))
            options.append(dict(action=row['action'],b=float(v),radius=float(r),prob=float(row['prob']),
                                interval=(L,U),count=count,leaf=row['leaf']))
    except (ArithmeticError,AssertionError) as exc:
        return fallback('numerical error, returned range ('+type(exc).__name__+')')
    if not options or abs(sum(z['prob'] for z in options)-1)>1.e-12:
        raise ValueError('missing or corrupt policy')
    cum=0.
    for chosen in options:
        cum+=chosen['prob']
        if u<cum:break
    return dict(**chosen,options=options,status='ok')

if __name__=='__main__':
    toy=menu6.Scan(np.array([-1.,2.**-80,.5,1.5]),2)
    assert Direct(toy).ranks(0.,0.)==(0,2)
    assert apply(np.ones(500),1.,1,.1)['count']==500
    x=np.random.default_rng(17).lognormal(0,1.25,500)
    print(apply(x,.42,461,.4))
