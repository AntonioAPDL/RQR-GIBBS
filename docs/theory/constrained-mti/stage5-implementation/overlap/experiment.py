"""Stream 506. Profile attainability and two-law information loss in matched experiments."""
import argparse
from hashlib import sha256
from math import sqrt,log,log1p
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import ndtr,expit
from scipy.stats import beta
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'stage3/pilot'))
from model import Scan,required,T0

PARAMS={200:(8,.011,29.,.10),500:(11,.004,24.,.05)}
MENUS=('guard','profile','blocks','pairs')
R=40000
# Main interval family: sign-informed and unknown-sign maxima for each design and menu.
TAIL=.05/(2*2*len(MENUS)*2)
def profile(s,e):
    """Enumerate all hulls, with an absolute integer threshold per hull."""
    k,n=s.k,s.n
    den=s.den*n*k
    def lim(b):
        a,d=float(b).as_integer_ratio()
        return a*den//d
    init=s.select(0.)
    path=[init]
    start=[0]
    def key(z):
        a,b=z
        return s.z[b]-s.z[a],a
    incumbent=key(init)
    for threshold,i in sorted((abs(r),i) for i,r in enumerate(s.res)):
        if threshold>lim(e): break
        z=(i,i+k-1)
        if key(z)<incumbent:
            incumbent=key(z)
            if start[-1]==threshold: path[-1]=z
            else: path.append(z); start.append(threshold)
    assert path[-1]==s.select(e)
    v=s.influence(path[-1])
    low=max(0.,e-T0*v/n**.25)
    high=max(0.,e-T0*v/sqrt(n))
    a=sum(u<=lim(low) for u in start)-1
    b=sum(u<=lim(high) for u in start)-1
    assert path[a]==s.select(low) and path[b]==s.select(high)
    return path,path[a:b+1]

def probabilities(x,w,m):
    """Columns are + and −. Each partial moment is centered at its own law mean."""
    sign_m=np.array([m,-m])
    z=x[:,None]-sign_m
    phi=lambda a: np.exp(-.5*a*a)/sqrt(2*np.pi)
    p0=ndtr(x[:,None])
    p1=ndtr(z)
    center=-(1-w)*phi(x[:,None])-w*phi(z)+w*(1-w)*sign_m*(p1-p0)
    left=(1-w)*p0+w*p1
    right=(1-w)*ndtr(-x[:,None])+w*ndtr(-z)
    return left,right,center

def one_law_weights(x,w,m):
    # Subtract the common standard normal log-density term before summing.
    extra=x[:,None]*np.array([m,-m])+log(w)-.5*m*m
    d=np.logaddexp(log1p(-w),extra).sum(axis=0)
    return expit(np.array([d[0]-d[1],d[1]-d[0]]))

FIELDS=['known','unknown','cost','overlap_conflict','overlap_empty','overlap',
        'both','neither','plus','minus','common','disjoint','naive_error',
        'only_one','price_known','price_unknown','rank_in','rank_joint','zero','raw']
