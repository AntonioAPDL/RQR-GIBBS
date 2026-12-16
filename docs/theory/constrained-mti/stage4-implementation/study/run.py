"""Matched independent study. See README for protocol. No raw data committed."""
import hashlib, argparse, pickle, json, os, time, tempfile, platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import scipy,pandas as pd
from main import *
D=Path(__file__).resolve().parent
LAWS=list(DISTS)
K={500:467,750:696,1000:924,2500:2289,5000:4555,7500:6817,10000:9078,25000:22623}
sha=lambda b:hashlib.sha256(b).hexdigest()

def pathcheck(s,e,p,M,mu):
    # Include the zero hull and group tied thresholds before recording a change.
    k,n=s.k,s.n
    num,den=float(e).as_integer_ratio()
    bound=num*k*n*s.den//den
    keys=sorted((abs(r),i) for i,r in enumerate(s.res) if abs(r)<=bound)
    def key(z):
        i,j=z
        return s.z[j]-s.z[i],i
    path=[s.select(0.)]
    best=path[0]
    for h,(r,i) in enumerate(keys):
        cand=(i,i+k-1)
        if key(cand)<key(best): best=cand
        if (h+1==len(keys) or keys[h+1][0]!=r) and best!=path[-1]:
            path.append(best)
    assert path[-1]==s.select(e)
    l,u=np.asarray(path).T
    mass=p[u]-p[l]
    ok=(mass>=C)&(abs((M[u]-M[l])/mass-mu)<=e)
    changed=np.diff(ok.astype(int))
    return set(path),dict(points=len(path),any=int(ok.any()),reverse=int(np.any(changed>0)),
        best=(s.x[u]-s.x[l])[ok].min() if ok.any() else np.nan)

