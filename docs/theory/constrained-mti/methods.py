"""Full-sample joint inference for iid continuous data on a known finite interval."""
from functools import lru_cache
import numpy as np
from scipy.stats import beta
from scipy.special import gammaln
from reserve import reserve
from scan import confidence,required

@lru_cache(None)
def design(n,c,alpha):
    # Reserve at most half alpha for simultaneous content. Reuse discrete slack.
    k=required(n,str(c),str(1-alpha/2))
    if k is None:return None
    rem=alpha-(1-float(confidence(n,k,str(c))))
    return k,rem

def crossing(n,lo,hi):
    """Probability lo_i <= U_(i) <= hi_i, i=1..K. Poissonisation with exact conditioning."""
    K=len(lo)
    # independent Poisson counts with rate n per unit, conditional on total n
    events=sorted([(v,0,i+1) for i,v in enumerate(lo)]+[(v,1,i+1) for i,v in enumerate(hi)])
    p=np.zeros(n+1);p[0]=1.;prev=0.
    r=np.arange(n+1);lf=gammaln(r+1.)
    for v,high,i in events+[(1.,1,n)]:
        mu=n*(v-prev)
        if mu>0:p=np.convolve(p,np.exp(-mu+r*np.log(mu)-lf))[:n+1]
        if high:p[:i]=0
        else:p[i:]=0
        prev=v
    return p[n]/np.exp(-n+n*np.log(n)-lf[n])

@lru_cache(None)
def band(n,K,err):
    ranks=np.arange(1,K+1)
    def cuts(t):
        return beta.ppf(t*.2,ranks,n+1-ranks),beta.isf(t*.8,ranks,n+1-ranks)
    l,r=0.,err
    for _ in range(32):
        mid=(l+r)/2
        if crossing(n,*cuts(mid))>=1-err+1e-10:l=mid
        else:r=mid
    return cuts(l)

def axis(x,K):
    # index 0 anchors to known support; i>=1 is x_(i)
    return np.c_[np.zeros(len(x)),x[:,:K]]

@np.errstate(divide='ignore')
def bet_side(x,K,m,eps,prior):
    # Protect m(I)-mu >= -eps. Rows index left endpoints; columns reflected right.
    left=axis(x,K);right=1-axis(1-x[:,::-1],K)
    if prior=='edge':mix=[(1.,1.)]
    else:mix=[(1.,.57),(.8,.24),(.4,.14),(x.shape[1]**(-1/3),.05)]
    scores=np.full((len(x),K+1,K+1),-np.inf)
    for lam,weight in mix:
        # log inside factor, log (outside/inside) for discarded values
        ins=np.log1p(lam*eps/(1-m))
        def ratio(v):
            return np.log(1-lam+lam*(1-v)/(1-m))-ins
        if prior=='edge':lhs=np.zeros_like(left)
        else:
            # A prior atom at zero and continuous Beta(1,4) anchor density
            cdf=.6+.4*(1-(1-left)**4)
            mass=np.diff(cdf,axis=1)
            removed=np.c_[np.zeros(len(x)),np.cumsum(ratio(left[:,1:-1]),axis=1)]
            lhs=np.logaddexp.accumulate(np.c_[np.full(len(x),np.log(.6)),
                       np.log(mass)+removed],axis=1)
        # drop positive log increments in right tail, giving monotonicity
        rhs=np.c_[np.zeros((len(x),2)),np.cumsum(np.minimum(0,ratio(right[:,1:-1])),axis=1)]
        scores=np.logaddexp(scores,(np.log(weight)+x.shape[1]*ins+lhs)[:,:,None]+rhs[:,None,:])
    scores[:,:,0]=np.inf
    return scores

def rank_side(x,K,m,eps,bounds):
    # Need E[(X-m+eps)1_out] <= eps. Left and right tail integration by parts.
    lo,hi=bounds
    a=axis(x,K);z=axis(1-x[:,::-1],K);b=1-z
    t=m-eps
    # left part: (a-t)F(a) - integral F, lower CDF on gaps
    lowgap=np.r_[0,lo[:-1]]
    left=(a[:,1:]-t)*np.where(a[:,1:]>t,hi,lo)-np.cumsum(np.diff(a,axis=1)*lowgap,axis=1)
    right=(b[:,1:]-t)*np.where(b[:,1:]>t,hi,lo)+np.cumsum(np.diff(z,axis=1)*hi,axis=1)
    return np.c_[np.zeros(len(x)),left][:,:,None]+np.c_[np.zeros(len(x)),right][:,None,:]<=eps

