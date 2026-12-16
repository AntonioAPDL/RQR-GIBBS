"""Run on stream 604 only after the lock. No further selection."""
from learn import *
from data6 import sha
from evaluate import CAP, PEN, cp

def dkw(o,r,law):
    # Additional family: 16 simultaneous menus, DKW + CP + two mean limits.
    a=.05/80
    w=o[:,0]
    n=len(w)
    up=np.sqrt(np.log(2/a)/(2*n))
    H=CAP[law]
    cap=np.minimum(w,H).mean()/H
    base=H*kl(cap,n,a)
    top=H*kl(cap,n,a,False)+PEN[law]
    # Integrals with shifted quantile limits
    inc=lambda p:oracle(o,min(1.,p))-w.mean() if p<=1 else np.inf
    L=base+inc(max(0.,r-up))
    U=top+inc(r+up)-inc(up)
    p=np.isfinite(o[:,1])
    return dict(exists=p.mean(),cost95=oracle(o,r),lower=L,upper=U if np.isfinite(U) else np.inf,
                **dict(zip(['lo_exists','hi_exists'],cp(int(p.sum()),n,a))))



def constant(x,j):
    return np.broadcast_to(np.eye(len(NAMES))[j],x['J'].shape)


def metrics(x,p):
    n=len(p)
    r,w=[avg(x,p,k) for k in ('J','W')]
    assert p.shape==x['J'].shape
    mass=(p*(x['P']>=.9)).sum()/n
    above=(p*(x['D']>.1)).sum()/n
    below=(p*(x['D']<-.1)).sum()/n
    active=p>0
    costs=x['W'][active]
    order=costs.argsort()
    cdf=p[active][order].cumsum()
    med,q90,q99=costs[order][np.searchsorted(cdf,cdf[-1]*np.array([.50,.90,.99]))]
    idx=(p.cumsum(1)<=x['U'][:,None]).sum(1)
    assert (idx<p.shape[1]).all()
    for k,v in [('J',r),('W',w)]:
        delta=x[k][np.arange(n),idx]-v
        assert abs(delta.mean())<=7*delta.std()/np.sqrt(n)+1e-10
    return dict(joint=r.mean(),width=w.mean(),seJ=r.std(ddof=1)/np.sqrt(n),seW=w.std(ddof=1)/np.sqrt(n),
                median=med,p90=q90,p99=q99,mass=mass,above=above,below=below,
                empirical=avg(x,p,'V').mean(),clip=(p*(x['B']==0)).sum()/n)


def paired(x,p,q):
    a,b=avg(x,p,'J'),avg(x,q,'J')
    dw=avg(x,p-q,'W')
    d10=((p-q)*np.minimum(x['W'],10.)).sum(1)
    d20=((p-q)*np.minimum(x['W'],20.)).sum(1)
    return dict(gain=(a*(1-b)).mean(),loss=((1-a)*b).mean(),dJ=(a-b).mean(),
                seJ=(a-b).std(ddof=1)/np.sqrt(len(a)),dW=dw.mean(),seW=dw.std(ddof=1)/np.sqrt(len(a)),
                d10=d10.mean(),d20=d20.mean(),max_delete=abs(dw-dw.mean()).max()/(len(a)-1))


def projection(x,p):
    q=p.copy()
    q[:,0]+=p[:,15:].sum(1)
    q[:,15:]=0
    return q


def decompose(x,p,old):
    # Preserve label randomness when projecting each exterior label to common.
    group=groups(x,'old')
    diff=x['J'][:,15:]-x['J'][:,[0]]
    j=p[:,15:]
    inc=(j*(diff>0)).sum(1)
    dec=(j*(diff<0)).sum(1)
    changed=(j*(x['I'][:,15:]!=x['I'][:,[0]]).any(2)).sum(1)
    above=(p*(x['B']>x['B'][:,[0]])).sum(1)
    shift=avg(x,p-projection(x,p),'W')
    reallocated=avg(x,projection(x,p)-old,'W')
    assert np.allclose(inc-dec,avg(x,p-projection(x,p),'J'))
    assert (shift<=1e-11).all() and (changed<=above+1e-11).all()
    for label in ['all',*LEAVES]:
        keep=np.ones(len(j),bool) if label=='all' else group==LEAVES.index(label)
        if not keep.any(): continue
        mean=lambda v:v[keep].mean()
        yield dict(leaf=label,N=keep.sum(),above=mean(above),changed=mean(changed),
                   gain=mean(inc),loss=mean(dec),direct=mean(shift),reassign=mean(reallocated),
                   dJ=mean(avg(x,p-old,'J')),net=mean(shift+reallocated),contribution=keep.mean()*mean(shift+reallocated))


