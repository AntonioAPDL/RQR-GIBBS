import numpy as np
from scipy.special import betainc
from methods import select,design
from joint import joint
import csv,sys
from pathlib import Path
def draw(n,m,law,g):
    if law.startswith('B'):
        a,b=map(float,law[1:].split('_'))
        x=g.beta(a,b,(m,n))
        def moments(y):return betainc(a,b,y),a/(a+b)*betainc(a+1,b,y)
    else:
        if law=='modes':parts=[(.5,.05,.20),(.5,.55,.88)]
        elif law=='rare':parts=[(.968,.19,.21),(.032,.999,1.)]
        elif law=='rare2':parts=[(.94,.489,.511),(.03,0.,.001),(.03,.999,1.)]
        elif law=='compressed':parts=[(1.,.26,.45)]
        elif law=='spike':parts=[(.947,.02,.04),(.053,.99,1.)]
        else:raise ValueError(law)
        mass,lo,hi=np.asarray(parts).T
        i=g.choice(len(parts),size=(m,n),p=mass); x=g.uniform(lo[i],hi[i])
        def moments(y):
            F=0;M=0
            for p,l,h in parts:
                u=np.clip(y,l,h); F+=p*(u-l)/(h-l); M+=p*(u-l)*(u+l)/(2*(h-l))
            return F,M
    return np.sort(x),moments
def benchmark(case,N,seed):
    n,law,c,eps=case
    g=np.random.default_rng(seed)
    stats={}
    for start in range(0,N,200):
        x,fn=draw(n,min(200,N-start),law,g)
        fits={'prior':joint(x,0,1,eps,c=str(c))[:2]}
        fits.update(select(x,0,1,eps,c,methods=['content','rank','integral','edge','mix','blend','count','guard','nested']))
        # diagnostic deliberately unprotected sample-mean filter
        k=design(n,c,.05)[0];K=n-k+1
        a=x[:,:K];b=x[:,k-1:]
        cs=np.c_[np.zeros(len(x)),np.cumsum(x,axis=1)]
        gap=abs((cs[:,k:]-cs[:,:-k])/k-x.mean(axis=1,keepdims=True))
        w=np.where(gap<=eps,b-a,np.inf)
        idx=w.argmin(1);row=np.arange(len(x));ok=np.isfinite(w[row,idx])
        fits['empirical']=(np.where(ok,a[row,idx],0.),np.where(ok,b[row,idx],1.))
        for name,(l,u) in fits.items():
            Fl,Ml=fn(l);Fu,Mu=fn(u); v=Fu-Fl
            d=abs((Mu-Ml)/v-fn(1.)[1]);width=u-l
            if name!='prior':
                assert (((l[:,None]<=x)&(x<=u[:,None])).sum(1)>=k).all()
            assert np.all(width>0)
            stats.setdefault(name,[]).append(np.stack([width,v,d,(v>=c)&(d<=eps),v<c,d>eps,(l==0)&(u==1),width>.95],axis=1))
    S={key:np.vstack(z) for key,z in stats.items()}
    assert (S['integral'][:,0]<=S['rank'][:,0]+1e-12).all()
    assert (S['nested'][:,0]<=S['prior'][:,0]+1e-12).all()
    for key,z in S.items():
        dif=z[:,0]-S['prior'][:,0]
        yield [n,law,c,eps,N,seed,key,*z.mean(axis=0),dif.mean(),dif.std(ddof=1)/np.sqrt(N),np.mean(dif< -1e-12),np.mean(dif>1e-12),z[:,0].std(ddof=1)/np.sqrt(N),int((1-z[:,3]).sum())]
if __name__=='__main__':
    group=int(sys.argv[1])
    cases=[(n,l,.9,e) for n in [100,200,500] for l in ['B1_5','B2_5','B4_4'] for e in [.025,.05]]
    cases +=[(n,l,.9,e) for n in [100,500] for l in ['B.5_.5','modes','rare','rare2','spike','compressed'] for e in [.025,.05]]
    cases +=[(n,l,.95,.025) for n in [200,500] for l in ['B2_5','B4_4']]
    with open(f'part{group}.csv','w') as out:
        w=csv.writer(out)
        w.writerow('n law c eps N seed method width content gap success miss_content miss_shift fallback near_full change se_change narrower wider se_width failures'.split())
        for i,case in enumerate(cases):
            if i%5!=group:continue
            w.writerows(benchmark(case,5000 if i<18 else 3000,521016+i));out.flush()
