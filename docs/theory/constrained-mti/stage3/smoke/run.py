"""Historical smoke tests. Run from stage3 with python smoke/run.py."""
import argparse
from fractions import Fraction
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

import numpy as np
import pandas as pd
import scipy
from scipy.stats import beta
from laws import HERE, REPS, SEED, Law, audit, design, provenance

METHODS = ["scan","raw_A","raw_B","common_A","common_B","plugin_A"]
FIELDS = ["lo","hi","tilt","retained","closed","budget","clip","scale"]
KEY = ["panel","law_id","n","content","k"]


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def verify(row, k, draws, y,exact):
    """Independent prefix arithmetic, exact for finite binary64 input and budget."""
    n = len(y)
    x = sorted(map(float,y))
    assert k>=2 and k<=n
    rationals = [v.as_integer_ratio() for v in x]
    den = max(b for a,b in rationals)
    z = [a*(den//b) for a,b in rationals]
    pref = [0]
    for v in z:
        pref.append(pref[-1]+v)
    cache = {}
    for method, (l,u,t,count,d,budget,clip,sd), raw in zip(METHODS,draws,exact):
        if not np.isfinite(l):
            continue
        a = int(np.searchsorted(x,l))
        b = int(np.searchsorted(x,u))
        assert x[a]==l and x[b]==u and b-a+1==int(count)>=k
        delta = ((pref[b+1]-pref[a])*n-pref[-1]*int(count))/(den*n*int(count))
        assert abs(d-delta)<1e-12 and (abs(t)<=budget+1e-12)
        if method.endswith('_B'):
            assert abs(d)<=budget+1e-12
        key = (raw, method.endswith('_B'))
        if key not in cache:
            if method=="scan":
                start = min(range(n-k+1),key=lambda j:z[j+k-1]-z[j])
                cache[key] = (start,start+k-1)
            else:
                num,bot = Fraction(raw).as_integer_ratio()
                best = crossing = None
                # The ordinary at-least rule is also checked by enumerating larger
                # counts if no feasible whole k-block can be found.
                for m in range(k,n+1):
                    lim = den*m*n*num
                    for j in range(n-m+1):
                        diff = n*(pref[j+m]-pref[j])-m*pref[n]
                        if bot*abs(diff)<=lim:
                            cand = z[j+m-1]-z[j], j, j+m-1
                            if best is None or cand<best:
                                best = cand
                        if diff<0 and m==k:
                            crossing = j
                    if m==k and (best is not None or not method.endswith('_B')):
                        break
                cache[key] = (crossing,crossing+k) if best is None else best[1:]
        assert cache[key]==(a,b), (row,method,cache[key],(a,b),budget)


def prepare(path):
    df = design()
    df['draws'] = REPS
    df['content'] = df.content.map('{:.2f}'.format)
    df['tolerance_confidence'] = df.tolerance_confidence.map('{:.2f}'.format)
    rows,cache, hashes = [],{},[]
    with (path/'samples.bin').open('wb') as f:
        for r in df.itertuples():
            label = r.law_id,r.n
            if label not in cache:
                cache[label] = Law(r.law_id).samples(r.n)
            x = cache[label]
            rows.append(x)
            hashes.append(digest(x))
            x.tofile(f)
    df['input_sha256'] = hashes
    assert len(cache)==len(set(hashes))==48
    df.to_csv(path/'design.csv',index=False)
    return df, rows


def analyze(path,df,rows):
    out = []
    vals = np.fromfile(path/'response.bin',dtype='<f8').reshape(len(df),REPS,len(METHODS),len(FIELDS))
    exact = np.array((path/'budgets.txt').read_text().splitlines()).reshape(len(df),REPS,len(METHODS))
    status = (path/'status.txt').read_text().splitlines()
    assert len(status)==len(df)*REPS*len(METHODS)
    status = np.array(status).reshape(len(df),-1)
    for i,(row,x) in enumerate(zip(df.itertuples(),rows)):
        for j in range(REPS):
            verify((i,j),row.k,vals[i,j],x[j],exact[i,j])
        d = pd.DataFrame(vals[i].reshape(-1,len(FIELDS)),columns=FIELDS)
        d['method'] = np.tile(METHODS,REPS)
        d['rep'] = np.repeat(np.arange(REPS), len(METHODS))
        d['sample_id'] = np.repeat([digest(z) for z in x],len(METHODS))
        d['status'] = status[i]
        d['budget_exact'] = exact[i].reshape(-1)
        d['returned'] = np.isfinite(d.lo)
        for key in KEY:
            d[key] = getattr(row,key)
        d['range'] = d.retained.eq(row.n)
        d['full_line'] = np.isneginf(d.lo) & np.isposinf(d.hi)
        d['tight_violation'] = d.closed.abs()>d.budget+1e-12
        d['original_violation'] = d.closed.abs()>.1
        d['width'] = d.hi-d.lo
        valid = d.returned
        law = Law(row.law_id)
        d.loc[valid,['left','right','p','D']] = np.stack(law.evaluate(
            d.lo[valid].values,d.hi[valid].values),axis=1)
        d['mass'] = d.p>=float(row.content)
        d['mean'] = d.D.abs()<=.1
        d['low'] = d.D<-.1
        d['high'] = d.D>.1
        d['joint'] = d.mass & d['mean']
        if row.n==row.k:
            assert d.range.all() and d.groupby('rep').width.nunique().max()==1
        out.append(d)
    return pd.concat(out,ignore_index=True)


def summary(d):
    rows = []
    low = [0.0]+[beta.ppf(.025,s,REPS-s+1) for s in range(1,REPS+1)]
    for key,g in d.groupby(KEY,sort=False):
        baseline = g[g.method=='common_A'].sort_values('rep')
        for m,v in g.groupby('method',sort=False):
            v = v.sort_values('rep')
            assert len(v)==REPS and np.array_equal(v.sample_id.values,baseline.sample_id.values)
            success = v.joint.sum()
            delta = v.joint.values.astype(int)-baseline.joint.values.astype(int)
            wd = v.width.values-baseline.width.values
            a = dict(zip(KEY,key))
            a.update(method=m,attempts=REPS)
            for z in ['returned','full_line','range','mass','mean','joint','low','high','clip',
                      'tight_violation','original_violation']:
                a[z] = int(v[z].sum())
            a.update(lo95=low[success],hi95=1-low[REPS-success],left_mean=v.left.mean(),
                     right_mean=v.right.mean(),mean_width=v.width.mean(),median_width=v.width.median(),
                     q95_width=v.width.quantile(.95),mean_scale=v.scale.mean(),
                     delta_joint=delta.mean(),se_joint=delta.std(ddof=1)/np.sqrt(REPS),
                     delta_width=wd.mean(),se_width=wd.std(ddof=1)/np.sqrt(REPS))
            rows.append(a)
    return pd.DataFrame(rows)


def run(path,dest):
    start = perf_counter()
    audited = audit()
    df,rows = prepare(path)
    pre = perf_counter()
    subprocess.run(['Rscript','--vanilla','smoke/fit.R',str(path)],check=True,cwd=HERE.parent)
    fits = perf_counter()
    records = analyze(path,df,rows)
    if not records.returned.all():
        print(records.loc[~records.returned,KEY+['method','rep','status']].to_string())
    tab = summary(records)
    temporary = path/'replicates.csv'
    records.to_csv(temporary,index=False,float_format='%.17g')
    dest.mkdir(exist_ok=True,parents=True)
    tab.to_csv(dest/'cells.csv',index=False,float_format='%.8g')
    df.to_csv(dest/'design.csv',index=False)
    audited.to_csv(dest/'law_check.csv',index=False,float_format='%.10g')
    metadata = dict(seed=SEED, versions=[platform.python_version(),np.__version__,
                    pd.__version__,scipy.__version__]+(path/'r-version.txt').read_text().splitlines(),
                    inputs=provenance(),records_sha256=hashlib.sha256(temporary.read_bytes()).hexdigest())
    (dest/'manifest.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print('Scheduling total by design, R seconds')
    print(df.assign(seconds=np.loadtxt(path/'elapsed.txt')).groupby(['n','content']).seconds.sum())
    print('Preparation, fits, analysis including writes, total seconds',
          pre-start,fits-pre,perf_counter()-fits,perf_counter()-start)
    print('All attempts and outcomes by design')
    tab['room'] = np.minimum(tab.n-tab.k,3)
    print(tab.groupby(['panel','room','method'])[
        ['attempts','returned','joint','mass','mean','clip','range']].sum().to_string())
    print('Record hash',metadata['records_sha256'])
    assert records.returned.all()
    expected = np.select([records.method.eq('scan'), records.method.str.startswith('raw') | records.n.eq(records.k)],
                         ['shortest','count only'], default='adjusted')
    assert (records.status == expected).all()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--keep',type=Path,help='Keep binary inputs and replicate results locally')
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir(parents=True,exist_ok=True)
        run(args.keep.resolve(),args.out)
    else:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td),args.out)
