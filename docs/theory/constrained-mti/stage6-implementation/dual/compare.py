"""Paired population bounds for every fixed row randomization. Price on 503's analogue, stream 603."""
import sys, json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'study'))
from learn import datasets, avg, weights, CLASSES, matrices, groups, HERE, INDEX, save, dump
from data6 import sha
sys.path.insert(0,str(ROOT.parent/'stage5-implementation/dual'))
from witness import bet_lower, H, TAIL

FAMILIES = ('old','plug','rate','fixed')
LEVEL = .03/8
N = 50000


def optimize(q,w,r):
    # one free auxiliary variable per leaf
    _,g,a=q.shape
    A=np.c_[-w.reshape(2,-1).T, q.reshape(2,-1).T, np.repeat(np.eye(g),a,axis=0)]
    sol=linprog(np.r_[0,0,-r,-np.ones(g)],A_ub=A,b_ub=np.zeros(g*a),
                A_eq=[np.r_[1.,1.,np.zeros(g+2)]],b_eq=[1.],
                bounds=[(0,1)]*2+[(0,300)]*2+[(None,None)]*g,method='highs')
    assert sol.success
    t=np.clip(sol.x[0],0.,1.)
    alpha=np.array([t,1.-t])
    price=sol.x[2:4].clip(0.,300.)
    z=(alpha[:,None,None]*w-price[:,None,None]*q).sum(0).min(1).sum()+price@r
    assert abs(z+sol.fun)<1e-7
    return alpha,price,z


def inputs(X,p):
    P=[weights(x,p) for x in X]
    return [np.stack([avg(x,t,k) for x,t in zip(X,P)]) for k in ('J','W')]


def contributions(X,family,T,C,alpha,price):
    # Only nonzero rows enter computations. zeros still count toward n.
    assert alpha.min()>=0 and alpha.sum()==1 and price.min()>=0
    labels=CLASSES[family]
    ids=[INDEX[a] for a in labels]
    m=np.stack([groups(x,family) for x in X])
    g=1 if family=='fixed' else 6
    for h in range(g):
        masks=m==h
        use=masks.any(0)
        D=np.zeros((use.sum(),len(labels)))
        for l,x in enumerate(X):
            W=x['W'][use][:,ids]
            J=x['J'][use][:,ids]
            D+=masks[l,use,None]*(alpha[l]*W+price[l]*(T[l,use,None]-J))
        for j in range(2):
            yield h,j,D-(masks[j,use]*C[j,use])[:,None],int((~use).sum())


def family_plan(X,J,C,family,goal):
    leaves,labels,q,w=matrices(X,family)
    T=J if goal=='matched' else np.full_like(J,.95)
    alpha,price,z=optimize(q,w,T.mean(1))
    G=len(leaves)
    f=np.zeros((G,2,len(labels)))
    check=np.zeros((G,2))
    for h,j,D,n0 in contributions(X,family,T,C,alpha,price):
        b=H[j]+price.sum()
        n=n0+len(D)
        m=D.sum(0)/n
        check[h,j]=m.min()
        Y=np.maximum(D,-b)
        u=Y.sum(0)/n
        sig=np.sqrt(np.maximum(.01,(Y**2).sum(0)/n-u*u))
        f[h,j]=np.clip(np.sqrt(2*np.log(G/LEVEL)/N)*(b+u)/sig,.01,.90)
    assert np.allclose(check.sum(0),z-C.mean(1),rtol=0,atol=1e-8)
    return dict(family=family,goal=goal,alpha=alpha.tolist(),price=price.tolist(),fraction=f.tolist())


