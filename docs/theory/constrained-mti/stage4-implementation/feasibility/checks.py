"""Independent analytic and enumerative controls for feasibility calculations."""
import csv
from decimal import Decimal as D, localcontext
from math import comb
import sys
import numpy as np
from enclose import S, B, R, approx
from certify import BASE, HERE, classify, cutoff

sys.path.insert(0,str(BASE/"stage3/smoke"))
from laws import IDS, Law, design


def uniform(n,k,c,e):
    """Integrate the conditional error over v for standardized Uniform."""
    with localcontext() as ctx:
        ctx.prec=72
        p=D(c)/100
        w=1-D(e)/100/D(3).sqrt()
        full=1-p**n-n*(1-p)*p**(n-1)
        if w<=p:
            return full
        x=(w+p)/2
        fail=x**n-p**n-n*(x-p)*p**(n-1)
        for i in range(n-k+1,n):
            t=n-1-i
            fail+=n*comb(n-1,i)*sum(
                comb(t,j)*(-2)**j*w**(t-j)*(w-x)**(i+j+1)/(i+j+1)
                for j in range(t+1))
        return full-2*fail


def test_uniform():
    cases=0
    for c in (50,90):
        for e in (0,5,10,90):
            values=[]
            for k in (2,6,9,10):
                truth=uniform(10,k,c,e)
                x,_=classify('uniform',10,c,k,e)
                assert D(x.l)/S-D('1e-20')<=truth<=D(x.h)/S+D('1e-20')
                values.append(float(truth))
                cases+=1
            assert np.all(np.diff(values)<=1e-14)
            if e==0:
                assert values[-1]<1e-25
            if e==90:
                assert values[0]==values[-1]
                assert cutoff('uniform',False,c*R//100,e,c*R//100)==(0,0)
            if e==5:
                assert values[0]<1-(c/100)**10-10*(1-c/100)*(c/100)**9
            if e:
                assert np.all(np.array(values)>=before-1e-15)
            before=np.array(values)
    print(cases,'uniform comparisons, monotonicity, zero allowance and saturation passed')


def test_grid():
    tab=list(csv.DictReader((HERE/'bounds.csv').open()))
    assert len(tab)==324
    original={(r.law_id,r.n,round(100*r.content),r.k)
              for r in design().itertuples()}
    for e in ('5','10','20'):
        data=[row for row in tab if row['e_pct']==e]
        actual={(r['law'],int(r['n']),int(r['content_pct']),int(r['k'])) for r in data}
        assert original==actual and len(actual)==108
        for r in data:
            lo,hi,obs,l,h=[D(r[v]) for v in ('lower_k','upper_k','observed_lower',
                                               'lower_range','upper_range')]
            assert 0<=l<=obs<=hi<=1 and 0<=lo<=hi and l<=h<=1
            assert hi<D('.95') or obs>=D('.95')
            assert (hi<D('.95'))==(r['classification']=='excluded')
            assert (l>=D('.95'))==(r['classification']=='range_ok')
            if r['n']==r['k']:
                assert l==lo and h==hi
    for law in IDS:
        dist=Law(law)
        for t in [1,10,100,250,475,750,925,999]:
            i=(R*t)//1000
            x=B(law,i)
            other=float(dist.stats(dist.q(i/R))[-1])
            assert abs((x.l+x.h)/(2*S)-other)<1e-9
            assert abs(approx(law,i/R)-other)<1e-9
    print('324 classifications, exact scan designs and 96 independent primitive checks passed')


def test_repairs():
    """Diagnostic only. Exhaustively enumerate observed endpoints in four gap cells."""
    size=20000
    for row in csv.DictReader((HERE/'bounds.csv').open()):
        if row['classification']!='observed_repair':
            continue
        n,k,c=int(row['n']),int(row['k']),int(row['content_pct'])/100
        e=int(row['e_pct'])/100
        key=row['law']
        dist=Law(key)
        gen=np.random.default_rng([31071963,415,IDS.index(key)+1,n])
        j=n-k+1
        assert 2*j<n
        # Cumulative independent spacings through ranks 1:j and k:n.
        z=gen.exponential(size=(size,2*j+1))
        z[:,j]=gen.gamma(n-2*j+1,size=size)
        u=np.cumsum(z,axis=1)[:,:-1]/z.sum(axis=1,keepdims=True)
        assert np.all(np.diff(u,axis=1)>0)
        M=dist.stats(dist.q(u))[-1]
        def passes(a,b):
            p=u[:,b]-u[:,a]
            return (p>=c)&(abs(M[:,b]-M[:,a])<=e*p)
        full=passes(0,-1)
        partial=full.copy()
        observed=full.copy()
        for a in range(j):
            for b in range(j+a,2*j):
                ok=passes(a,b)
                observed|=ok
                if a==0 or b==2*j-1:
                    partial|=ok
        def criterion(data,flip=False):
            l,v=data[:,0],data[:,-1]
            def prim(t):
                ix=(t>0)&(t<1)
                out=np.zeros_like(t)
                out[ix]=dist.stats(dist.q(1-t[ix] if flip else t[ix]))[-1]
                return out
            a=np.maximum(0,np.minimum(v-c,data[:,j-1]))
            b=np.minimum(1,np.maximum(l+c,data[:,j]))
            return ((v-l>=c)&(prim(v)-prim(a)>=-e*(v-a))&
                    (prim(b)-prim(l)<=e*(b-l)))
        continuous=criterion(u)
        assert np.array_equal(continuous,criterion(1-u[:,::-1],True))
        assert np.all(full<=partial) and np.all(partial<=observed) and np.all(observed<=continuous)
        for q,lower,upper in ((full,'lower_range','upper_range'),
                              (continuous,'lower_k','upper_k'),
                              (partial,'observed_lower','upper_k')):
            assert float(row[lower])-.012<=q.mean()<=float(row[upper])+.012
        print(key,c, 'of',size,'range/one-sided/pairs/continuous',
              *(x.sum() for x in (full,partial,observed,continuous)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    test_uniform()
    test_grid()
    test_repairs()
