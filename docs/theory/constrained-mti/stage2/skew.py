"""Directional skewness stress test for a fixed, known absolute allowance."""
from pathlib import Path
import numpy as np
import pandas as pd
from diagnostic import Blocks, Law, T, brentq
from scan_check import required

def run():
    rows = []
    for n in (500, 2000, 5000):
        k = required(n, ".9")
        ln = Law(1.25)
        shape = brentq(lambda h: Law(h, 3.5).skew-ln.skew, 1.25, 2)
        for label, dist in [('LN', ln), ('Matched', Law(shape, 3.5)),
                            ('EXP', Law()), ('Light', Law(.65))]:
            seed = 577631 + n
            rng = np.random.default_rng(seed)
            tables = []
            for _ in range(80):
                x = dist.q(np.sort(rng.random((100, n)), axis=1))
                assert np.all(np.diff(x)>0)
                b = Blocks(x,k)
                a,u,d,_,_ = b.fit(dist.e)
                j = (x>=a[:,None]) & (x<=u[:,None])
                yc = x-b.center[:,None]
                score = j*(yc-d[:,None])/j.mean(1,keepdims=True)-yc
                oriented = score * np.where(d>0,-1.,1.)[:,None]
                oriented -= oriented.mean(1,keepdims=True)
                v = oriented.std(1)
                skew = (oriented**3).mean(1)/v**3
                bump = np.maximum(0.,-skew)*(2*T[0]**2+1)/(6*np.sqrt(n))
                methods = {'common':0.,'skew':bump}
                base = None
                for method,extra in methods.items():
                    raw = dist.e-(T[0]+extra)*v/np.sqrt(n)
                    l,h,_,_,_ = b.fit(np.maximum(0,raw))
                    mass = dist.cdf(h)-dist.cdf(l)
                    delta = (dist.m(h)-dist.m(l))/mass-dist.mu
                    ok = (mass>=.9) & (abs(delta)<=dist.e)
                    w = (h-l)/dist.sd
                    if base is None:
                        base = (ok,w)
                    assert np.all(w>=base[1]-1.e-10)
                    tables.append(pd.DataFrame(dict(method=method,ok=ok,width=w,
                        mass=mass>=.9,meanpass=abs(delta)<=dist.e,clip=raw<=0,
                        mult=T[0]+extra,change=ok.astype(float)-base[0],cost=w-base[1])))
            for method,data in pd.concat(tables).groupby('method'):
                rows.append(dict(n=n,law=label,k=k,seed=seed,reps=len(data),method=method,
                    **data.drop(columns='method').mean().to_dict(),
                    paired_se=data.change.sem(),cost_se=data.cost.sem(),
                    width_med=data.width.median(),width_p95=data.width.quantile(.95)))
    out = pd.DataFrame(rows)
    out.to_csv(Path(__file__).with_suffix(".csv"),index=False,float_format="%.9g")
    print(out.round(4).to_string(index=False))

if __name__ == "__main__":
    run()
