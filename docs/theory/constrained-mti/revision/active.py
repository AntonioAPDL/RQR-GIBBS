"""Local calibration of a regular constrained optimum. Exploratory only."""
import numpy as np,pandas as pd
from scipy.special import ndtri,ndtr
from scipy.integrate import quad
from scipy.optimize import brentq,minimize_scalar
from scipy.stats import norm
from functools import lru_cache
from laws import law

def joint(a,b,r):
    return quad(lambda x:norm.pdf(x)*ndtr((b-r*x)/np.sqrt(1-r*r)),-9,a,epsabs=1e-10)[0]

@lru_cache(None)
def optimize(r,ratio):
    def solve(a):
        return brentq(lambda b:joint(a,b,r)-.95,1.,8.)
    a=minimize_scalar(lambda a:a*ratio+solve(a),bounds=(ndtri(.95)+1e-6,4.5),method='bounded').x
    return a,solve(a)

def estimates(x,c,e):
    # sorted continuous samples, evaluate retained moments on whole blocks
    N,n=x.shape;row=np.arange(N);s=np.c_[np.zeros(N),np.cumsum(x,axis=1)]
    m=x.mean(axis=1);sd=x.std(axis=1)
    def fit(k,lim):
        k=np.broadcast_to(k,N);lim=np.broadcast_to(lim,N)
        j=np.arange(n-k.min()+1);end=np.minimum(j+k[:,None],n)
        d=(s[row[:,None],end]-s[:,j])/k[:,None]-m[:,None]
        w=x[row[:,None],end-1]-x[:,j]
        ok=(j+k[:,None]<=n)&(np.abs(d)<=lim[:,None])
        i=np.where(ok,w,np.inf).argmin(1)
        good=ok[row,i]
        a,b=x[row,i],x[row,i+k-1]
        return a,b,good
    k0=round(c*n)
    a,b,ok=fit(k0,e)
    inc=(x>=a[:,None])&(x<=b[:,None])
    mean=(x*inc).sum(1)/k0
    # right skew, population constraint D=-e
    psi=inc*(x-mean[:,None])/c-(x-m[:,None])
    se=psi.std(1)/np.sqrt(n)
    for name,z,t in [('raw',0.,0.),('mass_only',ndtri(.95),0.),('bonf',ndtri(.975),ndtri(.975)),('weighted',ndtri(.96),ndtri(.99)),('joint',1.93,1.93)]:
        k=int(np.ceil(n*c+z*np.sqrt(n*c*(1-c))))
        l,u,valid=fit(k,e-t*se)
        if t>0:valid &= ok
        yield name,k,l,u,valid

if __name__=='__main__':
    rng=np.random.default_rng(9617);out=[];oracle=[]
    for dist in ['B18','B25','EXP','LN','B44']:
        f,F,M,mu,sd=law(dist)
        c=.9;e=.1*sd
        Q=f.ppf
        def shift(u):return (M(Q(u+c))-M(Q(u)))/c-mu
        if dist!='B44':
            u=brentq(lambda t:shift(t)+e,1e-10,.1-1e-10)
            l,h=Q(u),Q(u+c);w=h-l
            def psi(y):return ((y-mu+e)/c if l<=y<=h else 0)-(y-mu)
            sig=np.sqrt(sum(quad(lambda y:psi(y)**2*f.pdf(y),a,b)[0] for a,b in [(0,l),(l,h),(h,f.support()[1])]))
            r=c*e/(sig*np.sqrt(c*(1-c)))
            slope=(1/f.pdf(h)-1/f.pdf(l))*c/w
            cost=1/f.pdf(h)-slope*(h-mu+e)/c
            A=cost*np.sqrt(c*(1-c));B=slope*sig
            assert min(A,B)>0
            z,t=optimize(r,A/B)
            oracle.append([dist,w/sd,sig/sd,r,A/sd,B/sd,z,t,(A*z+B*t)/sd,(A+B)*ndtri(.975)/sd,joint(1.93,1.93,r)])
        for n in [500,2000,8000]:
            records=[]
            for rep in range(0,1200,40):
                x=np.sort(f.rvs(size=(40,n),random_state=rng))
                for name,k,a,b,ok in estimates(x,c,e):
                    p=F(b)-F(a);d=((M(b)-M(a))/p-mu)/sd
                    records.append(pd.DataFrame(dict(method=name,rep=rep+np.arange(40),k=k,returned=ok,width=np.where(ok,(b-a)/sd,np.nan),content=ok&(p>=c),shift=ok&(abs(d)<=.1),joint=ok&(p>=c)&(abs(d)<=.1))))
            df=pd.concat(records)
            for name,t in df.groupby('method'):
                out.append([dist,n,name,t.k.iloc[0],len(t),t.returned.mean(),t.width.mean(),t.width.sem(),t.content.mean(),t['shift'].mean(),t.joint.mean(),t.joint.sem()])
            print(dist,n,flush=True)
            pd.DataFrame(out,columns='law n method k reps returned width se_width content shift joint se_joint'.split()).to_csv('active.csv',index=False)
            pd.DataFrame(oracle,columns='law oracle_width sd_psi correlation A B z t opt_cost bonf_cost joint193'.split()).to_csv('oracle.csv',index=False)
