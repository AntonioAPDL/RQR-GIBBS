"""Frozen paired lower certificates for fixed-mixture width at equal reliability."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / 'study'
sys.path.insert(0, str(STUDY))
LAWS = ['LN','Matched']
# H for the negative width term, one-sided tail allowance (SD units).
H = np.array([150.,34.])
TAIL = np.array([.003,0.])
LEVELS = dict(matched=.005, target95=.005/3)
assert abs(3*sum(LEVELS.values())-.02)<1e-12
ALTERNATIVE = ['raw','common','boot','zero']

def read(cache, stream):
    from loader import load, weights
    from menu import NAMES
    data = (STUDY/'locked.json').read_bytes()
    z = json.loads(data)
    rows = []
    for h in [1,2]:
        x = load(cache,stream,h)
        p = weights(x,z['adaptive'])
        J, W = x['J'].astype(float), x['W'].astype(float)
        assert p.shape==J.shape==W.shape and np.isfinite(W).all() and np.all(W>=0)
        assert (p>=-1e-10).all() and np.max(abs(p.sum(axis=1)-1))<1e-9
        p = np.maximum(0.,p)
        p /= p.sum(axis=1,keepdims=True)
        rows.append((J,W,np.sum(J*p,axis=1),np.sum(W*p,axis=1)))
    assert rows[0][0].shape==rows[1][0].shape
    q,w,r,c = map(np.stack,zip(*rows))
    return sha256(data).hexdigest(), {
        name:(names,q[:,:,ids],w[:,:,ids],r,c)
        for name,names in [('guarded',z['menu']),('controls',ALTERNATIVE),('dense',NAMES[:12])]
        for ids in [[list(NAMES).index(a) for a in names]]
    }

def witness(q,w,r):
    # q,w shapes (2,N,A), r shape (2,N). Variables alpha[2], price[2], t.
    a = q.shape[-1]
    mat = np.c_[-w.mean(1).T,(q.mean(1)-r.mean(1)[:,None]).T,np.ones(a)]
    opt = linprog([0,0,0,0,-1],A_ub=mat,b_ub=np.zeros(a),
                  A_eq=[[1,1,0,0,0]], b_eq=[1.],
                  bounds=[(0,1)]*2+[(0,100)]*2+[(None,None)],method='highs')
    assert opt.success, opt.message
    x = np.clip(opt.x[0],0,1)
    alpha = np.array([x,1-x])
    price = np.clip(opt.x[2:4],0,100)
    assert np.max(mat@np.r_[alpha,price,opt.x[4]])<1e-7
    return alpha,price

def contrasts(q,w,r,c,alpha,price):
    # Each iid column across laws is an independent paired trial.
    base = np.einsum('l,lna->na',alpha,w) + np.einsum('l,lna->na',price,r[:,:,None]-q)
    D = base[None,:,:]-c[:,:,None]
    B = H + price.sum()
    return D,np.maximum(D,-B[:,None,None]),B

def bet_lower(x,b,f,level):
    """Lower bound for E x with x >= -b. Invert fixed-fraction capital."""
    assert (x>=-b).all() and 0<f<1 and 0<level<1 and np.isfinite(x).all()
    def test(m):
        return np.log1p(f*(x-m)/(m+b)).sum()+np.log(level)
    lo = -b+1e-8
    if x.mean()<=lo or test(lo)<=0:
        return -float(b)
    # Keep the last rejected null, including at finite numerical precision.
    hi = float(x.mean())
    for _ in range(60):
        mid = (lo+hi)*.5
        if test(mid)>1e-9:
            lo = mid
        else:
            hi = mid
    return lo-1e-8

def lock(cache,out):
    digest,sets = read(cache,503)
    items = []
    for family,(names,q,w,j,c) in sets.items():
        for goal,level in LEVELS.items():
            r = j if goal=='matched' else np.full_like(j,.95)
            alpha,price = witness(q,w,r)
            _,x,b = contrasts(q,w,r,c,alpha,price)
            # Fraction is tuned on validation only. No final outcomes enter.
            s = np.sqrt(2*np.log(1/level)/20000)
            f = np.clip(s*(x.mean(1)+b[:,None])/np.maximum(.1,x.std(1)),.01,.9)
            items.append(dict(family=family,names=names,goal=goal,level=level,
                              alpha=alpha.tolist(),price=price.tolist(),fraction=f.tolist()))
            print(family,goal,'alpha',alpha,'price',price)
    (out/'frozen.json').write_text(json.dumps(dict(policy_sha256=digest,plans=items),
                                               indent=2,sort_keys=True)+'\n')

def evaluate(cache,out,frozen):
    plan = json.loads(frozen.read_text())
    digest,sets = read(cache,504)
    assert digest == plan['policy_sha256']
    rows = []
    for item in plan['plans']:
        family,goal = item['family'],item['goal']
        names,q,w,j,c = sets[family]
        assert item['names']==names and item['level']==LEVELS[goal]
        r = j if goal=='matched' else np.full_like(j,.95)
        alpha,price,f = [np.array(item[k]) for k in ['alpha','price','fraction']]
        assert alpha.min()>=0 and alpha.sum()==1. and price.min()>=0
        D,X,B = contrasts(q,w,r,c,alpha,price)
        low = np.array([[bet_lower(v,B[i],f[i,k],item['level'])-TAIL[i]
                         for k,v in enumerate(x.T)] for i,x in enumerate(X)])
        pos = np.unravel_index(low.argmin(),low.shape)
        sample = D.mean(axis=1)
        rows.append(dict(family=family,goal=goal,level=item['level'],N=q.shape[1],
                         witness_sample=sample.min(),lower=low.min(),
                         limiting_cost_law=LAWS[pos[0]],limiting_action=names[pos[1]],
                         max_clips=int((D!=X).sum(axis=1).max())))
    table = pd.DataFrame(rows)
    table.to_csv(out/'bounds.csv',index=False,float_format='%.12g')
    print(table.to_string(index=False))

def test():
    from scipy.stats import binom
    from scipy.special import ndtr
    sys.path.insert(0,str(HERE.parents[1]/'stage3/pilot'))
    from model import DISTS
    l = DISTS['LN']
    z = np.log(H[0]*l.sd)/l.h
    penalty = 500*(l.mu/l.sd*ndtr(l.h-z)-H[0]*ndtr(-z))
    m = DISTS['Matched']
    assert penalty<TAIL[0] and np.exp(m.t*m.h)/m.sd<H[1]
    from tail_bounds import check
    check(m.h)
    # Exact finite binomial tests of the one-sided inversion.
    for level in LEVELS.values():
        for f in [.01,.15,.6,.9]:
            n = 20
            L = np.array([bet_lower(np.r_[np.full(n-i,-2.),np.full(i,7.)],2.,f,level)
                          for i in range(n+1)])
            for p in np.linspace(0,1,101):
                assert binom.pmf(np.arange(n+1),n,p)[L>-2+9*p].sum()<=level+1e-9
    rng = np.random.default_rng(1208)
    for _ in range(100):
        q = rng.random((2,10,5))
        w = rng.random(q.shape)*100
        policy = rng.dirichlet(np.ones(5))
        r = q@policy
        c = rng.random((2,10))*50
        alpha,price = witness(q,w,r)
        D,X,B = contrasts(q,w,r,c,alpha,price)
        exact = linprog([0.]*5+[1.],A_ub=np.vstack((np.c_[-q.mean(1),np.zeros(2)],
                        np.c_[w.mean(1),-np.ones(2)])),b_ub=np.r_[-r.mean(1),0.,0.],
                        A_eq=[[1.]*5+[0.]],b_eq=[1.],method='highs')
        assert exact.success and D.mean(1).min()<=exact.fun-c.mean(1).max()+1e-7
        assert np.max(X-D-np.maximum(c-H[:,None],0)[:,:,None])<1e-9
    print('Dual checks passed. LN tail bound',penalty,'Matched width cap',np.exp(m.t*m.h)/m.sd)

if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode',choices=['test','lock','evaluate'])
    cli.add_argument('cache',type=Path,nargs='?',default=Path('/tmp/m5cache'))
    cli.add_argument('--out',type=Path,default=HERE)
    cli.add_argument('--frozen',type=Path,default=HERE/'frozen.json')
    args = cli.parse_args()
    if args.mode=='test':
        test()
    elif args.mode=='lock':
        lock(args.cache,args.out)
    else:
        evaluate(args.cache,args.out,args.frozen)