def lower(D,n0,b,frac,level):
    # Vector inversion with n0 omitted rows contributing log capital at zero.
    Y=np.maximum(D,-b)
    n=len(Y)+n0
    lo=np.full(len(frac),-b)
    hi=Y.sum(0)/n
    for _ in range(44):
        m=(lo+hi)/2
        den=np.maximum(b+m,1e-14)
        with np.errstate(invalid='ignore'):
            v=np.log1p(frac*(Y-m)/den).sum(0)+n0*np.log1p(-frac*m/den)
        reject=(v+np.log(level)>1e-8)&(m+b>1e-10)
        lo=np.where(reject,m,lo)
        hi=np.where(reject,hi,m)
    return lo-1e-8


def evaluate(X,J,C,rec,details):
    family,goal=rec['family'],rec['goal']
    alpha,price,f=[np.array(rec[k]) for k in ('alpha','price','fraction')]
    T=J if goal=='matched' else np.full_like(J,.95)
    G=len(f)
    ll=np.zeros((G,2))
    emp=ll.copy()
    for h,j,D,n0 in contributions(X,family,T,C,alpha,price):
        assert len(D)+n0==N
        b=H[j]+price.sum()
        l=lower(D,n0,b,f[h,j],LEVEL/G)
        k=int(l.argmin())
        exact=bet_lower(np.r_[np.maximum(D[:,k],-b),np.zeros(n0)],b,f[h,j,k],LEVEL/G)
        assert abs(exact-l[k])<1.e-6
        ll[h,j]=min(exact,l[k])
        emp[h,j]=D.sum(0).min()/N
        details.append(dict(family=family,goal=goal,leaf=h,cost=j,estimate=emp[h,j],
                            label=CLASSES[family][k],lower=ll[h,j],clips=(D<-b).any(1).sum()))
    q,w=matrices(X,family)[2:]
    v=(w*alpha[:,None,None]-q*price[:,None,None]).sum(0).min(1).sum()+price@T.mean(1)
    assert max(abs(v-C.mean(1)-emp.sum(0)))<1e-8
    return dict(family=family,goal=goal,witness=emp.sum(0).min(),lower=(ll.sum(0)-TAIL).min(),
                price_LN=price[0],price_Matched=price[1],alpha_LN=alpha[0])


def test():
    rng=np.random.default_rng(31071963)
    for _ in range(20):
        D=rng.normal(0,4,(100,10))
        frac=rng.uniform(.01,.9,10)
        y=lower(D,731,3.,frac,.0001)
        oracle=[bet_lower(np.r_[np.maximum(v,-3),np.zeros(731)],3.,f,.0001) for f,v in zip(frac,D.T)]
        assert np.allclose(y,oracle,atol=1e-6,rtol=0)
    import itertools
    for _ in range(50):
        w=rng.uniform(1,10,(2,3,4))/3
        q=rng.uniform(0,1,(2,3,4))/3
        r=rng.uniform(.45,.75,2)
        a,p,d=optimize(q,w,r)
        check=min(sum(a@w[:,h,t]-p@q[:,h,t] for h,t in enumerate(row))+p@r
                  for row in itertools.product(range(4),repeat=3))
        assert abs(d-check)<1e-8
    print("200 scalar betting inversions and 50 enumerated policy minima passed.")


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':
        test()
        sys.exit()
    cache,dest=map(Path,sys.argv[2:4])
    lock=(HERE/'locked.json').read_bytes()
    X=datasets(cache,603 if mode=='lock' else 604)
    J,C=inputs(X,json.loads(lock)['out'])
    if mode=='lock':
        plans=[family_plan(X,J,C,k,g) for k in FAMILIES for g in ['matched','target95']]
        dump(dict(policy=sha(lock),plans=plans),dest/'prices.json')
    else:
        assert mode=='evaluate'
        obj=json.loads((ROOT/'dual/prices.json').read_text())
        assert sha(lock)==obj['policy']
        detail=[]
        rows=[evaluate(X,J,C,k,detail) for k in obj['plans']]
        save(rows,dest/'bounds.csv')
        save(detail,dest/'components.csv')
        for row in rows: print(row['family'],row['goal'],row['lower'])
