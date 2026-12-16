"""Paired decomposition of the lower-active Stage 4 experiments.

Run from any path with --stream 411 (screen) or 412 (replication).
Inputs use the same seed keys as the main study. No fitted-score bootstrap
is needed for the common multiplier intervention experiment.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from math import sqrt
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "stage3" / "pilot"))
from model import C, DISTS, FOCUS, LAWS, MASTER, Scan, T0, required

PRIMARY = ("true", "frozen", "fixed", "fit", "atpilot", "known", "independent")
P_SD = sqrt(C*(1-C))
REPS = {411:500, 412:2000}


def population(key):
    law = DISTS[key]
    a, b, v = law.oracle(C)
    u = law.cdf(a)
    assert 0 < u < 1-C and abs(law.cdf(b)-u-C) < 1.e-12
    # Check both conditional moments against quadrature of the quantile.
    m = quad(law.q, u, u+C, epsabs=1e-11, epsrel=1e-11)[0]/C
    s2 = quad(lambda z:(law.q(z)-m)**2, u, u+C, epsabs=1e-11, epsrel=1e-11)[0]/C
    assert abs(m-law.mu+law.e) < 1.e-10*law.sd
    assert abs((law.sd**2+(1/C-2)*s2)-v*v) < 1.e-10*law.sd**2
    if law.h:
        def qprime(x):
            return np.sqrt(2*np.pi)*law.h*x*ndtr(law.t)*np.exp(.5*(np.log(x)/law.h)**2)
    else:
        qprime = np.exp
    slope = qprime(b)-qprime(a)
    assert slope > 0
    return dict(law=key, mu=law.mu, sd=law.sd, e=law.e, start=u, lower=a,
                upper=b, width_sd=(b-a)/law.sd, derivative_sd=slope/law.sd,
                scale_sd=v/law.sd, conditional_var=s2, rho=C*law.e/(P_SD*v))


def sample(law, star, k, n, seed, digest):
    y = np.random.default_rng(seed).random(n)
    ref = np.random.default_rng(seed+[2]).random(n)
    digest.update(y.astype("<f8",copy=False).tobytes())
    digest.update(ref.astype("<f8",copy=False).tobytes())
    # The fitting sample enters the selector in raw response units.
    xref = law.q(ref)
    scan = Scan(law.q(y),k)
    y.sort()
    x = scan.x
    a,b,v = star
    mu,sd,e = law.mu,law.sd,law.e
    c0 = sqrt(n)/v
    m = mu-e
    use = (x>=a)&(x<=b)
    jump = use.sum()
    assert 0<jump<n
    jstar = use*(x-m)/C
    psi = jstar-(x-mu)
    z = c0*psi.mean()
    frozen = psi.std()
    xf = x[use]
    xbar = x.mean()
    fixed = (use*(x-xf.mean())/(jump/n)-(x-xbar)).std()
    pilot = scan.select(e)
    i,j = pilot
    inside = np.var(x[i:j+1])
    fitted = scan.influence(pilot)
    assert abs(fitted**2-(x.var()+(n/(j+1-i)-2)*inside))<1e-10*sd**2
    def estimate(var):
        return np.sqrt(max(0.,var+(1/C-2)*inside))
    # The population law evaluated at the random pilot membership completes
    # the crossed interventions for endpoint selection and empirical moments.
    q0 = y[j]-y[i]
    m0 = (law.m(x[j])-law.m(x[i]))/q0
    r0 = (law.m(x[j],2)-law.m(x[i],2))/q0-m0**2
    assert 0<q0<1 and r0>0
    atpilot = np.sqrt(sd**2-(2-1/q0)*r0)
    scales = dict(true=v, frozen=frozen, fixed=fixed, fit=fitted, atpilot=atpilot,
                  known=estimate(sd**2),independent=estimate(np.var(xref)))
    mass0 = (k-jump)/(sqrt(n)*P_SD)
    base = dict(rep=seed[-1], k=k, pilot_lower=x[i], pilot_upper=x[j],
                pilot_shift=scan.shift(pilot)/sd, pilot_count=j-i+1,
                z=z, mass0=mass0, max_rank_power=y[-1]**n)
    rows = []
    for name,scale in scales.items():
        bgt = max(0.,e-T0*scale/sqrt(n))
        pair = scan.select(bgt)
        l,r = pair
        count = r-l+1
        p = y[r]-y[l]
        assert abs(p-(law.cdf(x[r])-law.cdf(x[l]))) < 1e-12
        d = (law.m(x[r])-law.m(x[l]))/p-mu
        closed = scan.shift(pair)
        tilt = closed if count==k else 0.
        width = x[r]-x[l]
        assert count in (k,k+1) and abs(tilt)<=bgt
        assert abs(closed-tilt) <= (count-k)*width/count+1.e-12*sd
        # Scaled lower slack, evaluated in two algebraically independent ways.
        lin = T0*scale/v-z
        clip = c0*(e-bgt)-T0*scale/v
        opt = c0*(bgt+tilt)
        hull = c0*(closed-tilt)
        mh = mu+d
        jm = np.sum(x[l:r+1]-mh)/n
        local = c0*(jstar.mean()-jm/p)
        ratio = c0*jm*(1/p-n/count)
        actual = c0*(e+d)
        resid = actual-lin
        err = abs(resid-clip-opt-hull-local-ratio)
        assert err<1e-10 and abs(local+ratio-(c0*(d-closed)+z))<1e-10
        exact_mass = sqrt(n)*(p-C)/P_SD
        m_count = (count-k)/(sqrt(n)*P_SD)
        m_local = sqrt(n)/P_SD*((jump/n-C)-(count/n-p))
        assert abs(exact_mass-mass0-m_count-m_local)<1.e-10
        low,high = d < -e, d > e
        rows.append(dict(**base, method=name, scale_ratio=scale/v, budget=bgt/sd,
            lower=x[l],upper=x[r],count=count,left=y[l],right=1-y[r],width=width/sd,
            tilt=tilt/sd,closed=closed/sd,displacement=d/sd,lin=lin,clip=clip,opt=opt,
            hull=hull,local=local,ratio=ratio,resid=resid,actual=actual,
            mass_count=m_count,mass_local=m_local,mass_real=exact_mass,err=err,
            mass=p>=C,low=low,high=high,joint=(p>=C and not (low or high))))
    return rows


def transition(cell, factor, frm, to, p, q):
    w = q.astype(int)-p.astype(int)
    gain = (w==1).sum()
    loss = (w==-1).sum()
    assert gain-loss==q.sum()-p.sum()
    return {**cell,"factor":factor,"before":frm,"after":to,
            "success_before":p.sum(),"success_after":q.sum(),
            "gain":gain,"loss":loss,"delta":w.mean(),"se":w.std(ddof=1)/sqrt(len(w))}


def events(d):
    # Intermediate decisions show one ordering of the terms in the exact identity.
    lin = d.lin.to_numpy()
    m = d.mass0.to_numpy()>=0
    path = {"linear":m&(lin>=0)}
    for item in ("clip","opt","hull","local","ratio"):
        lin = lin+d[item].to_numpy()
        path[item] = m&(lin>=0)
    assert np.array_equal(lin>=0,~d.low.to_numpy())
    path["upper"] = path["ratio"]&(~d.high.to_numpy())
    path["full"] = d.joint.to_numpy()
    # A second ordering exchanges mass substitution and displacement changes.
    path["mass_first"] = d.mass.to_numpy()&(d.lin.to_numpy()>=0)
    return path


def summarize(f, cell, digest):
    transitions, residuals, estimates = [], [], []
    path = {}
    for key in PRIMARY:
        d = f.loc[f.method==key].sort_values("rep")
        n = cell["reps"]
        assert np.array_equal(d.rep,np.arange(n))
        path[key] = ev = events(d)
        j = d.joint.sum()
        estimates.append(dict(**cell,method=key,scale_ratio=d.scale_ratio.mean(),
            corr_z=d.z.corr(d.scale_ratio) if key!="true" else np.nan,
            z_q95=d.z.quantile(.95),linear=ev["linear"].mean(),linear_mass=(d.mass0>=0).mean(),
            joint=d.joint.mean(),lo=beta.ppf(.025,j,n-j+1) if j else 0.,
            hi=beta.ppf(.975,j+1,n-j) if j<n else 1.,
            mass=d.mass.mean(),low=d.low.mean(),high=d.high.mean(),width=d.width.mean(),
            clipped=d.budget.eq(0).sum(),fractional=(d["count"]>d.k).sum(),
            nonpositive_scale=d.scale_ratio.eq(0).sum(),identity_error=d.err.max(),inputs=digest))
        if key in ("fit","true"):
            seq = ["linear","clip","opt","hull","local","ratio","upper","full"]
            for frm,to in list(zip(seq[:-1],seq[1:]))+[("linear","mass_first"),("mass_first","full")]:
                transitions.append(transition(cell,key,frm,to,ev[frm],ev[to]))
            for scope,mask in (("all",np.ones(n,dtype=bool)),("boundary",d.lin.abs()<=.25)):
                for term in ["resid","clip","opt","hull","local","ratio","mass_local"]:
                    z = d.loc[mask,term]
                    assert len(z)
                    q = np.quantile(z,[.05,.25,.5,.75,.95])
                    residuals.append(dict(**cell,method=key,scope=scope,term=term,N=len(z),
                           mean=z.mean(),sd=z.std(),q05=q[0],q25=q[1],median=q[2],q75=q[3],q95=q[4]))
        transitions.append(transition(cell,key,"linear","full",ev["linear"],ev["full"]))
    for step in ("linear","full"):
        for a,b in (("true","frozen"),("frozen","fixed"),("fixed","fit"),("true","fit"),
                    ("true","fixed"),("true","atpilot"),("atpilot","fit"),
                    ("fit","known"),("known","independent"),("fit","independent")):
            transitions.append(transition(cell,step,a,b,path[a][step],path[b][step]))
    return estimates,transitions,residuals


def worker(job):
    experiment,key,n,keep = job
    law = DISTS[key]
    k = required(n,".90")
    star = law.oracle(C)
    cell = dict(law=key,n=n,k=k,reps=REPS[experiment])
    digest=sha256()
    rows=[]
    for i in range(cell["reps"]):
        seed = [MASTER,experiment,LAWS[key],n,i]
        try:
            rows.extend(sample(law,star,k,n,seed,digest))
        except Exception as ex:
            raise RuntimeError(f"Failed seed {seed}. Suppress summaries until resolved.") from ex
    f=pd.DataFrame(rows)
    if keep is not None:
        f.to_csv(keep/f"{experiment}_{key}_{n}.csv",index=False,float_format="%.17g")
    return summarize(f,cell,digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stream",type=int,required=True,choices=(411,412))
    parser.add_argument("--jobs",type=int,default=2,choices=(1,2))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--keep",type=Path,help="Optional directory for large replicate files")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without Python optimization.")
    args.out.mkdir(exist_ok=True,parents=True)
    if args.keep is not None:
        args.keep.mkdir(exist_ok=True,parents=True)
    reference=pd.DataFrame(population(k) for k in FOCUS)
    jobs = [(args.stream,k,n,args.keep) for k in FOCUS for n in (500,5000)]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(worker,jobs))
    for index,file in enumerate(("estimates","transitions","errors")):
        tab=pd.DataFrame(x for r in rows for x in r[index])
        tab.to_csv(args.out/f"{file}.csv",index=False,float_format="%.10g")
        if file=="estimates":
            print(tab.pivot(index=["law","n"],columns="method",values="joint"))
            print("Maximum slack discrepancy",tab.identity_error.max())
    reference.to_csv(args.out/"population.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
