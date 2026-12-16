"""Development pilot. Run python pilot/run.py --cache /path/to/scratch --jobs 2 from stage3."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
import platform
import time

import numpy as np
import pandas as pd
import scipy
from scipy.stats import beta
from model import (C,D,DISTS,FOCUS,METHODS,ORACLE,Scan,T0,contact,draw,evaluate,
                   fits,old,replay,required)

REPS = 2000
CHUNK = 100
N = (500,5000)

def key_hash():
    sources = [Path(__file__),D/'model.py',Path(old.__file__),Path(contact.__file__),
               D.parents[1]/'stage2/scan_check.py',D.parents[1]/'stage1/scan_limit.py',
               D.parents[1]/'revision/fractional.py',D.parents[1]/'revision/laws.py']
    h = sha256(str((platform.python_version(), np.__version__, pd.__version__, scipy.__version__)).encode())
    for path in sources:
        h.update(path.read_bytes())
    return h.hexdigest()

@lru_cache(None)
def count(n):
    return required(n,".90")

def generate(key,n,start):
    law = DISTS[key]
    k = count(n)
    rows = []
    for i in range(start,start+CHUNK):
        x,u = draw(key,n,i)
        s = Scan(x,k)
        f = fits(s,law.e,C,T0,ORACLE[key])
        z = evaluate(law,s,f,np.sort(u),check=i%250==0)
        if key=="LN" and i<32:
            mirror = Scan(-x,k)
            rev = fits(mirror,law.e,C,T0,ORACLE[key])
            for method,((a,b),*_) in f.items():
                assert rev[method][0]==(n-1-b,n-1-a)
                assert mirror.shift(rev[method][0])==-s.shift((a,b))
        if i<32:
            bands = [0,.05,.10,.20,.30]
            choices = [s.select(e*law.sd) for e in bands]+[f["scan"][0]]
            assert all(s.balanced(h,e*law.sd) or h[1]-h[0]+1>k for h,e in zip(choices,bands))
            assert (np.diff([float(s.x[b]-s.x[a]) for a,b in choices])<=0.).all()
        for values in z:
            rows.append(dict(rep=i,**values))
    return pd.DataFrame(rows).to_csv(index=False,float_format="%.17g").encode()

def worker(job):
    key,n,start,cache = job
    path = cache/f"{key}_{n}_{start}.csv"
    index = path.with_suffix(".sha")
    if not (index.exists() and path.exists() and index.read_text()==sha256(path.read_bytes()).hexdigest()):
        begin = time.perf_counter()
        b = generate(key,n,start)
        elapsed = time.perf_counter()-begin
        for dest,data in ((path,b),(index,sha256(b).hexdigest().encode())):
            tmp = dest.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_bytes(data)
            tmp.replace(dest)
    else:
        elapsed = 0.
    return key,n,start,path,index.read_text(),elapsed

def ci(x):
    n,h = len(x),int(x.sum())
    return (beta.ppf(.025,h,n-h+1) if h else 0.,
            beta.ppf(.975,h+1,n-h) if h<n else 1.)

def summarize(key,n,parts):
    entries = sorted(parts)
    df = pd.concat([pd.read_csv(p[3],float_precision='round_trip') for p in entries])
    assert len(df)==REPS*len(METHODS)
    assert not df.duplicated(['rep','method']).any() and set(df.rep)==set(range(REPS))
    assert set(df.method)==set(METHODS)
    assert np.all(df['count']>=count(n)) and np.all(df.joint==(df.mass & df.meanpass))
    assert not df.isna().any().any()
    base = df[df.method=='common_A'].set_index("rep")
    out=[]
    for method in METHODS:
        v = df[df.method==method].set_index("rep")
        assert list(v.index)==list(range(REPS))
        dj = v.joint.astype(int)-base.joint.astype(int)
        dw = v.width-base.width
        row = dict(law=key,n=n,k=count(n),method=method,attempted=REPS,
                   returned=len(v),errors=0,full_line=0,full_range=v.full.sum(),
                   fractional=v.fractional.sum(),clipped=v['clip'].sum(),
                   adjusted_miss=v.observed_miss.sum(),empirical_miss=v.original_miss.sum())
        for field in ("mass","meanpass","joint"):
            row[field] = v[field].mean()
            row[field+"_lo"],row[field+"_hi"] = ci(v[field])
        row.update(low=v.low.sum(),high=v.high.sum(),width=v.width.mean(),
                   median=v.width.median(),q95=v.width.quantile(.95),q99=v.width.quantile(.99),
                   width_se=v.width.sem(),left=v.left.mean(),right=v.right.mean(),
                   abs_shift=v.D.abs().mean(),abs_empirical=v.empirical.abs().mean(),
                   abs_tilt=v.tilt.abs().mean(),count=v['count'].mean(),
                   gain=(dj>0).sum(),loss=(dj<0).sum(),d_joint=dj.mean(),se_joint=dj.sem(),
                   d_width=dw.mean(),se_width=dw.sem(),
                   influence=v.influence.mean() if v.influence.max()>0 else None,
                   effective=v.budget.mean() if method!='scan' else None)
        out.append(row)
    return out

def contact_stress():
    rows = []
    for n in (500,5000):
        k = required(n,".5")
        t = old.calibration(.5,0.)[3]
        for rep in range(32):
            x,u = draw('Contact',n,rep)
            s = Scan(x,k)
            u = np.sort(u)
            for gap in (0.,.3*n**(-.25),.1):
                e = contact.mu-gap
                for method,((i,j),b,*_) in fits(s,e,.5,t,contact.sd).items():
                    p = u[j]-u[i]
                    d = (contact.primitive(u[j])-contact.primitive(u[i]))/p-contact.mu
                    rows.append(dict(n=n,k=k,gap=gap,method=method,mass=p>=.5,meanpass=abs(d)<=e,
                                     joint=p>=.5 and abs(d)<=e,width=(s.x[j]-s.x[i])/contact.sd))
    return pd.DataFrame(rows).groupby(['n','k','gap','method']).mean().reset_index()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--jobs",type=int,default=1)
    parser.add_argument("--out",type=Path,default=D)
    parser.add_argument("--restart-check",action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    assert REPS%CHUNK==0
    cache = args.cache/key_hash()
    cache.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    records = pd.DataFrame(replay())
    records.to_csv(args.out/'replay.csv',index=False)
    print(records.drop(columns="sha256").to_string(index=False),flush=True)
    contact_stress().to_csv(args.out/'contact.csv',float_format="%.10g",index=False)
    jobs = [(key,n,start,cache) for key in FOCUS for n in N for start in range(0,REPS,CHUNK)]
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(worker,jobs))
    print(f"{sum(r[-1]>0 for r in results)}/{len(jobs)} chunks computed in "
          f"{time.perf_counter()-t0:.2f} wall seconds, {args.jobs} workers",flush=True)
    rows,hashes = [],[]
    for key in FOCUS:
        for n in N:
            parts = [r for r in results if r[0]==key and r[1]==n]
            rows.extend(summarize(key,n,parts))
            elapsed = sum(r[-1] for r in parts)
            hashes.append(dict(law=key,n=n,rows=len(parts)*CHUNK*len(METHODS),
                               sha256=sha256(''.join(r[4] for r in parts).encode()).hexdigest()))
            print(key,n,round(elapsed,3),"worker seconds")
    if args.restart_check:
        for j in (0,len(jobs)-1):
            expected = results[j][4]
            check = jobs[j][:-1]+(cache/'resume',)
            check[-1].mkdir(exist_ok=True)
            r = worker(check)
            assert r[4]==expected
            assert worker(check)[-1]==0
            r[3].write_bytes(b'truncated')
            repaired = worker(check)
            assert repaired[4]==expected and repaired[-1]>0
        print('Serial replay, cache reuse and corruption recovery passed')
    df = pd.DataFrame(rows)
    df.to_csv(args.out/'focused.csv',index=False,float_format="%.10g")
    pd.DataFrame(hashes).to_csv(args.out/'records.csv',index=False)
    print(df.query("method=='common_A'")[['law','n','mass','meanpass','joint','low','high','width']])

if __name__=='__main__':
    main()
