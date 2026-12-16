"""Descriptive post-lock diagnostics. No new policy fitting."""
from evaluate import *
def main(cache,out):
    z=json.loads((HERE/'locked.json').read_text())
    rows=[]
    for l,key in enumerate(LAWS):
        x=load(cache,504,l+1)
        n=len(x['J'])
        # Re-read independent x using deterministic sample keys. Retained means
        # use the original scientific e, distinct from each internal budget.
        ids=x['I']
        law=DISTS[key]
        closed=[]
        for i in range(n):
            obs=np.sort(law.q(np.random.default_rng([31071963,504,l+1,500,i]).random(500)))
            a,b=ids[i].T
            sums=np.r_[0.,np.cumsum(obs,dtype=np.longdouble)]
            d=(sums[b+1]-sums[a])/(b+1-a)-sums[-1]/500
            assert np.min(np.abs(np.abs(d)/law.sd-.10))>1e-12
            closed.append(abs(d)>.10*law.sd)
        for name in ['adaptive','dense_adaptive']:
            p=weights(x,z[name])
            q=p.mean(axis=0)
            a=avg(x,p,'J')
            b=avg(x,p,'W')
            # Counterfactual independent assignment preserving the marginal
            # action probabilities within this law. U-statistic excludes i=i'.
            c=(n*(x['J']@q)-a)/(n-1)
            d=(n*(x['W']@q)-b)/(n-1)
            assert np.min(c)>-1e-9 and np.max(c)<1+1.e-9
            matched=[fixed_lp([x],g,a.mean())[1]['value'] for g in (FIVE,DENSE)]
            rows.append(dict(law=key,policy=name,N=n,J=a.mean(),W=b.mean(),shuffled_J=c.mean(),shuffled_W=d.mean(),
                             dJ=a.mean()-c.mean(),dW=b.mean()-d.mean(),closed_scientific_miss=np.sum(p*closed)/n,
                             five_individual=matched[0],dense_individual=matched[1]))
    save(rows,out/'mechanism.csv')
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
# Separate descriptive feasibility check with a joint 95% MC family, 10 one-sided
# limits. Both always-zero and lower endpoint are fixed feasible witnesses.
if __name__=='__main__':
    records=[]
    for h,label in enumerate(LAWS,1):
        x=load(Path(sys.argv[1]),504,h)
        z=json.loads((HERE/'locked.json').read_text())
        n=len(x['J'])
        for name in ['lower','zero','adaptive','dense_adaptive','common']:
            lo=name in ('lower','zero')
            p=single(x,name) if name in NAMES else weights(x,z[name])
            r=avg(x,p,'J').mean()
            records.append(dict(law=label,method=name,rate=r,side='lower' if lo else 'upper',
                                bound=kl(r,n,.005,lo)))
    save(records,(Path(sys.argv[2]) if len(sys.argv)>2 else HERE)/'feasible.csv')
