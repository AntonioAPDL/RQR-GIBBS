"""Independent table and formula checks. Run python study/audit.py [study-directory]."""
from run import *
from scipy.stats import binomtest
from scipy.integrate import quad
from math import pi,exp
def check(dest):
    load=lambda a:pd.read_csv(dest/(a+'.csv'))
    k,c,r,q,t,z,h=map(load,('keys','capacity','rules','critical','tails','curves','range'))
    assert len(k)==8 and k.inputs.nunique()==8 and k.N.sum()==265000 and (k.errors==0).all()
    assert (k.stream==702).all() and len(c)==45 and len(r)==135 and len(q)==8
    assert np.all(c.ambiguous==0) and np.all(r.ambiguous==0)
    def verify(u,v):
        y=round(u.N*v)
        assert abs(y-u.N*v)<1.e-6
        ci=binomtest(y,u.N).proportion_ci(1-.015/180)
        assert abs(ci.low-u.lower)<1.e-10 and abs(ci.high-u.upper)<1.e-10
    ix=['law','n','setting']
    for row in c.merge(h,on=ix).itertuples():
        verify(row,row.C)
        assert row.lower<=row.range_capacity+1e-12
        assert abs(row.M-ndtr(Z)*(2*ndtr(row.r)-1))<1e-11
    for row in r.merge(c[ix+['C']],on=ix).itertuples():
        verify(row,row.J)
        assert abs(row.J+row.mass_fail+row.below+row.above-row.overlap-1)<1e-11
        assert abs(row.J+row.residual-row.C)<1e-11
        assert abs(row.unavoidable+row.C-1)<1e-11
    for line in q.itertuples():
        u=z[(z.law==line.law)&(z.n==line.n)]
        for col in ('C','lower','upper'):
            assert np.min(np.diff(u[col]))>=0
        assert len(u)==161 and np.all(u.lower<=u.C) and np.all(u.C<=u.upper)
        assert abs(2*exp(-2*line.N*line.dkw**2)-.02/8)<1.e-12
        for col,x in [('C',line.r95),('lower',line.rhi),('upper',line.rlo)]:
            f=u.loc[u[col]>=.95,'r'].min()
            assert f-.025-1.e-10<=x<=f+1.e-10
    for name,m in [('C',c),*[(a,r[r.rule==a]) for a in POLICIES]]:
        x=t.copy()
        x['w']=x[name]*x['count']
        a=m.merge(x.groupby(ix)[['w','count']].sum().reset_index(),on=ix)
        assert len(a)==45 and np.all(a['count']==a.N)
        assert np.max(abs(a.w/a.N-a['C' if name=='C' else 'J']))<1.e-11
    for K,d in [(2,.5),(5,3.74),(9,3.701)]:
        g=d*(np.arange(K)-(K-1)/2)
        cuts=[-40,*((g[1:]+g[:-1])/2),40]
        f=lambda x:exp(-.5*min((x-g)**2))/sqrt(2*pi)
        p=quad(f,-40,40,points=cuts,epsrel=1.e-12,epsabs=1.e-12,limit=250)[0]/K
        assert abs(p-(1-2*(1-1/K)*ndtr(-d/2)))<1.e-11
    for j,_ in enumerate(DESIGNS):
        block7=simulate(707,j,0)
        assert block7==simulate(707,j,0)
    print('Checked all simulation limits, 8 inverted bands, tail strata, failure accounting and testing grid.')
if __name__=='__main__': check(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