def sample(job,i):
    stream,h,n,_,_=job
    label=LAWS[h-1]
    law=DISTS[label]
    key=[31071963,stream,h,n,i]
    seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
    u=np.random.default_rng(key).random(n)
    x=law.q(u)
    s=Scan(x,K[n])
    y=law.q(np.random.default_rng(key+[2]).random(4*n))
    digest=sha(x.tobytes()+y.tobytes())
    p=np.sort(u)
    M=law.m(s.x)
    assert np.max(abs(law.cdf(s.x)-p))<1e-12
    pooled={}
    for tag,m in [('half',n//2),('same',n),('four',4*n)]:
        a=Scan(np.concatenate([x,y[:m]]),K[n+m])
        pooled[tag]=a,m,float(np.var(y[:m]))
    ans=[]
    for budget in ([10,5,20] if stream==412 and i<500 else [10]):
        e=law.sd*(budget/100)
        z={}
        methods=fit(s,e,seed,law.sd**2,z,nested=(i<100 and budget==10))
        if budget==10:
            methods['oracle']=refit(s,e,ORACLE[label])
        methods.update(range=((0,n-1),np.nan,0.,0.),scan=(s.select(),np.nan,0.,0.),
                       upper=refit(s,e,law.sd))
        neg={}
        for name,var in [('low',(.9*law.sd)**2),('high',(1.1*law.sd)**2),
                         ('drift',float(np.var(np.minimum(y[:n],law.q(.99)))))]:
            methods[name],neg[name]=variance_fit(s,e,z['inside'],var)
        neg['anchor']=law.sd**2<(2-1/C)*z['inside']
        neg['empirical']=z['emp']<(2-1/C)*z['inside']
        for tag,(a,m,var) in pooled.items():
            methods['ref_'+tag],neg['ref_'+tag]=variance_fit(s,e,z['inside'],var)
            methods['pool_'+tag]=refit(a,e,a.influence(a.select(e)))
        path,extra=pathcheck(s,e,p,M,law.mu)
        extra['best']/=law.sd
        assert methods['boot'][1]<=methods['common'][1]
        for name,(ij,b,t,v) in methods.items():
            ispool=name.startswith('pool_')
            aux=name.split('_')[-1]
            d=pooled[aux][0] if ispool else s
            a,j=ij
            l,r=d.x[a],d.x[j]
            if ispool:
                P=law.cdf(r)-law.cdf(l)
                shift=(law.m(r)-law.m(l))/P-law.mu
            else:
                P=p[j]-p[a]
                shift=(M[j]-M[a])/P-law.mu
            assert j+1-a>=d.k and np.isfinite([P,shift,l,r]).all()
            if not ispool and name not in ('ordinary','scan','range'):
                assert ij in path
            if name=='ordinary': assert d.balanced(ij,b)
            W=(r-l)/law.sd
            J=int(P>=C and abs(shift)<=e)
            row=dict(rep=i,method=name,n=d.n,k=d.k,extra_n=(pooled[aux][1] if aux in pooled else n if name=='drift' else 0),
                first=a,last=j,width=W,shift=shift/law.sd,p=P,emp=d.shift(ij)/law.sd,
                closed=j+1-a,clip=int(b==0),negative=int(neg.get(name,False)),
                mass=int(P>=C),low=int(shift < -e),high=int(shift>e),joint=J,
                full=int(j+1-a==d.n),violate=int(np.isfinite(b) and not d.balanced(ij,b)),
                left=law.cdf(l) if ispool else p[a],right=1-law.cdf(r) if ispool else 1-p[j],
                mult=t,v=v/law.sd,b=b/law.sd,budget=budget)
            ans.append(row)
        ans.append(dict(rep=i,method='path',budget=budget,**extra,floor=z['floor'],
                        inf_count=z['inf_count'],raw_t=z['raw_t'],digest=digest))
    return ans

def signature():
    paths=[D/f for f in ('main.py','kernel.py','kernel.cpp','build.sh','run.py')]
    prev=D.parents[1]
    paths.extend([prev/'stage3/pilot/model.py',prev/'stage2/diagnostic.py'])
    return sha(b''.join(f.read_bytes() for f in paths)+repr((platform.python_version(),np.__version__,scipy.__version__,pd.__version__)).encode())

def worker(args):
    cache,job,sign=args
    target=cache/('_'.join(map(str,job))+'.pkl')
    hs=target.with_suffix('.sha')
    if target.exists() and hs.exists() and sha(target.read_bytes())==hs.read_text():
        return target,True
    a=[]
    for i in range(job[-2],job[-1]):
        try: a.extend(sample(job,i))
        except Exception as ex:
            raise RuntimeError(f"failed attempt {job=} {i=}, preserve and rerun before release") from ex
    b=pickle.dumps((sign,job,a),protocol=5)
    for f,payload in [(target,b),(hs,sha(b).encode())]:
        tmp=f.with_suffix(f.suffix+'.tmp')
        tmp.write_bytes(payload)
        os.replace(tmp,f)
    return target,False

def run(cache,stream,reps,jobs,width):
    cache.mkdir(exist_ok=True,parents=True)
    sign=signature()
    manifest=cache/'config'
    if manifest.exists() and manifest.read_text()!=sign: raise ValueError('cache version mismatch')
    manifest.write_text(sign)
    plan=[(stream,h,n,i,min(i+width,reps)) for n in (5000,500)
          for i in range(0,reps,width) for h in range(1,5)]
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        count=0
        for j,(f,reuse) in enumerate(pool.map(worker,[(cache,p,sign) for p in plan]),1):
            count+=reuse
            if j%20==0 or j==len(plan): print(j,len(plan),'reused',count,'time',round(time.monotonic()-start,2),flush=True)
    return plan

def validate():
    for n,k in K.items(): assert required(n,'.90')==k
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        run(d,411,2,1,2)
        old={p.name:sha(p.read_bytes()) for p in d.glob('*.pkl')}
        run(d/'parallel',411,2,2,2)
        assert old=={p.name:sha(p.read_bytes()) for p in (d/'parallel').glob('*.pkl')}
        files=list(d.glob('*.pkl'))
        files[0].write_bytes(b'broken')
        files[1].unlink()
        files[2].with_suffix('.tmp').write_bytes(b'partial')
        run(d,411,2,2,2)
        assert old=={p.name:sha(p.read_bytes()) for p in d.glob('*.pkl')}
        (d/'config').write_text('other')
        try: run(d,411,2,1,2)
        except ValueError: pass
        else: raise AssertionError('stale manifest accepted')
        print('Serial, parallel, restart, stale manifest and 8 exact counts passed')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=('test','411','412'))
    ap.add_argument('--jobs',type=int,default=3)
    ap.add_argument('--cache',type=Path)
    a=ap.parse_args()
    if a.mode=='test': validate()
    else:
        stream=int(a.mode)
        run(a.cache,stream,500 if stream==411 else 2000,a.jobs,25)
