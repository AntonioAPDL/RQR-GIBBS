"""Independent development evaluation. No policy fitted or chosen here."""
from fit import *
from scipy.stats import beta

MENUS=['full','guard','five','dense','controls']
BASES={'five':FIVE,'dense':DENSE,'controls':FREE}
CAP=[150.,34.]
PEN=[.003,0.]
def avg(x,p,k):
    return (p*x[k]).sum(1)
def se(a):
    return a.std(ddof=1)/np.sqrt(len(a))
def quantile(x,p):
    positive=p>0
    v=x[positive]
    ix=np.argsort(v)
    c=p[positive][ix].cumsum()
    return v[ix][np.searchsorted(c,c[-1]*np.array([.5,.9,.99]))]
def single(x,name):
    return np.broadcast_to(np.array([float(a==name) for a in NAMES]),x['J'].shape)
def cp(k,n,alpha):
    return (beta.ppf(alpha,k,n-k+1) if k else 0.,beta.ppf(1-alpha,k+1,n-k) if k<n else 1.)
def dkw(o,r,law):
    # Additional family: 10 simultaneous menus, DKW + CP + two mean limits.
    a=.05/50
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
def metrics(x,p):
    n=len(p)
    j=avg(x,p,'J')
    w=avg(x,p,'W')
    d=x['D']
    below=(p*(d<-.10)).sum()/n
    above=(p*(d>.10)).sum()/n
    med,p90,p99=quantile(x['W'],p)
    # Check one uniform deployment against conditional integration.
    ix=(p.cumsum(1)<=x['U'][:,None]).sum(1)
    assert (ix<len(NAMES)).all() and (p[np.arange(n),ix]>0).all()
    jj=x['J'][np.arange(n),ix]
    ww=x['W'][np.arange(n),ix]
    for z in (jj-j,ww-w):
        assert abs(z.mean())<7*se(z)+1e-10
    return dict(N=n,returned=n,errors=0,joint=j.mean(),seJ=se(j),width=w.mean(),seW=se(w),
                median=med,p90=p90,p99=p99,clip=(p*(x['B']==0)).sum()/n,
                mass=avg(x,p,'P').mean(),below=below,above=above,empfail=avg(x,p,'V').mean(),
                realized_J=jj.mean(),realized_W=ww.mean())
def paired(x,p,q):
    a,b=avg(x,p,'J'),avg(x,q,'J')
    j=a-b
    w=avg(x,p,'W')-avg(x,q,'W')
    return dict(N=len(j),gain=(a*(1-b)).mean(),loss=((1-a)*b).mean(),dJ=j.mean(),seJ=se(j),
                dW=w.mean(),seW=se(w),relative=w.mean()/avg(x,q,'W').mean(),
                dmass=(avg(x,p,'P')-avg(x,q,'P')).mean(),
                dmean=((p-q)*(abs(x['D'])<=.10)).sum()/len(j))
def curves(x):
    # Empirical one-law frontier, LP and sorted cost use identical draws.
    for r in np.arange(850,1001,1)/1000:
        ans={'r':r}
        for i,m in enumerate(MENUS):
            ans[m]=oracle(x['O'][:,i],r)
        for name,actions in BASES.items():
            sol=fixed_lp([x],actions,r)
            if sol is not None:
                ans[name+'_fixed']=sol[1]['value']
                assert ans[name]<=sol[1]['value']+1e-7
        yield ans

