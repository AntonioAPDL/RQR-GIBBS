"""Retrospective checks, never used for training, selection or the original tests."""
from evaluate6 import *
from scipy.special import ndtr
from pathlib import Path


def replay(cache, dest):
    rules=json.loads((HERE/'locked.json').read_text())
    X=datasets(cache,604)
    limit,policy,asymptotic=[],[],[]
    constants=pd.read_csv(HERE.parent/'theory/constants.csv').set_index('law')
    # Elementary additional family. 6*2 reliability lower bounds, 6*2 width
    # upper bounds, 2*2 domain width lower bounds. Width uses capped realized
    # actions, not the caps of conditional means.
    delta=.05/28
    for i,(law,x) in enumerate(zip(LAWS,X)):
        n=len(x['W'])
        H=CAP[i]
        for j,k in [(0,'guard'),(15,'plugin')]:
            w=x['W'][:,j]
            assert np.array_equal(w,x['O'][:,int(j==15),0])
            limit.append(dict(law=law,domain=k,width=w.mean(),
                              lower=H*kl(np.minimum(w,H).mean()/H,n,delta)))
        for label,rule in rules.items():
            p=weights(x,rule)
            w=avg(x,p,'W')
            r=avg(x,p,'J')
            capmean=(np.minimum(x['W'],H)*p).sum()/n
            policy.append(dict(law=law,rule=label,width=w.mean(),r=r.mean(),
                               r_lower=kl(r.mean(),n,delta),
                               upper=H*kl(capmean/H,n,delta,False)+PEN[i]))
            row=rule['rows']['000']
            assert any(row.values())
            assert all(a=='common' or a.startswith('grid') for a,t in row.items() if t>0)
            b=sum(t*(1-int(a[-1])/8) for a,t in row.items() if a.startswith('grid'))
            c=constants.loc[law]
            p0=row.get('common',0.)
            asymptotic.append(dict(law=law,rule=label,common=p0,fraction=b,
                                   success=p0*c.common_success+(1-p0)*ndtr(c.z),
                                   coefficient=b*c.t0*c.A_sd))
    save(limit,dest/'domain.csv')
    save(policy,dest/'simultaneous.csv')
    save(asymptotic,dest/'transfer_limits.csv')
    # Decompose label substitution and assignment in both directions.
    table=[]
    for law,x in zip(LAWS,X):
        for family,src,alt in [('rate','rate','out'),('out','out','rate')]:
            p=weights(x,rules[family])
            for other in [src,alt,'plugin','common']:
                q=p.copy()
                if other!=src:
                    q[:,INDEX[other]]+=q[:,INDEX[src]]
                    q[:,INDEX[src]]=0
                table.append(dict(law=law,assignment=family,label=other,
                                  **metrics(x,q)))
    save(table,dest/'substitution.csv')


def check():
    read=lambda name:pd.read_csv(HERE/(name+'.csv'))
    z=read('results').set_index(['law','rule'])
    v=read('validation')
    assert len(v)==30 and (v.status=='ok').all()
    assert v[['residual','complement','gap']].max().max()<1e-7
    r=read('envelope')
    assert r[['residual','complement','gap']].max().max()<1e-7
    assert len(z)==54 and (z.N==50000).all() and z.errors.sum()==0
    # Independent binomial KL formula on fractional averages
    def invert(p,x,level):
        assert abs(50000*(p*np.log(p/x)+(1-p)*np.log((1-p)/(1-x)))+np.log(level))<1e-5
    for i,row in z.dropna(subset=['lower']).iterrows():
        invert(row.joint,row.lower,.01/12)
    for row in read('feasible').itertuples():
        invert(z.loc[row.law,row.rule].joint,row.bound,.01/4)
    for law in LAWS:
        for row in read('contrasts').query('law==@law').itertuples():
            assert abs(z.loc[law,row.first].width-z.loc[law,row.second].width-row.dW)<1e-8
            assert abs(row.dJ-row.gain+row.loss)<1e-8
        a=read('cells').query('law==@law')
        u=a.iloc[0]
        assert abs(u.contribution-a.contribution.iloc[1:].sum())<1e-8
        assert abs(u.direct-z.loc[law,'out'].width+z.loc[law,'projected'].width)<1e-8
        assert abs(u.gain-u.loss-z.loc[law,'out'].joint+z.loc[law,'projected'].joint)<1e-8
    b=pd.read_csv(HERE.parent/'dual/bounds.csv')
    comp=pd.read_csv(HERE.parent/'dual/components.csv')
    for t in b.itertuples():
        v=comp[(comp.family==t.family)&(comp.goal==t.goal)].groupby('cost').lower.sum()
        assert abs(min(v[0]-.003,v[1])-t.lower)<1.e-8
        assert t.lower<=t.witness<=r[(r.family==t.family)&(r.goal==t.goal)].gap_emp.iloc[0]+1e-7
    with np.load(HERE/'frontier.npz',allow_pickle=False) as f:
        for law in LAWS:
            for d in DOMAINS:
                a=f[law+'_'+d]
                assert np.all(np.diff(a[:,0])>0) and (np.diff(a[:,1])>=-1e-10).all()
                rr=read('oracle').query('law==@law and domain==@d').iloc[0]
                assert abs(a[np.searchsorted(a[:,0],.95),1]-rr.cost95)<1e-8
                assert abs(a[-1,0]-rr.exists)<1e-9
    print('Primary contrasts, dual ledgers, LPs, confidence limits and profile arrays verified.')


def compact(dest):
    raw=pd.read_csv(dest/'frontier.csv',float_precision='round_trip')
    np.savez_compressed(dest/'frontier.npz',**{a+'_'+b:t[['r','cost']].to_numpy()
                        for (a,b),t in raw.groupby(['law','domain'])})


if __name__=='__main__':
    if sys.argv[1]=='test': check()
    else:
        replay(Path(sys.argv[1]),Path(sys.argv[2]))
        compact(Path(sys.argv[2]))
