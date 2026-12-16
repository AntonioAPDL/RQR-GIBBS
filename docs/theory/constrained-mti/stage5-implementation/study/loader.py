"""Versioned, restartable paired sampling. No cached draws in the repository."""
import hashlib, sys, os, json, tempfile, time, resource, platform
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy
from menu import HERE, NAMES, Scan, make, path, code
from main import DISTS,required

SIZES={501:1000,502:10000,503:5000,504:20000}
LAWS=['LN','Matched']
sha=lambda b: hashlib.sha256(b).hexdigest()
def signature():
    base=HERE.parents[1]
    files=[HERE/'loader.py',HERE/'menu.py',base/'stage3/pilot/model.py',base/'stage2/diagnostic.py',
           *[base/'stage4-implementation/study'/q for q in ('main.py','kernel.py','kernel.cpp')]]
    return sha(b''.join(x.read_bytes() for x in files)+str((platform.python_version(),np.__version__,scipy.__version__)).encode())
def draw(stream,h,i):
    n,k=500,467
    key=[31071963,stream,h,n,i]
    law=DISTS[LAWS[h-1]]
    e=.1*law.sd
    x=law.q(np.random.default_rng(key).random(n))
    seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
    u=np.random.default_rng(key+[2]).random()
    s=Scan(x,k)
    actions,b,f=make(s,e,seed)
    full=path(s,0.,e)
    guard=path(s,b['lower'],b['common'])
    lookup={ij:j for j,ij in enumerate(full)}
    restricted=[lookup[z] for z in guard]
    a=np.array([lookup[actions[t]] for t in NAMES])
    assert set(a[:12])<=set(restricted)
    ix,iy=np.asarray(full).T
    l,r=s.x[ix],s.x[iy]
    p=law.cdf(r)-law.cdf(l)
    d=(law.m(r)-law.m(l))/p-law.mu
    w=(r-l)/law.sd
    ok=(p>=.90)&(abs(d)<=e)
    assert (iy-ix+1>=k).all() and not np.any(np.diff(w)>0)
    assert np.isfinite(d).all() and np.min(w)>0
    def summary(ids):
        return [np.min(w[ids]),np.min(w[ids][ok[ids]],initial=np.inf),len(set(ids))]
    oracle=np.array([summary(j) for j in [list(range(len(full))),restricted,a[:5],a[:12],a[[0,12,13,14]]]])
    return dict(F=f,J=ok[a].astype(float),W=w[a],P=(p[a]>=.90),D=d[a]/law.sd,
                B=np.array(list(b.values()))/law.sd,
                V=np.array([not s.balanced(actions[t],b[t]) for t in NAMES]),
                I=np.array(list(actions.values())),U=u,O=oracle,H=sha(x.tobytes()))

def digest(d):
    return sha(b''.join(str(k).encode()+np.asarray(v).tobytes() for k,v in sorted(d.items())))
def piece(args):
    cache,stream,h,start,count,sig=args
    p=cache/f'{stream}-{h}-{start}-{count}.npz'
    if p.exists() and p.with_suffix('.sha').exists() and sha(p.read_bytes())==p.with_suffix('.sha').read_text():
        return
    rows=[]
    for i in range(start,start+count):
        try: rows.append(draw(stream,h,i))
        except Exception as exc: raise RuntimeError(f'FAILED key {stream,h,i}') from exc
    tmp=p.with_suffix('.part.npz')
    np.savez(tmp,**{k:np.array([r[k] for r in rows]) for k in rows[0]},sig=sig)
    os.replace(tmp,p)
    p.with_suffix('.sha').write_text(sha(p.read_bytes()))
def generate(cache,stream,jobs,test=False):
    cache.mkdir(parents=True,exist_ok=True)
    sig=signature()
    cfg=cache/'version'
    if cfg.exists() and cfg.read_text()!=sig: raise RuntimeError('stale cache')
    cfg.write_text(sig)
    count,size=(5,15) if test else (100,SIZES[stream])
    tasks=[(cache,stream,h,i,count,sig) for i in range(0,size,count) for h in (1,2)]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(piece,tasks))
def load(cache,stream,h,test=False):
    cache=Path(cache)
    sig=signature()
    count,size=(5,15) if test else (100,SIZES[stream])
    assert (cache/'version').read_text()==sig
    rows=[]
    for i in range(0,size,count):
        p=cache/f'{stream}-{h}-{i}-{count}.npz'
        assert sha(p.read_bytes())==p.with_suffix('.sha').read_text()
        with np.load(p,allow_pickle=False) as f:
            assert str(f['sig'])==sig
            rows.append({k:f[k] for k in f if k!='sig'})
    d={k:np.concatenate([r[k] for r in rows]) for k in rows[0]}
    assert len(np.unique(d['H']))==size
    return d
def weights(x,policy):
    rows=policy['rows']
    mat=np.array([[rows[f'{i:03b}'].get(a,0.) for a in NAMES] for i in range(8)])
    assert mat.min()>=0 and np.max(abs(mat.sum(axis=1)-1))<1e-12
    p,c,l=x['F'].T
    return mat[4*(p>policy['price'])+2*c.astype(int)+(l>policy['leverage'])]
def test():
    assert required(500,'.90')==467
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        generate(d,501,1,True)
        rec=lambda p:[digest(load(p,501,h,True)) for h in (1,2)]
        old=rec(d)
        generate(d/'other',501,2,True)
        assert rec(d/'other')==old
        z=list(d.glob('*.npz'))
        z[0].unlink()
        z[1].write_bytes(b'bad')
        z[2].with_suffix('.part.npz').write_bytes(b'interrupted')
        generate(d,501,2,True)
        assert rec(d)==old
        (d/'version').write_text('stale')
        try: generate(d,501,1,True)
        except RuntimeError: pass
        else: raise AssertionError('stale manifest')
    print('Serial, parallel and recovery passed')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    if sys.argv[1]=='test': test()
    else:
        cache=Path(sys.argv[2])
        stream=int(sys.argv[1])
        if stream==504 and not (HERE/'locked.json').exists(): raise RuntimeError('lock first')
        t=time.monotonic()
        generate(cache,stream,int(sys.argv[3]))
        for h in (1,2):
            x=load(cache,stream,h)
            print(stream,h,digest(x),sha(x['H'].tobytes()))
        print('seconds',time.monotonic()-t,'max child KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
