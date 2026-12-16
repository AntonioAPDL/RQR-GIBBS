from experiment import *
sys.path.insert(0,str(D))
from reindex8 import bridge
from compare import test
from scipy.stats import binomtest
from scipy.integrate import quad
import math
def check_inputs():
    from core import profile
    for j,law in enumerate(laws):
        for n in (500,5000):
            xs=draw(801,j,n,0,20 if n==500 else 4)
            k=K[n]
            for e in epsilons(law,n).values():
                h=plugin(xs,k,e)
                for budget in [np.zeros_like(h),h]:
                    fits={name:fit(xs,k,budget,name) for name in arms}
                    for i,x in enumerate(xs):
                        r,_=bridge(x,k,budget[i])
                        w,_=bridge(x,k,budget[i],H=.625,nominal=True)
                        assert np.array_equal(list(map(float,r)),fits['E'][i,:2])
                        assert np.allclose(list(map(float,w)),fits['C'][i,:2],atol=2e-11,rtol=1e-13)
                        s=Scan(x,k)
                        winners={tuple(x[[u,v]]) for b,(u,v) in profile(s) if b<=e}
                        for name,y in fits.items():
                            a=np.empty(1)
                            lib.reachable(1,n,k,x,e,y[i],a)
                            assert a[0]==(tuple(y[i,:2]) in winners)
        if j==3: den=lambda x:math.exp(-x*x/2)/math.sqrt(2*math.pi)
        elif j==2: den=lambda x:math.exp(-x) if x>=0 else 0.
        else:
            z=BASE[law]
            den=lambda x:math.exp(-.5*(math.log(x)/z.h)**2)/(x*z.h*math.sqrt(2*math.pi)*ndtr(z.t)) if x>0 and math.log(x)<z.h*z.t else 0.
        cuts=[-10,-.1,0,1.e-5,.1,1.,2.,5.,20.,70.,220.,500.,5000.]
        if j==0:cuts.sort();cuts=sorted(cuts+[math.exp(z.h*z.t)])
        for y in range(2):
            vals=truth(law,np.array(cuts))[y]
            for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
                v=quad(lambda x:den(x)*(x-scales.loc[law,'mu'])**y,a,b,epsabs=1e-12,epsrel=1e-12)[0]
                assert abs(v-(vals[i+1]-vals[i]))<1e-10
    print('576 R and 576 W checks passed, plus profile membership and independent quadrature')
def tables(path):
    get=lambda name:pd.read_csv(path/(name+'.csv'))
    x,y,k,s=map(get,['results','contrasts','keys','shared_test'])
    assert k.R.sum()==2*N+120000 and len(k)==8 and k.inputs.nunique()==8
    assert len(x)==264 and x.primary.sum()==32 and y.primary.sum()==24
    assert (x.fallback==0).all() and (x.ambiguous==0).all()
    assert (abs(x.joint+x.content_fail+x.below+x.above-x.both-1)<1.e-11).all()
    E=x[x.arm=='E'].set_index(['law','n','setting','policy'])
    assert (E.match==1).all() and (E.off_path==0).all()
    for r in x.itertuples():
        if r.primary:
            u=binomtest(round(r.joint*N),N).proportion_ci(1-.025/32)
            assert abs(r.lower-u.low)+abs(r.upper-u.high)<1e-10
    for r in y.itertuples():
        assert abs((r.win-r.loss)/r.R-r.delta)<1e-11
        if r.primary:
            a,b=(binomtest(v,N).proportion_ci(1-.025/48) for v in [r.win,r.loss])
            assert max(abs(r.lower-a.low+b.high),abs(r.upper-a.high+b.low))<1e-10
    assert len(s)==14 and s.low.min()>.95
    kl=s.joint*np.log(s.joint/s.low)+(1-s.joint)*np.log((1-s.joint)/(1-s.low))
    assert np.max(abs(s.R*kl-np.log(14/.05)))<1e-6
    frontier=[]
    for (law,setting,arm),g in x.query('primary==1').groupby(['law','setting','arm']):
        z=g[g.policy=='zero'].iloc[0];p=g[g.policy=='plugin'].iloc[0]
        pi=(.95-z.joint)/(p.joint-z.joint)
        valid=0<=pi<=1
        frontier.append(dict(law=law,setting=setting,arm=arm,bracket=int(valid),
                     plugin_prob=pi if valid else None,width=z.width+pi*(p.width-z.width) if valid else None))
    save(frontier,path/'interpolate.csv')
    print('Independent probability checks passed')
if __name__=='__main__':
    test()
    check_inputs()
    tables(Path(sys.argv[1]) if len(sys.argv)>1 else D)
