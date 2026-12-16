"""Simulated experiments. No population quantities enter the observable decision."""
from pathlib import Path
import time, resource, hashlib, json, sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy
import platform
from menu6 import HERE, OLD, Scan, make, NAMES, path
from model import DISTS, required

LAWS = ['LN','Matched']
DOMAINS = ['guard','plugin','out','outer','full','rate','old_menu','out_menu']
sha = lambda b: hashlib.sha256(b).hexdigest()
digest = lambda x: sha(b''.join(k.encode()+np.asarray(x[k]).tobytes() for k in sorted(x)))
INDEX = {k:i for i,k in enumerate(NAMES)}


def sample(stream,h,i):
    law = DISTS[LAWS[h-1]]
    key = [31071963,stream,h,500,i]
    x = law.q(np.random.default_rng(key).random(500))
    seed = int(np.random.default_rng(key+[1]).integers(1,2**62))
    u = np.random.default_rng(key+[2]).random()
    return law, x, .10*law.sd, seed, u


def draw(stream,h,i,a):
    law,x,e,seed,u = sample(stream,h,i)
    s = Scan(x,467)
    pairs,b,f,t = make(s,e,seed,a)
    full = path(s,0.,e)
    lookup = {v:j for j,v in enumerate(full)}
    ids = np.array([lookup[pairs[k]] for k in NAMES])
    # Consecutive winners between the exact endpoint solutions, inclusive.
    left = ids[4]
    menus = [np.arange(left,ids[j]+1) for j in [0,15,17,12]]
    menus.extend([np.arange(len(full)),np.arange(left,ids[16]+1),
                  ids[:12],ids[list(range(12))+[15,17]]])
    if i<5:
        for j,hull in zip([0,15,17,12],menus):
            assert [full[z] for z in hull]==path(s,b['lower'],b[NAMES[j]])
    assert all(set(i1)<=set(i2) for i1,i2 in zip(menus[:4],menus[1:5]))
    assert set(menus[6])<=set(menus[0]) and set(menus[7])<=set(menus[2])
    l,r = s.x[np.asarray(full).T]
    mass = law.cdf(r)-law.cdf(l)
    d = ((law.m(r)-law.m(l))/mass-law.mu)/law.sd
    w = (r-l)/law.sd
    assert np.all(np.isfinite(d)) and np.all(np.diff(w)<=0) and w.min()>0
    assert all(j-k+1>=s.k for k,j in full)
    J = (mass>=.90)&(abs(d)<=.10)
    assert np.min(abs(mass-.90))>1e-13 and np.min(abs(abs(d)-.10))>1e-13
    oracle = np.array([[min(w[m]),min(w[m][J[m]],default=np.inf),len(set(m))] for m in menus])
    return dict(F=f,J=J[ids]*1.,W=w[ids],P=mass[ids],D=d[ids],B=np.array(list(b.values()))/law.sd,
                I=np.array(list(pairs.values())),U=u,O=oracle,H=sha(x.tobytes()),
                T=np.array([t['rho'],t['tau'],t['R'],t['v']/law.sd]),
                V=np.array([not s.balanced(pairs[k],b[k]) for k in NAMES]))


def pilot(directory):
    # Only observable R determines a. Repeat the same keys when scoring.
    values = []
    for h in (1,2):
        for i in range(1000):
            _,x,e,seed,_ = sample(601,h,i)
            values.append(make(Scan(x,467),e,seed,0)[3]['R'])
    a = float(np.median(np.sqrt(500)*np.array(values)))
    (directory/'screen.json').write_text(json.dumps(dict(a=a),indent=2)+'\n')
    print("Pooled rate constant",a)


def piece(args):
    cache,stream,h,start,a,tag = args
    file = cache/f'{stream}-{h}-{start}.npz'
    if file.exists() and file.with_suffix('.sha').exists() and sha(file.read_bytes())==file.with_suffix('.sha').read_text():
        with np.load(file) as f:
            if str(f['tag'])==tag: return
    rows = []
    for i in range(start,start+100):
        try: rows.append(draw(stream,h,i,a))
        except Exception as exc: raise RuntimeError(f"failed key {stream,h,i}") from exc
    tmp = file.with_suffix('.part.npz')
    np.savez(tmp,**{k:np.array([r[k] for r in rows]) for k in rows[0]},tag=tag)
    os.replace(tmp,file)
    file.with_suffix('.sha').write_text(sha(file.read_bytes()))


def signature(a):
    files = [HERE/'data6.py', HERE/'menu6.py', OLD/'menu.py', HERE.parents[1]/'stage3/pilot/model.py',
             HERE.parents[1]/'stage2/diagnostic.py',*[HERE.parents[1]/'stage4-implementation/study'/n
                                                    for n in ('main.py','kernel.py','kernel.cpp')]]
    return sha(b''.join(p.read_bytes() for p in files)+str((a,platform.python_version(),np.__version__,scipy.__version__)).encode())


def load(cache,stream,h):
    n,tag = (cache/f'{stream}.config').read_text().split()
    assert tag==signature(json.loads((HERE/'screen.json').read_text())['a'])
    rows = []
    for start in range(0,int(n),100):
        file = cache/f'{stream}-{h}-{start}.npz'
        assert sha(file.read_bytes())==file.with_suffix('.sha').read_text()
        with np.load(file) as z:
            assert str(z['tag'])==tag
            rows.append({k:z[k] for k in z if k!='tag'})
    x = {k:np.concatenate([r[k] for r in rows]) for k in rows[0]}
    assert len(np.unique(x['H']))==int(n)
    return x


if __name__=='__main__':
    if not __debug__: raise ValueError("enable assertions")
    assert required(500,'.90')==467
    if sys.argv[1]=='pilot':
        pilot(Path(sys.argv[2]))
        sys.exit()
    t = time.monotonic()
    stream,n,jobs = map(int,sys.argv[1:4])
    assert n>0 and n%100==0
    if stream==604: assert (HERE/'locked.json').exists()
    cache = Path(sys.argv[4])
    cache.mkdir(parents=True,exist_ok=True)
    a = json.loads((HERE/'screen.json').read_text())['a']
    tag = signature(a)
    (cache/f'{stream}.config').write_text(f'{n} {tag}')
    tasks = [(cache,stream,h,i,a,tag) for i in range(0,n,100) for h in (1,2)]
    with ProcessPoolExecutor(max_workers=jobs) as pool: list(pool.map(piece,tasks))
    for h in (1,2):
        x = load(cache,stream,h)
        print(stream,h,n,digest(x))
    print('elapsed',time.monotonic()-t,'max child KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