def evaluate(cache,dest):
    locked=json.loads((HERE/'locked.json').read_text())
    variants=json.loads((HERE/'variants.json').read_text())
    records=[]
    for stream,n in [(601,1000),(602,10000),(603,5000),(604,50000)]:
        X=datasets(cache,stream)
        for law,x in zip(LAWS,X):
            assert len(x['H'])==n
            records.append(dict(stream=stream,law=law,n=n,hashes=sha(x['H'].tobytes()),digest=digest(x)))
    assert len(set(r['hashes'] for r in records))==8
    rows,comparisons,detail,oracles,curves,achieved,limits,feas=[],[],[],[],[],[],[],[]
    goal=[]
    for i,(law,x) in enumerate(zip(LAWS,X)):
        assert np.array_equal(x['J'],(x['P']>=.90)&(abs(x['D'])<=.10))
        z={k:weights(x,p) for k,p in locked.items()}
        z.update(C=weights(x,LEGACY['adaptive']),E=weights(x,REF),projected=projection(x,z['out']))
        z.update({'action_'+k:constant(x,j) for j,k in enumerate(NAMES)})
        for k,p in z.items():
            info=metrics(x,p)
            if k in locked:
                info.update(lower=kl(info['joint'],n,.01/12),exploratory=locked[k]['exploratory'])
            if k in ['action_lower','out']:
                lo=k=='action_lower'
                feas.append(dict(law=law,rule=k,side='lower' if lo else 'upper',bound=kl(info['joint'],n,.01/4,lo)))
            rows.append(dict(law=law,rule=k,N=n,returned=n,errors=0,**info))
            if k=='out': goal.append(info['joint'])
            d={'old':'old_menu','oldfixed':'old_menu','projected':'old_menu','C':'old_menu','E':'old_menu',
               'plug':'plugin','out':'out_menu','fixed':'out_menu','rate':'rate'}.get(k,'full')
            for domain in {d,'full'}:
                o=x['O'][:,DOMAINS.index(domain)]
                assert (avg(x,p,'J')<=np.isfinite(o[:,1])+1e-10).all()
                assert info['width']>=oracle(o,info['joint'])-1e-9
        for k in ['old','plug','rate','fixed','oldfixed','C','E','action_common']:
            comparisons.append(dict(law=law,first='out',second=k,**paired(x,z['out'],z[k])))
        detail.extend(dict(law=law,**d) for d in decompose(x,z['out'],z['old']))
        for k,p in variants.items():
            a=weights(x,p)
            achieved.append(dict(law=law,name=k,joint=avg(x,a,'J').mean(),width=avg(x,a,'W').mean()))
        for j,d in enumerate(DOMAINS):
            o=x['O'][:,j]
            oracles.append(dict(law=law,domain=d,size=o[:,2].mean(),base=o[:,0].mean(),
                                **dkw(o,.95,i)))
            delta=np.sort(o[:,1]-o[:,0])
            cap=np.isfinite(delta).sum()
            integral=np.r_[0.,np.cumsum(delta[:cap])]/n
            for count in sorted(set(range(0,n+1,50))|{cap}):
                if count<=cap:
                    curves.append(dict(law=law,domain=d,r=count/n,cost=o[:,0].mean()+integral[count]))
    for k in CLASSES:
        for name,r in [('matched',goal),('target95',[.95,.95])]:
            sol=solve(X,k,r)
            if sol is None:
                limits.append(dict(family=k,goal=name,status='infeasible'))
            else:
                p,diag=sol
                lim=dict(family=k,goal=name,status='ok',gap_emp=diag['value']-max(
                    avg(x,weights(x,locked['out']),'W').mean() for x in X),**diag)
                for law,x in zip(LAWS,X):
                    a=weights(x,p)
                    lim[law+'_R']=avg(x,a,'J').mean()
                    lim[law+'_W']=avg(x,a,'W').mean()
                limits.append(lim)
    for name,table in dict(results=rows,contrasts=comparisons,cells=detail,oracle=oracles,
                           frontier=curves,achieved=achieved,envelope=limits,seeds=records,feasible=feas).items():
        save(table,dest/(name+'.csv'))
    print(pd.DataFrame(rows).dropna(subset=['lower'])[['law','rule','joint','lower','width']].to_string(index=False))


if __name__=='__main__': evaluate(*map(Path,sys.argv[1:]))
