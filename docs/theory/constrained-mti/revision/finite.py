"""Experimental finite-sample rules on a prespecified unit support, c=.90."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from methods import design,select,axis
from scan import required,confidence
from functools import lru_cache
import numpy as np,pandas as pd
from scipy.stats import beta
from laws import law

def lower(x,err):
    # one-sided mean bound by fixed stakes. All positive for v<1.
    lo=np.zeros((len(x),1));hi=lo+1
    for _ in range(24):
        v=(lo+hi)/2
        logterms=[np.log1p(t*(x/v-1)).sum(1,keepdims=True) for t in (.03,.15,.55)]
        pass_=np.logaddexp.reduce(logterms)>=np.log(3/err)
        lo=np.where(pass_,v,lo);hi=np.where(pass_,hi,v)
    return lo

def directional(x,K,m,e,eta):
    # atom at left boundary and continuous fixed mixture of Beta(1,s) anchors
    left=axis(x,K);right=1-axis(1-x[:,::-1],K)
    prior=.25+.75*sum(1-(1-left)**s for s in (2,20,200))/3
    scores=np.full((len(x),K+1,K+1),-np.inf)
    for lam,wt in [(1.,.83),(.65,.12),(.15,.05)]:
        h=np.log1p(lam*e/(1-m))
        def ratio(y):return np.log1p(lam*(m-y)/(1-m))-h
        with np.errstate(divide='ignore'):
            rem=np.c_[np.zeros(len(x)),np.cumsum(ratio(left[:,1:-1]),axis=1)]
            l=np.logaddexp.accumulate(np.c_[np.full(len(x),np.log(.25)),np.log(np.diff(prior,axis=1))+rem],axis=1)
            r=np.c_[np.zeros((len(x),2)),np.cumsum(np.minimum(0,ratio(right[:,1:-1])),axis=1)]
            scores=np.logaddexp(scores,(np.log(wt)+x.shape[1]*h+l)[:,:,None]+r[:,None,:])
    scores[:,:,0]=np.inf
    return scores>=-np.log(eta)

@lru_cache(None)
def plan(n,level):
    k=required(n,.9,level)
    if k is None:return None
    return k,(float(confidence(n,k,.9))-.95)*.999999
def proposed(x,e,level=.975,bias=.5,share=0.):
    n=x.shape[1];info=plan(n,level)
    if info is None:return np.zeros(len(x)),np.ones(len(x))
    k,r=info;K=n-k+1;z=1-x[:,::-1]
    l=axis(x,K);u=np.c_[np.ones(len(x)),x[:,::-1][:,:K]]
    d=np.maximum(0,np.arange(K+1)-1)
    ok=d[:,None]+d[None,:]<=n-k
    def side(y,w):
        m=lower(y,r*.04)
        d=r*.92*w
        accept=directional(y,K,m,e,d*(1-share))
        if share>0:
            rank=np.arange(1,K+1)
            upper=beta.isf(d*share,rank,n+1-rank)
            accept |= np.c_[np.ones(len(y),bool),upper<=e/(1-m+e)][:,None,:]
        return accept
    good=side(x,bias)&side(z,1-bias).transpose(0,2,1)
    width=u[:,None,:]-l[:,:,None]
    h=np.where(ok&good,width,np.inf).reshape(len(x),-1).argmin(1)
    i,j=np.divmod(h,K+1);row=np.arange(len(x))
    return l[row,i],u[row,j]

def evaluate():
    rng=np.random.default_rng(65148);rows=[]
    for key in ('B18','B25','B44','mix'):
        if key=='mix':
            # .99 U[.02,.16]+.01 U[.97,1]
            def F(x):return .99*np.clip((x-.02)/.14,0,1)+.01*np.clip((x-.97)/.03,0,1)
            def M(x):return .99*(np.clip(x,.02,.16)**2-.02**2)/.28+.01*(np.clip(x,.97,1.)**2-.97**2)/.06
            mu=M(1.);sd=np.sqrt(.99*(.14**2/12+(.09-mu)**2)+.01*(.03**2/12+(.985-mu)**2))
        else:f,F,M,mu,sd=law(key)
        for n in (100,500,1000):
            if key=='mix':
                x=np.sort(np.where(rng.random((600,n))<.01,rng.uniform(.97,1,(600,n)),rng.uniform(.02,.16,(600,n))))
            else:x=np.sort(f.rvs(size=(600,n),random_state=rng))
            for mult in (.05,.2,.30):
                e=mult*sd;records=[]
                for y in np.array_split(x,12):
                    out=select(y,0,1,e,methods=['guard','nested','content'])
                    out['hybrid']=proposed(y,e,bias=.65,share=.3 if n*e>6 else 0.)
                    out['spread']=proposed(y,e)
                    out['right']=proposed(y,e,bias=.8)
                    out['tight']=proposed(y,e,level=.96)
                    for name,(a,b) in out.items():
                        p=F(b)-F(a);d=abs((M(b)-M(a))/p-mu)
                        records.append(pd.DataFrame(dict(method=name,width=(b-a)/sd,near=b-a>.95,joint=(p>=.9)&(d<=e),content=p>=.9,meanpass=d<=e)))
                df=pd.concat(records);base=df[df.method=='guard'].width.values
                for name,t in df.groupby('method'):
                    diff=t.width.values-base
                    rows.append([key,n,mult,name,len(t),t.width.mean(),t.width.sem(),t.near.mean(),t.joint.mean(),t.content.mean(),t.meanpass.mean(),diff.mean(),diff.std(ddof=1)/np.sqrt(len(t)),(diff< -1e-10).mean(),(diff>1e-10).mean()])
                pd.DataFrame(rows,columns='law n eps method reps width se_width near joint content meanpass change se_change narrower wider'.split()).to_csv('finite.csv',index=False)
            print(key,n,flush=True)
if __name__=='__main__':evaluate()
