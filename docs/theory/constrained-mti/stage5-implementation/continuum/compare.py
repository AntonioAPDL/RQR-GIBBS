"""Independent dual checks for the continuum of sample-relative allowances."""
from pathlib import Path
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
import argparse, hashlib, json, sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/d) for d in ('study','dual')]
from menu import NAMES, Scan, make, trajectory, decide
from main import DISTS

G = 256
R = 40000
INDEX = np.arange(G+1)
LAWS = ['LN','Matched']
POLICIES = ['adaptive','dense_adaptive']
ACTIONS = NAMES[:12]
CFG = HERE.parent/'study'/'locked.json'
CFG_HASH = hashlib.sha256(CFG.read_bytes()).hexdigest()
assert CFG_HASH=='96140b321163bad8063f4ad7128b8a2e018772eb4bb037109c4fdda05ee450ad'
Z = json.loads(CFG.read_text())

def weights(features):
    return np.array([[r.get(a,0.) for a in ACTIONS] for r in
                    [decide(Z[p],features) for p in POLICIES]])

def bin_indices(knots,lo,hi):
    """Index of last change at or before t=i/G, exact at simultaneous boundaries."""
    if lo==hi:
        assert len(knots)==1
        return np.zeros(G+1,dtype=int)
    left,right = Fraction(lo),Fraction(hi)
    scaled = [(k-left)*G/(right-left) for k in knots]
    cut = [-(-q.numerator//q.denominator) for q in scaled]
    assert cut[0]==0 and cut[-1]<=G
    return np.searchsorted(cut,INDEX,side='right')-1

def row(stream,h,i):
    law = DISTS[LAWS[h-1]]
    key=[31071963,stream,h,500,i]
    x=law.q(np.random.default_rng(key).random(500))
    seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
    e=.1*law.sd
    s=Scan(x,467)
    pairs,b,f=make(s,e,seed)
    lo,hi=b['lower'],b['common']
    knots,ids=zip(*trajectory(s,lo,hi))
    mapping={pair:d for d,pair in enumerate(ids)}
    a=np.array([mapping[pairs[n]] for n in ACTIONS])
    u,v=np.asarray(ids).T
    l,r=s.x[u],s.x[v]
    p=law.cdf(r)-law.cdf(l)
    d=(law.m(r)-law.m(l))/p-law.mu
    w=(r-l)/law.sd
    j=(p>=.9)&(abs(d)<=e)
    assert np.all(np.diff(w)<=0) and np.isfinite(d).all() and np.all(v-u+1>=467)
    probs=weights(f)
    assert probs.min()>=0 and np.max(np.abs(probs.sum(1)-1))<1e-12
    summary=np.r_[probs@j[a],probs@w[a]]
    digest=hashlib.sha256(x.tobytes()).digest()
    if h==1: return summary,digest
    k=bin_indices(knots,lo,hi)
    if stream==503:
        idx=np.r_[k,a]
        return summary,digest,w[idx],j[idx]
    # Each bin includes the actions at both boundaries and every intervening change.
    left,right=k[:-1],k[1:]
    good=np.maximum.accumulate(np.where(j,np.arange(len(j)),-1))[right]
    best=np.where(good>=left,w[good],np.inf)
    if i<32:
        for l,r,m in zip(left,right,best):
            assert m==np.min(w[l:r+1][j[l:r+1]],initial=np.inf)
    return summary,digest,np.r_[w[right],w[a]],np.r_[best,np.where(j[a],w[a],np.inf)]

def chunk(arg):
    stream,h,start=arg
    rows=[]
    for i in range(start,start+250):
        try: rows.append(row(stream,h,i))
        except Exception as err: raise RuntimeError(f'failed {stream=} {h=} {i=}') from err
    z=list(zip(*rows))
    return np.stack(z[0]),hashlib.sha256(b''.join(z[1])).digest(),*[np.stack(d) for d in z[2:]]

def run(pool,stream,h):
    n=5000 if stream==503 else R
    rows=list(pool.map(chunk,[(stream,h,i) for i in range(0,n,250)]))
    z=list(zip(*rows))
    summary=np.concatenate(z[0])
    assert len(summary)==n
    print('finished',stream,h,len(summary),flush=True)
    return summary,hashlib.sha256(b''.join(z[1])).hexdigest(),*[np.concatenate(d) for d in z[2:]]

def lock(pool,out):
    z,sig,w,j=run(pool,503,2)
    r=np.r_[z[:,:2].mean(0),.95]
    cost,success=w.mean(0),j.mean(0)
    prices=np.arange(101)
    pay=np.array([np.min(cost-p*success)+p*r for p in prices])
    chosen=prices[pay.argmax(axis=0)].tolist()
    print('Prices C E 95',chosen)
    (out/'prices.json').write_text(json.dumps(dict(input_sha=sig,prices=chosen,policy=CFG_HASH),
                                            indent=2)+'\n')

def test():
    # Crossing and exact-boundary checks with nonbinary rational witnesses.
    rng=np.random.default_rng(7682)
    for lo,hi in [(0.,0.),(.01,.05),(.5,.5000000000000001),(0.,.1)]:
        a,b=Fraction(lo),Fraction(hi)
        u=[a+(b-a)*q/G for q in range(G+1)]
        knots=sorted(set(u[::4]+[a+(b-a)*Fraction(int(t),1001) for t in rng.integers(1,1001,60)]))
        idx=bin_indices(knots,lo,hi)
        assert np.array_equal(idx,[sum(q<=x for q in knots)-1 for x in u])
    print('Interval checks passed')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('mode',choices=['test','lock','evaluate'])
    cli.add_argument('--jobs',type=int,default=3)
    cli.add_argument('--out',type=Path,default=HERE)
    cli.add_argument('--prices',type=Path,default=HERE/'prices.json')
    args=cli.parse_args()
    test()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        if args.mode=='lock': lock(pool,args.out)
        if args.mode=='evaluate':
            from continuum_rates import analyze
            analyze(run(pool,507,1),run(pool,507,2),args.prices,args.out,G,ACTIONS,LAWS,CFG_HASH,R)
