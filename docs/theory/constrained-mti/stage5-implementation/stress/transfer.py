"""Stress evaluation using only the selectors frozen by the main study."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import log, sqrt
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtri, rel_entr
from scipy.optimize import brentq

D=Path(__file__).resolve().parent
STUDY=D.parent/'study'
sys.path.insert(0,str(STUDY))
from menu import Scan, make, path, decide
import transfer_laws as L
from model import required, old

TARGET=.95
NCELL=41
METHODS=['fixed','adaptive','common','boot','zero']
SELF=['common','boot','zero']
CHECK={'LN','Matched','pair200','pair500'}
SETS=['full','guard','menu']

def interval(mean,n):
    x=float(np.clip(mean,0,1))
    m=log(2*NCELL*(len(METHODS)+len(SETS))/.05)/n
    def solve(p):
        return rel_entr(x,p)+rel_entr(1-x,1-p)-m
    lower=brentq(solve,0,x,xtol=1e-14) if x else 0.
    upper=brentq(solve,x,1,xtol=1e-14) if x<1 else 1.
    return max(0,lower-1e-12),min(1,upper+1e-12)

def oracle(F,r):
    """F has a row per replicate (shortest, increment, attainable)."""
    a=np.sort(F[:,1])
    t=r*len(a)
    feasible=np.isfinite(a).sum()
    if t>feasible+1e-8: return np.nan
    t=min(t,feasible)
    j=int(t)
    marginal=(t-j)*a[j] if t>j else 0.
    return F[:,0].mean()+(a[:j].sum()+marginal)/len(a)

def quantities(key,c,s,e,pairs):
    sd=L.moments(key)[1]
    i,j=np.array(pairs,dtype=int).T
    x=s.x[np.stack((i,j))]
    (pl,pu),(ml,mu)=L.score(key,x)
    prob=pu-pl
    d=(mu-ml)/prob
    assert np.all((prob>0)&(prob<=1)&np.isfinite(d)&(j-i+1>=s.k))
    ok=(prob>=c)&(abs(d)<=e)
    w=(x[1]-x[0])/sd
    return np.stack((ok,w,prob>=c,d < -e,d > e),axis=1)

def evaluate(key,c,s,e,seed,t0,prob,policies,rev=None):
    pair,bd,f=make(s,e,seed,t0=t0,prob=prob)
    names=policies['menu']+['boot','zero']
    assert len(names)==len(set(names)) and 'common' in names
    def weights(features):
        q=[decide(policies[m],features) for m in METHODS[:2]]+[{a:1.} for a in SELF]
        A=np.array([[p.get(name,0.) for name in names] for p in q])
        assert np.all(A>=0) and np.max(abs(A.sum(axis=1)-1))<1.e-12
        assert not A[:2,-2:].any()
        return A
    A=weights(f)
    if rev is not None:
        op,ob,of=make(rev,e,seed,t0=t0,prob=prob)
        assert max(abs(of-f))<1e-10 and np.array_equal(weights(of),A)
        for a,(i,j) in pair.items():
            assert op[a]==(s.n-1-j,s.n-1-i) and ob[a]==bd[a]
    full=path(s,0.,e)
    guard=path(s,bd['lower'],bd['common'])
    ids={p:i for i,p in enumerate(full)}
    M=[pair[a] for a in names]
    assert set(M[:-2])<=set(guard)<=set(full)
    V=quantities(key,c,s,e,full)
    v=V[[ids[x] for x in M]]
    # All outputs use the true population event, with empirical violations separately.
    b=np.array([bd[a] for a in names])
    bad=np.array([not s.balanced(pair[a],bd[a]) for a in names])
    assert all(x[1]-x[0]+1==s.k+1 for x,m in zip(M,bad) if m)
    obs=A@np.column_stack((v,b==0,bad))
    oracles=[]
    for sub in [V,V[[ids[x] for x in guard]],v[:-2]]:
        w=sub[:,1]
        q=sub[:,0]>0
        w0=min(w)
        inc=min(w[q])-w0 if q.any() else np.inf
        oracles.append((w0,inc,q.any()))
    assert max(obs[:,0])<=oracles[0][-1]+1e-12
    assert max(obs[:3,0])<=oracles[-1][-1]+1e-12
    return obs,A,v[:,1],np.array(oracles)

def digest(rows):
    return sha256(json.dumps(rows,allow_nan=True,sort_keys=True).encode()).hexdigest()

def summaries(meta,out):
    obs,A,W,F=(np.array(x) for x in zip(*out))
    # obs indexed by sample and method. A is conditional action distribution.
    n=len(obs)
    asserts=meta.copy()
    for j,name in enumerate(SETS):
        r=F[:,j,2].mean()
        lo,hi=interval(r,n)
        asserts.update({f'{name}_R':r,f'{name}_lo':lo,f'{name}_hi':hi,
                        f'{name}_W95':oracle(F[:,j],.95)})
    assert np.all(F[:,0,2]>=F[:,1,2]) and np.all(F[:,1,2]>=F[:,2,2])
    order=np.argsort(W.ravel())
    rows=[]
    prior=obs[:,0,0]
    for j,method in enumerate(METHODS):
        x=obs[:,j]
        r,w,mass,low,high,clip,bad=x.mean(axis=0)
        lo,hi=interval(r,n)
        assert r<=mass+1e-10 and r<=1-low-high+1e-10
        for k in range(3 if j<=2 else 1):
            assert w+1e-9>=oracle(F[:,k],r)
        cum=np.cumsum(A[:,j].ravel()[order])
        assert abs(cum[-1]/n-1)<1.e-10
        quant=W.ravel()[order][np.searchsorted(cum,n*np.array([.5,.9,.99]))]
        dj=x[:,0]-prior
        dw=x[:,1]-obs[:,0,1]
        gains=(x[:,0]*(1-prior)).mean() if j else 0.
        losses=((1-x[:,0])*prior).mean() if j else 0.
        assert abs(gains-losses-dj.mean())<1e-10
        rows.append(dict(**meta,method=method,joint=r,lo=lo,hi=hi,width=w,
                         median=quant[0],p90=quant[1],p99=quant[2],
                         mass=mass,below=low,above=high,clip=clip,closed_miss=bad,
                         gains=gains,losses=losses,dJ=dj.mean(),seJ=dj.std(ddof=1)/sqrt(n),
                         dW=dw.mean(),seW=dw.std(ddof=1)/sqrt(n)))
    return rows,asserts

def run(job):
    key,n,none,R,policies=job
    c=.5 if key=='contact' else .9
    k=required(n,str(c))
    prob=.95/old.calibration(c,0.)[2]
    t0=ndtri(prob)
    specs=L.budgets(key,n)
    table={label:[] for label,e in specs}
    h=sha256()
    for i in range(R):
        try:
            x,seed=L.draw(key,n,i,none,test=R!=2000)
            h.update(x.astype('<f8').tobytes())
            h.update(seed.to_bytes(8,'little'))
            s=Scan(x,k)
            rev=Scan(-x,k) if key in CHECK else None
            for label,e in specs:
                table[label].append(evaluate(key,c,s,e,seed,t0,prob,policies,rev))
        except Exception as ex:
            raise RuntimeError(f"failed stress key {(key,n,none,i)}") from ex
    meta=dict(law=key,n=n,mode="none" if none else "iid",N=R,c=c,k=k)
    row,checks=[],[]
    for label,e in specs:
        a,b=summaries(dict(**meta,setting=label,e=e),table[label])
        row.extend(a)
        checks.append(b)
    mass=(1-L.MIX[key][0])**n if key in L.MIX else None
    return row,checks,dict(**meta,p_none=mass,draws=h.hexdigest(),
                           reflected=len(specs)*R if key in CHECK else 0)

def mock():
    # Only for arithmetic and restart checks, unrelated to fitted or selected policies.
    a={'price':.25,'leverage':.5,'rows':{format(i,'03b'):{'common':.7,'lower':.3} for i in range(8)}}
    b={'price':.10,'leverage':.6,'rows':{format(i,'03b'):{'midL':1.} for i in range(8)}}
    return dict(fixed=a,adaptive=b,menu=['common','midC','project','midL','lower'])

def batch(pol,R,njobs):
    stream=[(*j,R,pol) for j in L.designs()]
    if njobs==1: return list(map(run,stream))
    with ProcessPoolExecutor(njobs) as pool: return list(pool.map(run,stream))

def smoke():
    L.verify()
    m=mock()
    assert digest(batch(m,3,1))==digest(batch(m,3,2))
    print('Matched serial and parallel synthetic-policy arithmetic on 41 stress cells.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--out',type=Path,default=D)
    args=parser.parse_args()
    assert __debug__
    if args.test:
        smoke()
        return
    p=json.loads((STUDY/'locked.json').read_text())
    L.verify()
    full=batch(p,2000,args.jobs)
    rows,oracle_rows,hashes=[],[],[]
    for a,b,h in full:
        rows.extend(a)
        oracle_rows.extend(b)
        hashes.append(h)
        print(h['law'],h['n'],h['mode'],len(b),'cells',flush=True)
    assert len(rows)==NCELL*len(METHODS) and len(oracle_rows)==NCELL and len(hashes)==19
    args.out.mkdir(exist_ok=True,parents=True)
    for records,name in [(rows,'transfer'),(oracle_rows,'existence'),(hashes,'seeds')]:
        pd.DataFrame(records).to_csv(args.out/(name+'.csv'),index=False,float_format='%.10g')
    print(len(rows),'rows,',sum(r['reflected'] for r in hashes),'reflection checks')

if __name__=='__main__':
    main()