def experiment(n,rep):
    j,w,m,eta=PARAMS[n]
    k=required(n,'.90')
    sd=sqrt(1+w*(1-w)*m*m)
    e=eta*sd
    assert k+1<n-j+1
    # Per sample, all pairs with count >= k. The upper-left triangle is indexed once.
    i,h=np.triu_indices(n-k+1)
    h=h+k-1
    ind={z:a for a,z in enumerate(zip(i,h))}
    blocks=np.where(h-i+1==k)[0]
    known=np.array([ind[j-1,n-1],ind[0,n-j]])
    arr=np.empty((rep,len(MENUS),len(FIELDS)))
    obs=np.empty((rep,len(MENUS),3),dtype=np.int8)
    shared=np.empty(rep,dtype=bool)
    digest=sha256()
    mindist=np.inf
    for u in range(rep):
        rng=np.random.default_rng([31071963,506,n,u])
        sign=int(rng.integers(2))
        z=rng.normal(size=n)
        bumps=rng.random(n)<w
        x=z+(-1 if sign else 1)*m*bumps
        digest.update(bytes([sign])+x.astype('<f8').tobytes())
        s=Scan(x,k)
        weights=one_law_weights(s.x,w,m)
        path,guard=profile(s,e)
        a=np.array([ind[p] for p in path])
        b=np.array([ind[p] for p in guard])
        left,right,center=probabilities(s.x,w,m)
        p=1-left[i]-right[h]
        gap=e*p-np.abs(center[h]-center[i])
        good=(p>=.9)&(gap>=0)
        width=(s.x[h]-s.x[i])/sd
        shared[u]=(not bumps.any()) and np.max(np.abs(z))<=6
        if shared[u]:
            assert np.allclose(weights,.5) and not np.any(good.all(axis=1))
        assert np.isclose(weights.sum(),1.) and (p>0).all()
        mindist=min(mindist,np.min(np.abs(p-.9)),np.min(np.abs(gap)))
        if u<64:
            # Raw log densities and partial moments, with reflected paths.
            diffs=s.x[:,None]-np.array([m,-m])
            logs=np.logaddexp(log1p(-w)-.5*s.x[:,None]**2,log(w)-.5*diffs**2).sum(axis=0)
            assert abs(expit(logs[0]-logs[1])-weights[0])<1e-10
            assert np.allclose(weights[::-1],one_law_weights(-s.x[::-1],w,m))
            for z1,z2 in zip((path,guard),profile(Scan(-x,k),e)):
                assert [(n-1-r,n-1-l) for l,r in z1]==z2
            phi=lambda z:np.exp(-.5*z*z)/sqrt(2*np.pi)
            raw=-(1-w)*phi(s.x[:,None])+w*(ndtr(diffs)*[m,-m]-phi(diffs))
            p2=left[h]-left[i]
            assert np.array_equal(good,(p2>=.9)&(abs((raw[h]-raw[i])/p2-w*np.array([m,-m]))<=e))
        # The outside rank comparator uses the sign. Track its membership in each menu.
        rank_joint=good[known[sign],sign]
        rank_pos=known[sign]
        overlap=min(weights)
        prev=None
        for q,t in enumerate((b,a,np.union1d(blocks,a[:1]),slice(None))):
            ok=good[t]
            yes=ok.any(axis=0)
            assert prev is None or (yes>=prev).all()
            prev=yes
            jointly=(ok[:,0]&ok[:,1]).any()
            separate=yes.all() and not jointly
            hard=(not yes.all())
            A=weights@yes
            # Conditional best unknown-sign reliability.
            J=ok@weights
            B=J.max()
            assert abs(A-B-overlap*separate)<1e-12
            # Fixed shadow price of ten standardized width units per joint failure.
            W=width[t]
            K=weights@(W[:,None]+10*(~ok)).min(axis=0)
            U=(W+10*(1-J)).min()
            assert U>=K-1e-12
            rank_in=q==3 or rank_pos in t
            if q<2: assert not rank_in
            if q==3: assert not rank_joint or yes[sign]
            arr[u,q,:]=[A,B,A-B,overlap*separate,overlap*hard,overlap,
                yes.all(),not yes.any(),weights[0]*2*yes[0],weights[1]*2*yes[1],
                jointly,separate,overlap*(not jointly),yes.sum()==1,K,U,rank_in,rank_joint,
                good[a[0],sign],good[a[-1],sign]]
            obs[u,q,:]=[yes[sign],ok[J.argmax(),sign],sign]
        if u<32:
            assert all(z[1]-z[0]+1>=k for z in path)
    assert mindist>1e-11
    # Check symmetry identities and exact decomposition in every sample.
    z={key:arr[:,:,i] for i,key in enumerate(FIELDS)}
    assert np.allclose(z['known'],(z['plus']+z['minus'])/2)
    assert np.allclose(z['unknown'],z['known']-z['overlap_conflict'])
    assert np.allclose(z['both']+z['neither']+z['only_one'],1)
    assert np.allclose(z['naive_error'],z['overlap_conflict']+z['overlap_empty'])
    assert np.all(z['unknown']<=1-z['naive_error']+1e-14)
    assert np.allclose(z['unknown'][shared]+z['naive_error'][shared]+.5*z['neither'][shared],1)
    ans=[]
    for q,name in enumerate(MENUS):
        for group,mask in [('all',np.ones(rep,dtype=bool)),('coupled',shared),('rest',~shared)]:
            entry=dict(n=n,k=k,menu=name,group=group,N=int(mask.sum()))
            def append(field,y):
                entry[field]=y.mean()
                entry['se_'+field]=y.std(ddof=1)/sqrt(len(y))
            for key in FIELDS: append(key,z[key][mask,q])
            append('price_loss',z['price_unknown'][mask,q]-z['price_known'][mask,q])
            for ix,field in enumerate(('known','unknown')):
                y=obs[mask,q,ix]
                h=int(y.sum())
                append('direct_'+field,y)
                if group=='all':
                    t=TAIL
                    entry['lo_'+field]=beta.ppf(t,h,len(y)+1-h) if h else 0.
                    entry['hi_'+field]=beta.ppf(1-t,h+1,len(y)-h) if h<len(y) else 1.
            ans.append(entry)
    return ans,dict(n=n,k=k,w=w,m=m,e=e,sd=sd,rank=j,share_prob=((1-w)*(1-2*ndtr(-6)))**n,
                    sha256=digest.hexdigest(),min_gap=mindist,N=rep)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=D)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    rows,draws=[],[]
    for n in PARAMS:
        out,digest=experiment(n,R)
        rows.extend(out)
        draws.append(digest)
        print(digest,flush=True)
    data=pd.DataFrame(rows)
    print(data[data.group=='all'][['n','menu','known','unknown','cost','lo_known','hi_known','lo_unknown','hi_unknown']].to_string(index=False))
    for name,tab in [('summary',data),('draws',pd.DataFrame(draws))]:
        tab.to_csv(args.out/(name+'.csv'),index=False,float_format='%.10g')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    main()
