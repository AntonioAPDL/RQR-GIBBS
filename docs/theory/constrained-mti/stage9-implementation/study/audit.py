"""Reconstruct checks from CSV without importing the solver or the analysis module."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.special import rel_entr
from math import sqrt,exp,log

def kl_end(p,t,up):
    # Direct bisection on the original scale, independent of analysis9's root solver.
    a,b=(p,1.) if up else (0.,p)
    for step in range(70):
        x=(a+b)/2
        far=rel_entr(p,x)+rel_entr(1-p,1-x)>t
        if far==up:b=x
        else:a=x
    return (a+b)/2

def check(path):
    D=Path(path)
    a=pd.read_csv(D/'lock.csv',dtype={'leaf':str})
    t=pd.read_csv(D/'training.csv').set_index('name')
    assert (a.prob>0).all() and not a.duplicated(['name','arm','leaf','action']).any()
    assert (a.groupby(['name','leaf']).prob.sum()-1).abs().max()<1e-12
    assert a.groupby('name').leaf.nunique().eq(6).all() and 'two' not in set(a.action)
    assert len(t)==18 and t.support.eq(a.groupby('name').size()).all()
    assert (t.cost-t.dual).abs().max()<1e-8
    assert (t[['J_Matched','J_LN']].min(axis=1)-t.target).min()>=-1e-8
    parts=pd.read_csv(D/'parts.csv').set_index(['law','left','right'])
    assert len(parts)==28 and parts.index.is_unique
    rows=[]
    frontier=[]
    keys=set()
    for law in ['Matched','LN']:
        def read(label):
            q=pd.read_csv(D/f'{law}_{label}.csv')
            assert q.law.eq(law).all() and q.N.eq(500000).all()
            return q
        y=read('rates').set_index('name')
        assert y.index.is_unique and len(y)==38 and set(t.index)<=set(y.index)
        assert (y.J+y.mass_fail+y.below+y.above-y.both-1).abs().max()<4e-10
        assert (y.absD>=abs(y.D)-1e-11).all() and (y.extra.between(0,1+1e-11)).all()
        for b in (y.lo,y.hi):
            k=rel_entr(y.J,b)+rel_entr(1-y.J,1-b)
            assert (y.N*k-log(152/.02)).abs().max()<1e-5
        diag=read('diag').iloc[0]
        assert diag.stream==903 and len(diag.key)==64
        keys.add(diag.key)
        assert diag.projection_error<=diag.T_error+1e-10
        tail=read('tails')
        assert len(tail)==9 and (np.diff(tail.iloc[:,3:],axis=1)>=0).all()
        g=read('decomposition')
        for arm,u in g.groupby('arm'):
            for v,w in [('J','dJ'),('width','dW')]:
                x=y[v]
                v00,v10,v01,v11=x.fixE_E,x.fixC_E,x['fixE_'+arm],x['fixC_'+arm]
                truth=[v11-v00,v10-v00,v11-v10,v01-v00,v11-v01,v11-v10-v01+v00]
                assert np.allclose(u[w],truth,rtol=0,atol=5e-10)
        cs=read('contrasts')
        assert len(cs)==14 and cs.whi.notna().sum()==3
        for r in cs.itertuples():
            i,j=y.loc[r.left],y.loc[r.right]
            assert abs(i.J-j.J-r.deltaJ)<1e-10 and abs(i.width-j.width-r.deltaW)<1e-9
            assert r.jlo<=r.deltaJ<=r.jhi
            p,q=parts.loc[law,r.left,r.right]
            cutoff=log(112/.015)/r.N
            assert abs(p-q-r.deltaJ)<1e-10
            assert abs(kl_end(p,cutoff,False)-kl_end(q,cutoff,True)-r.jlo)<1e-10
            assert abs(kl_end(p,cutoff,True)-kl_end(q,cutoff,False)-r.jhi)<1e-10
            if np.isnan(r.whi):continue
            assert (r.left,r.right) in [('fixC_T','fixC_C'),('fit_T','fit_C'),('fit_T','fit_E')]
            half=norm.ppf(1-.015/12)*r.W_se
            assert max(abs(r.whi-r.deltaW-half),abs(r.deltaW-r.wlo-half))<1e-10
            # Independent post hoc empirical Bernstein upper sensitivity bound.
            # Uniform over a countable scale grid. Use only levels above observed maxima.
            bounds=[]
            for l in range(6,20):
                B=2**l
                if r.max_abs+1.e-7>=B:continue
                j0=l-5
                logterm=log(2*6*j0*(j0+1)/.015)
                if law=='LN':
                    h=1.25
                    sd=sqrt(exp(h*h)*np.expm1(h*h))
                    v=log(sd*B)/h
                    # Drop the nonpositive subtraction in the stop-loss formula.
                    tail=500*exp(h*h/2)/sd*norm.sf(v-h)
                else:
                    assert exp(3.5*1.850213)/19<64
                    tail=0.
                extra=sqrt(2*logterm)*(r.W_se+1e-10)+14*B*logterm/(3*(r.N-1))
                bounds.append((r.deltaW+1e-8+extra+tail,B,tail))
            ub,B,tail=min(bounds)
            gain=(r.right=='fit_E')
            p=min(i.lo,j.lo)
            rate=(gain or r.jlo>-.003)
            def passed(u):return p>=.95 and rate and (u<=-.20 if gain else u<.05)
            rows.append(dict(law=law,left=r.left,right=r.right,min_lower=p,
                         paired_lower=r.jlo,upper=r.whi,pass_locked=passed(r.whi),
                         EB_upper=ub,B=B,tail=tail,pass_sensitivity=passed(ub),
                         batch_ratio=r.batch_se/r.W_se,half_width=half))
        for name in t.index:
            rr=y.loc[name]
            frontier.append(dict(name=name,law=law,target=t.loc[name,'target'],J=rr.J,
                                 lo=rr.lo,width=rr.width,width_se=rr.width_se))
    assert len(keys)==2
    for n,tab in [('gates',rows),('frontier',frontier)]:
        df=pd.DataFrame(tab)
        if n=='gates':print(df.round(6).to_string(index=False))
        content=df.to_csv(index=False,float_format='%.12g')
        f=D/(n+'.csv')
        if '--write' in sys.argv:f.write_text(content)
        else:assert f.read_text()==content
    print("Passed structural, probability, pairing, decomposition, optimization and tail checks.")

if __name__=='__main__':
    assert __debug__
    check(Path(__file__).resolve().parent)