def select(y,A,B,eps,c=.9,alpha=.05,methods=('edge','mix','rank','integral','blend','count','guard','nested'),*,mc=None):
    """One row per dataset. Precommit to ONE method. eps in response units."""
    x=np.sort(np.atleast_2d(np.asarray(y,float)),axis=1)
    N,n=x.shape
    if not (n>=2 and np.isfinite([A,B,eps,c,alpha]).all() and A<B and eps>=0 and .5<=c<1 and 1e-6<alpha<1 and
            np.isfinite(x).all() and (x>=A).all() and (x<=B).all() and (np.diff(x)>0).all()):
        raise ValueError('Require finite distinct observations on known [A,B], n>=2, .5<=c<1 and 1e-6<alpha<1')
    plan=design(n,c,alpha)
    if plan is None:
        return {name:(np.full(N,A),np.full(N,B)) for name in methods}
    k,rem=plan;K=n-k+1
    x=(x-A)/(B-A);eps=eps/(B-A)
    z=1-x[:,::-1];a=axis(x,K);b=1-axis(z,K)
    d=np.maximum(0,np.arange(K+1)-1)
    ok=d[:,None]+d[None,:]<=n-k
    width=b[:,None,:]-a[:,:,None]
    # Select by normalised widths, report original order statistics.
    eta=np.sqrt(np.log(2/(rem*.12))/(2*n))
    ml=np.maximum(0,x.mean(axis=1,keepdims=True)-eta)
    mr=np.maximum(0,z.mean(axis=1,keepdims=True)-eta)
    risk=rem*.88/2
    results={}
    cache={}
    def getbet(key):
        if key not in cache:
            if key=='blend':
                w=.90 if n*eps<=6 else .22
                cache[key]=tuple(np.logaddexp(np.log(w)+a,np.log(1-w)+b)
                                 for a,b in zip(getbet('edge'),getbet('mix')))
            else:
                cache[key]=(bet_side(x,K,ml,eps,key),bet_side(z,K,mr,eps,key).transpose(0,2,1))
        return cache[key]
    def countgate(err):
        # Separate count test at a single unknown population cutoff per side
        i=np.arange(1,K+1)
        need=beta.isf(err,i,n+1-i)
        def one(m):
            return np.c_[np.ones(N,bool),need<=eps/(1-m+eps)]
        return one(ml)[:,None,:],one(mr)[:,:,None]
    orig=np.sort(np.atleast_2d(np.asarray(y,float)),axis=1)
    ll=np.c_[np.full(N,A),orig[:,:K]];uu=np.c_[np.full(N,B),orig[:,::-1][:,:K]]
    for method in methods:
        if method in ('edge','mix','blend'):
            cutoff=-np.log(risk)
            low,high=getbet(method)
            good=(low>=cutoff)&(high>=cutoff)
        elif method=='count':
            p,q=countgate(risk)
            good=p&q
        elif method=='guard':
            low,high=getbet('blend')
            if n*eps<=6:
                good=(low>=-np.log(risk))&(high>=-np.log(risk))
            else:
                p,q=countgate(.5*risk)
                good=((low>=-np.log(.5*risk))|p)&((high>=-np.log(.5*risk))|q)
        elif method in ('nested','mc'):
            # Preserve the old simultaneous events, add new certificates on recovered slack.
            oldeta=np.sqrt(np.log(2/(.2*alpha))/(2*n))
            mu=x.mean(axis=1,keepdims=True)
            lm=np.maximum(0,mu-oldeta);rm=np.maximum(0,1-mu-oldeta)
            i=np.arange(1,K+1)
            hi=beta.isf(.3*alpha/(2*K),i,n+1-i)
            lo=np.maximum(0,i/n-oldeta)
            t=np.r_[0.,hi]
            plus=np.minimum(t[:,None]*b[:,None,:],(1-rm[:,None,:])*((t/(1-t))[:,None]))<=eps
            minus=np.minimum((1-a[:,:,None])*t,(1-lm[:,None,:])*(t/(1-t)))<=eps
            plus |= rank_side(z,K,rm,eps,(lo,hi)).transpose(0,2,1)
            minus |= rank_side(x,K,lm,eps,(lo,hi))
            _,_,budget=reserve(n,k,c,alpha)
            if method=='mc' and mc is None:raise ValueError('Provide (M,delta,seed)')
            if method=='mc' and 2*budget>=mc[1]:
                # Reproduce a fixed independent design across batches.
                sim=calibrate_mc(n,c,alpha,*mc)[0]
                budget=max(sim,budget-mc[1]/2,0.)
            if budget>1.e-13:
                budget*=1-1.e-10
                split=.5 if n*eps>6 else 0.
                if split:
                    need=beta.isf(budget*split,i,n+1-i)
                    plus |= np.c_[np.ones(N,bool),need<=eps/(1-rm+eps)][:,:,None]
                    minus |= np.c_[np.ones(N,bool),need<=eps/(1-lm+eps)][:,None,:]
                cutoff=-np.log(budget*(1-split))
                def averaged(X,m):
                    w=.90 if n*eps<=6 else .22
                    return np.logaddexp(np.log(w)+bet_side(X,K,m,eps,'edge'),
                                        np.log(1-w)+bet_side(X,K,m,eps,'mix'))
                minus |= averaged(x,lm)>=cutoff
                plus |= (averaged(z,rm)>=cutoff).transpose(0,2,1)
            sums=np.c_[np.zeros(N),x.cumsum(axis=1)]
            retained=np.maximum(1,n-d[:,None]-d[None,:])
            diff=(sums[:,n-d][:,None,:]-sums[:,d][:,:,None])/retained-mu[:,None,:]
            margin=oldeta*(1+2*(1-c)/c*width)
            good=(minus&plus)|(abs(diff)+margin<=eps)
        elif method in ('rank','integral'):
            bounds=band(n,K,risk)
            hi=np.r_[0.,bounds[1]]
            l=np.minimum(hi[:,None]*b[:,None,:],(1-mr[:,None,:])*((hi/(1-hi))[:,None]))
            r=np.minimum((1-a[:,:,None])*hi,(1-ml[:,None,:])*(hi/(1-hi)))
            good=np.maximum(l,r)<=eps
            if method=='integral':
                good |= rank_side(x,K,ml,eps,bounds)&rank_side(z,K,mr,eps,bounds).transpose(0,2,1)
        elif method=='content':good=np.ones_like(width,dtype=bool)
        else:raise ValueError(method)
        if eps>=1-c:good[:]=True
        good[:,0,0]=True
        h=np.where(good&ok,width,np.inf).reshape(N,-1).argmin(1)
        i,j=np.divmod(h,K+1);row=np.arange(N)
        results[method]=ll[row,i],uu[row,j]
    return results