def evaluate(cache,out):
    z=json.loads((HERE/'locked.json').read_text())
    candidates=json.loads((HERE/'variants.json').read_text())
    rows=[]; pairs=[]; path=[]; limits=[]; cells=[]; variants=[]; grids=[]; hashes=[]
    X=[]
    for s in SIZES:
        for h,label in enumerate(LAWS,1):
            x=load(cache,s,h)
            hashes.append(dict(stream=s,law=label,N=len(x['F']),keys=sha(x['H'].tobytes()),record=digest(x)))
            if s==504: X.append(x)
    assert len({v['keys'] for v in hashes})==len(hashes)
    targets=[]
    for l,(label,x) in enumerate(zip(LAWS,X)):
        n=len(x['F'])
        assert (x['I'][:,:,1]-x['I'][:,:,0]>=466).all()
        assert np.all((x['P'] & (abs(x['D'])<=.10))==x['J'])
        for i,m in enumerate(MENUS):
            o=x['O'][:,i]
            path.append(dict(law=label,menu=m,mean_size=o[:,2].mean(),base=o[:,0].mean(),
                    **dkw(o,.95,l),lower_zero=(x['B'][:,4]==0).mean(),
                    lower_restricts=(x['B'][:,4]>0).mean(),upper_removed=(x['W'][:,0]>x['W'][:,12]).mean(),
                    projection_changes=(x['I'][:,2]!=x['I'][:,13]).any(1).mean()))
        policies={k:weights(x,z[k]) for k in CHOICES}
        policies.update({a:single(x,a) for a in NAMES})
        for k,p in policies.items():
            info=metrics(x,p)
            if k in CHOICES: info.update(selected=z[k]['name'],lower=kl(info['joint'],n,.001))
            rows.append(dict(law=label,method=k,**info))
            for i,m in enumerate(MENUS):
                if i==0 or (i in (1,2) and k in ['adaptive','fixed']) or (i==3 and k in CHOICES and k!='unrestricted') or (i==4 and k=='unrestricted'):
                    o=x['O'][:,i]
                    assert (avg(x,p,'J')<=np.isfinite(o[:,1])+1.e-10).all()
                    assert info['width']>=oracle(o,info['joint'])-1e-8
        targets.append(avg(x,policies['adaptive'],'J').mean())
        for a,b in [('adaptive',t) for t in ['fixed','dense_fixed','boot','common','zero','unrestricted']]+[('dense_adaptive','dense_fixed'),('dense_adaptive','adaptive')]:
            pairs.append(dict(law=label,first=a,second=b,**paired(x,policies[a],policies[b])))
        for name,policy in candidates.items():
            p=weights(x,policy)
            variants.append(dict(law=label,variant=name,joint=avg(x,p,'J').mean(),width=avg(x,p,'W').mean()))
        groups=codes(x,z['adaptive'])
        for g in range(8):
            mask=(groups==g)
            if not mask.any(): continue
            y={k:v[mask] for k,v in x.items()}
            for a in FIVE+['adaptive','fixed']:
                p=policies[a][mask]
                cells.append(dict(law=label,code=CODES[g],action=a,N=len(p),price=y['F'][:,0].mean(),
                                  leverage=y['F'][:,2].mean(),joint=avg(y,p,'J').mean(),width=avg(y,p,'W').mean(),
                                  **{k:v for k,v in paired(y,p,policies['common'][mask]).items() if k!='N'}))
        grids.extend([dict(law=label,**r) for r in curves(x)])
    # Protected conservative comparison, .02 family across 64 mean statements.
    a=.02/64
    low=[kl(t,len(x['J']),a) for t,x in zip(targets,X)]
    cap=lambda x,p,l: (p*np.minimum(x['W'],CAP[l])).sum()/len(p)/CAP[l]
    cost=[CAP[l]*kl(cap(x,weights(x,z['adaptive']),l),len(x['J']),a,False)+PEN[l] for l,x in enumerate(X)]
    actual=[avg(x,weights(x,z['adaptive']),'W').mean() for x in X]
    for family,actions in BASES.items():
        ids=[NAMES.index(t) for t in actions]
        q=np.array([[[kl(x['J'][:,i].mean(),len(x['J']),a,False) for i in ids]] for x in X])
        w=np.array([[[CAP[l]*kl(cap(x,single(x,t),l),len(x['J']),a) for t in actions]] for l,x in enumerate(X)])
        for name,target in [('matched',targets),('target95',[.95,.95])]:
            sol=fixed_lp(X,actions,target)
            relaxed=lp(q,w,low if name=='matched' else target)
            assert sol is not None and relaxed is not None
            p,stats=sol
            limits.append(dict(family=family,goal=name,r1=target[0],r2=target[1],cost=max(actual),**stats,
                               gap_emp=stats['value']-max(actual),conservative=relaxed[1]['value']-max(cost),
                               mix=' '.join(f'{k}={t:.8f}' for k,t in zip(actions,p[0]) if t>0)))
    for name,table in [('results',rows),('contrasts',pairs),('profile',path),('envelope',limits),('cells',cells),
                      ('frontier',grids),('achieved',variants),('seeds',hashes)]:
        save(table,out/(name+'.csv'))
    print(pd.DataFrame(rows).query('method=="adaptive"').to_string(index=False))
    print(pd.DataFrame(limits).to_string(index=False))
if __name__=='__main__':
    evaluate(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
