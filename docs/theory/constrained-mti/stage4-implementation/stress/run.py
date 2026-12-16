"""Development stream 413. Run after bash study/build.sh in stage4-implementation.

Runs on Linux. Store optional row-level data outside Git with --keep /tmp/name.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from math import sqrt
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import ndtr, ndtri, stdtr
from scipy.stats import beta

D = Path(__file__).resolve().parent
PILOT = D.parents[1]/'stage3/pilot'
sys.path[:0] = [str(D.parent/'study'), str(PILOT)]
from model import Scan, required, old, contact as poly
from kernel import roots, quantile

MIX = {"rare002":.002, "rare010":.01}
KEY = {"normal":1, "t3":2, "LN":3, "contact":4, "rare002":5, "rare010":6}
B = 399
METHODS = ("raw","common","bootstrap","anchor","zero","range")
H = 1.25
SQ3 = sqrt(3.)

def phi(x):
    return np.exp(-.5*x*x)/sqrt(2*np.pi)

def moments(law):
    if law in ("LN","mirror"):
        m = np.exp(.5*H**2)
        return (m if law=="LN" else -m),m*sqrt(np.expm1(H**2))
    if law=="contact":
        return poly.mu,poly.sd
    if law=="t3":
        return 0.,SQ3
    w = MIX.get(law,0.)
    return 12*w,sqrt(1+144*w*(1-w))

def tails(law,x):
    """CDF, survival, centered partial first moment."""
    mu,_ = moments(law)
    if law in ("LN","mirror"):
        t = np.log(abs(x))/H
        lower = (ndtr(t-H)-ndtr(t))*abs(mu)
        upper = (ndtr(-t)-ndtr(H-t))*abs(mu)
        p = t if law=="LN" else -t
        return ndtr(p),ndtr(-p),np.where(t<=0,lower,upper)
    if law=="contact":
        u = .4+np.sinh(np.arcsinh(3*SQ3*x)/3)/SQ3
        return u,1-u,poly.primitive(u)-poly.primitive(0.)-mu*u
    if law=="t3":
        return stdtr(3,x),stdtr(3,-x),-SQ3/np.pi/(1+x*x/3)
    w = MIX.get(law,0.)
    p = (1-w)*ndtr(x)+w*ndtr(x-12)
    q = (1-w)*ndtr(-x)+w*ndtr(12-x)
    ctr = -(1-w)*phi(x)-w*phi(x-12) + 12*w*(1-w)*(ndtr(x-12)-ndtr(x))
    return p,q,ctr

def density(law,x):
    if law in ("LN","mirror"):
        return phi(np.log(abs(x))/H)/(H*abs(x))
    if law=="t3":
        return 2/(np.pi*SQ3)/(1+x*x/3)**2
    if law=="contact":
        u = tails(law,x)[0]
        return 1/(1+12*(u-.4)**2)
    w = MIX.get(law,0.)
    return (1-w)*phi(x)+w*phi(x-12)

def draw(key,n,i,none):
    seed = [31071963,413,KEY[key],n,i,int(none)]
    rng = np.random.default_rng([*seed,0])
    boot_seed = int(np.random.default_rng([*seed,1]).integers(2**62))
    number = -1
    if key=="contact":
        x = poly.Q(rng.random(n))
    elif key=="LN":
        x = rng.lognormal(0,H,n)
    elif key=="t3":
        x = rng.standard_t(3,n)
    else:
        x = rng.standard_normal(n)
        if key in MIX:
            high = np.zeros(n,dtype=bool) if none else rng.random(n)<MIX[key]
            number = int(high.sum())
            x = x+12*high
    return x,boot_seed,number

def budgets(law,n):
    if law=="contact":
        return [("contact",poly.mu),("drifting",poly.mu-.3*n**(-.25)),("fixed",poly.mu-.1)]
    sig = moments(law)[1]
    return [(f"e{int(100*a):02}",a*sig) for a in ((.05,.10,.20) if law in MIX else (.10,))]

@lru_cache(None)
def design(n,c):
    k = required(n,str(c))
    prob = .95/old.calibration(c,0.)[2]
    return k,prob,ndtri(prob)

def fit(s,c,e,seed,external_sd):
    """Separate estimation from population evaluation. Only anchor uses external_sd."""
    n,k = s.n,s.k
    _,prob,t = design(n,c)
    pilot = s.select(e)
    i,j = pilot
    m = j+1-i
    shift = s.shift(pilot)
    r = s.x-s.p[-1]/(n*s.den)
    z = -r
    z[i:j+1] += (r[i:j+1]-shift)*(n/m)
    score = np.sort(z if shift<=0 else -z)
    v = np.std(score)
    assert v>0 and m<n
    within = s.x[i:j+1].var()
    assert abs(v*v-(s.x.var()+(n/m-2)*within))<1e-10*(1+v*v)
    ys = roots(score,seed,B)
    if np.isnan(ys).any():
        raise FloatingPointError("bootstrap root nan")
    q = quantile(ys,prob)
    rad = external_sd**2-(2-1/c)*within
    b = max(0.,e-t*v/sqrt(n))
    b_boot = max(0.,e-max(t,q)*v/sqrt(n))
    b_ext = max(0.,e-t*sqrt(max(rad,0.))/sqrt(n))
    bars = [e,b,b_boot,b_ext,0.,np.inf]
    fits = [pilot,s.select(b),s.select(b_boot),s.select(b_ext),s.select(0.),(0,n-1)]
    return bars,fits,v,int(q<t),int(rad<0),int(np.isinf(ys).sum())

def evaluate(s,law,c,e,seed,check):
    n,k = s.n,s.k
    mu,sd = moments(law)
    bars,fits,v,floor,neg,infroots = fit(s,c,e,seed,sd)
    ids = np.array(fits)
    l,h = s.x[ids].T
    left,_,Bl = tails(law,l)
    _,right,Bh = tails(law,h)
    mass = (1-left)-right
    d = (Bh-Bl)/mass
    assert np.all(mass>0) and np.all(mass<1) and np.all(np.isfinite(d))
    if check:
        for a,b,p,u in zip(l,h,mass,d):
            cut = [v for v in [-6,-1,0,.1,1,5,10,12,15] if a<v<b]
            for r,expected in ((0,p),(1,p*u)):
                ans,err = quad(lambda x: (x-mu)**r*density(law,x),a,b,points=cut,
                               epsabs=1e-11,epsrel=1e-11,limit=300)
                assert abs(ans-expected)<2e-9*sd and err<1e-8*sd
    rows = []
    for z,method in enumerate(METHODS):
        i,j = fits[z]
        count = j+1-i
        assert count>=k
        emp = s.shift(fits[z])
        fractional = method!="range" and count>k
        if fractional:
            assert count==k+1
        bad = method!="range" and not s.balanced(fits[z],bars[z])
        assert not bad or fractional
        rows.append(dict(method=method,lower=l[z],upper=h[z],count=count,width=(h[z]-l[z])/sd,
                         p=mass[z],D=d[z]/sd,emp=emp/sd,tilt=0. if fractional else emp/sd,
                         left=left[z],right=right[z],mass=int(mass[z]>=c),low=int(d[z]<-e),
                         high=int(d[z]>e),meanpass=int(abs(d[z])<=e),
                         joint=int(mass[z]>=c and abs(d[z])<=e),full=int(count==n),
                         budget=bars[z]/sd,clip=int(method in ("bootstrap","common","anchor") and bars[z]==0),
                         v=v/sd,floor_on=int(method=="bootstrap" and floor),neg_rad=int(method=="anchor" and neg),
                         infroots=infroots if method=="bootstrap" else 0,bad=int(bad),
                         original_bad=int(not s.balanced(fits[z],e))))
    assert rows[2]["width"]>=rows[1]["width"]
    return rows

def jobs():
    for n,r in [(500,1000),(5000,500)]:
        for key in ("normal","t3","LN","contact"):
            yield key,n,r,False
    yield "LN",100,2000,False
    for key in MIX:
        yield key,500,2000,False
        yield key,500,1000,True

def run(job):
    key,n,R,none = job
    c = .5 if key=="contact" else .9
    k = design(n,c)[0]
    stream = "given_none" if none else "iid"
    data = []
    h = sha256()
    for i in range(R):
        x,seed,num = draw(key,n,i,none)
        h.update(x.astype("<f8").tobytes())
        s = Scan(x,k)
        if key=="LN":
            mirror = Scan(-x,k)
        for label,e in budgets(key,n):
            base = dict(n=n,c=c,k=k,scenario=label,e=e,stream=stream,rep=i,contaminants=num)
            out = evaluate(s,key,c,e,seed,i==0)
            data.extend(dict(**base,law=key,**r) for r in out)
            if key=="LN":
                rev = evaluate(mirror,"mirror",c,e,seed,i==0)
                for a,b in zip(out,rev):
                    assert (a['lower'],a['upper'])==(-b['upper'],-b['lower'])
                    assert a['joint']==b['joint'] and a['low']==b['high'] and a['high']==b['low']
                    assert abs(a['D']+b['D'])<1e-10
                data.extend(dict(**base,law="mirror",**r) for r in rev)
    assert len(data)==R*len(METHODS)*len(budgets(key,n))*(1+(key=="LN"))
    return pd.DataFrame(data),dict(law=key,n=n,stream=stream,reps=R,sha256=h.hexdigest())

def summary(f):
    group = ['law','n','c','k','scenario','e','stream']
    tab = []
    for spec,x in f.groupby(group):
        common = x[x.method=="common"].set_index("rep")
        raw = x[x.method=="raw"].set_index("rep")
        for method,y in x.groupby("method"):
            y = y.set_index("rep")
            assert y.index.is_unique and y.index.equals(common.index)
            dw = y.width-common.width
            d = y.joint-common.joint
            N = len(y)
            j = int(y.joint.sum())
            r = dict(zip(group,spec))
            r.update(method=method,attempts=N,returns=N,errors=0,full_line=0,
                     **{a:int(y[a].sum()) for a in ('full','clip','floor_on','neg_rad','infroots',
                                                     'bad','original_bad','mass','meanpass','low','high')},
                     joint=j,rate=j/N,lo=beta.ppf(.025,j,N+1-j) if j else 0.,
                     hi=beta.ppf(.975,j+1,N-j) if j<N else 1.,
                     mean_width=y.width.mean(),median=y.width.median(),q90=y.width.quantile(.90),
                     q99=y.width.quantile(.99),absD=y.D.abs().mean(),abs_emp=y.emp.abs().mean(),
                     gains=int((d>0).sum()),losses=int((d<0).sum()),diff=d.mean(),
                     se=d.sem() if N>1 else np.nan,dw=dw.mean(),se_dw=dw.sem() if N>1 else np.nan,
                     vs_raw=(y.joint-raw.joint).mean(),dw_raw=(y.width-raw.width).mean())
            tab.append(r)
    return pd.DataFrame(tab)

def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--jobs",type=int,choices=[1,2],default=2)
    a.add_argument("--out",type=Path,default=D)
    a.add_argument("--keep",type=Path)
    args = a.parse_args()
    jobs0 = list(jobs())
    rows,hashes = [],[]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for x,h in pool.map(run,jobs0):
            print(h['law'],h['n'],h['stream'],len(x),'fits checked',flush=True)
            rows.append(x)
            hashes.append(h)
    f = pd.concat(rows,ignore_index=True)
    args.out.mkdir(exist_ok=True,parents=True)
    if args.keep:
        args.keep.mkdir(exist_ok=True,parents=True)
        f.to_csv(args.keep/'observations.csv.gz',index=False,float_format='%.17g')
    main = summary(f)
    rare = f[f.law.isin(MIX)&f.stream.eq("iid")].copy()
    rare["stream"] = np.where(rare.contaminants.eq(0),"observed_none","observed_any")
    sub = summary(rare)
    for df,name in [(main,'cells'),(sub,'conditions'),(pd.DataFrame(hashes),'hashes')]:
        df.to_csv(args.out/(name+'.csv'),index=False,float_format='%.10g')
    print(len(f),'total fits and',len(main),'method rows')

if __name__=="__main__":
    main()