@lru_cache(None)
def calibrate_mc(n,c=.90,alpha=.05,M=100000,delta=.0001,seed=None):
    """Optional simulation. Use independent auxiliary randomness prior to collecting data.
    Never reselect the seed or number of draws to increase the allowance."""
    if not 0<delta<alpha or not isinstance(M,int) or M<=0:
        raise ValueError('Invalid Monte Carlo design')
    plan=design(n,c,alpha)
    if plan is None:return 0.,0,1.
    k,_=plan;K=n-k+1;idx=np.arange(1,n+1)
    h=beta.isf(.3*alpha/(2*K),idx[:K],n+1-idx[:K])
    eta=np.sqrt(np.log(2/(.2*alpha))/(2*n))
    rng=np.random.default_rng(seed);hits=0
    for start in range(0,M,1000):
        x=np.sort(rng.random((min(1000,M-start),n)),axis=1)
        scan=((x[:,k-1:]-x[:,:K])<c).any(1)
        ranks=((x[:,:K]>h)|(1-x[:,::-1][:,:K]>h)).any(1)
        dk=((x>(idx-1)/n+eta)|(x<idx/n-eta)).any(1)
        hits+=int((scan|ranks|dk).sum())
    upper=beta.isf(delta,hits+1,M-hits) if hits<M else 1.
    # select() combines this with the deterministic upper bound and pays delta.
    return max(0.,(alpha-delta-upper)/2),hits,upper
