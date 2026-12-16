"""Direct checks of Stage 6 hulls, budget paths and deployment decisions."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent/'study'
sys.path.insert(0, str(STUDY))
from menu6 import Scan, make, trajectory, NAMES, select, code
from model import DISTS, required, studentized_t

assert NAMES == ['common','midC','project','midL','lower'] + [
    f'grid{i}' for i in range(1,8)] + ['raw','boot','zero','plugin','rate','out']


def designs(smoke):
    """All independent keys are software tests, never development samples."""
    for h,law in enumerate(DISTS.values(),1):
        for n in ([500] if smoke else [500,5000]):
            k = required(n,'.90')
            cases = [0] if smoke else list(range(6))
            if not smoke and h==1 and n==500:
                # Selected by cell membership only, never used as trial data.
                cases.extend([1024,1068])
            for i in cases:
                key = [31071963,609,h,n,i]
                x = law.q(np.random.default_rng(key).random(n))
                seed = int(np.random.default_rng(key+[1]).integers(1,2**62))
                u = np.random.default_rng(key+[2]).random()
                e = ((.1,.05,.20,.1,1e-8,2.)[i] if i<6 else .1)*law.sd
                yield x,k,e,seed,u,law

    # Exact equally spaced and asymmetric integer data. Include ties between
    # knot magnitudes and widths, then test the adjacent binary64 values.
    n = 128
    k = required(n,'.90')
    x = np.arange(n,dtype=float)
    for z in (x, x**2):
        s = Scan(z,k)
        for d in sorted(set(abs(r) for r in s.res)-{0}):
            q = float(Fraction(d,n*k*s.den))
            for e in (np.nextafter(q,0.),q,np.nextafter(q,np.inf)):
                yield z,k,e,1733,.125,None


def check(screen,locked,table,smoke):
    scan = Scan((np.arange(1,501)/500.)**2,467)
    small = make(scan,.01,1733,0)
    large = make(scan,.01,1733,40)
    same = make(scan,1e-10,1733,0)
    assert small[1]['rate']==small[1]['plugin']
    assert large[1]['rate']==large[1]['raw']
    assert same[3]['R']==0 and same[1]['out']==same[1]['plugin']
    for invalid in (-1.,np.nan,np.inf):
        try:
            make(scan,.01,1733,invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('Accepted invalid rate constant')
    cfg = {}
    a = 2.5
    if screen:
        a = json.loads(screen.read_text())['a']
    if locked:
        from export import policies, export
        cfg = policies(json.loads(locked.read_text()))
        assert screen and table and cfg
    cases = 0
    seen = set()
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp)/'cases.bin'
        if cfg:
            fresh = Path(tmp)/'export.csv'
            export(cfg,a,fresh)
            assert fresh.read_bytes()==table.read_bytes()
        with data.open('wb') as f:
            def write(x):
                np.asarray(x,dtype='<f8').tofile(f)
            probes = [0., 1.e-14, .01, .3, .7, .9, .98, .999999, 1.-1.e-12]
            write([len(probes)])
            for r in probes:
                write([r,studentized_t(r)])
            for x,k,e,seed,u,law in designs(smoke):
                n = len(x)
                variants = [(1.,0.),(-1.,0.)]
                if law and not smoke:
                    variants.extend([(2.**250,0.),(2.**-250,0.),(2.,4.)])
                for scale,offset in variants:
                    y = scale*x+offset
                    g = abs(scale)*e
                    s = Scan(y,k)
                    pairs,b,feat,d = make(s,g,seed,a)
                    assert 0<=b['lower']<=b['common']<=b['plugin']<=min(b['rate'],b['out'])
                    assert max(b['rate'],b['out'])<=g
                    if scale==1:
                        orig,features = pairs,feat
                    elif law:
                        for name,(i,j) in orig.items():
                            assert pairs[name]==((i,j) if scale>0 else (n-1-j,n-1-i))
                        np.testing.assert_allclose(feat,features,atol=1e-10,rtol=0)
                    write([n,k,g,seed%2**31,seed//2**31,u,a,*feat,
                           d['rho'],d['tau'],d['R'],d['v']])
                    write(y)
                    write([int(law is not None)])
                    if law:
                        write([law.h,law.t,scale,offset,law.sd])
                        # Re-score the entire profile. The pressure on the
                        # empirical budget has no effect on the scientific e.
                        all_fits = list(trajectory(s,0.,g))
                        write([len(all_fits)])
                        for _,(i,j) in all_fits:
                            l,r = sorted((s.x[[i,j]]-offset)/scale)
                            mass = law.cdf(r)-law.cdf(l)
                            shift = scale*((law.m(r)-law.m(l))/mass-law.mu)
                            write([i,j,mass,shift/(abs(scale)*law.sd),
                                   mass>=.9,shift< -g,shift>g])
                    for name in NAMES:
                        write([*pairs[name],b[name]])
                    for lo,hi in [('lower','common'),('lower','plugin'),('lower','out'),
                                  ('lower','raw'),('zero','raw'),('lower','rate')]:
                        path = list(trajectory(s,b[lo],b[hi]))
                        write([b[lo],b[hi],len(path)])
                        for knot,(i,j) in path:
                            assert i<=j and j-i+1>=k
                            rep = str(knot).encode('ascii')
                            write([i,j,len(rep)])
                            f.write(rep)
                    for pol in cfg.values():
                        cell = code(pol,feat)
                        seen.add(cell)
                        choice,budget,l,r = select(y,k,g,seed,a,pol,u)
                        assert budget==b[choice] and (l,r)==tuple(s.x[list(pairs[choice])])
                        write([int(cell,2),NAMES.index(choice),l,r,
                               *[pol['rows'][cell].get(name,0.) for name in NAMES]])
                    cases += 1
        subprocess.run(['Rscript','--vanilla','check.R',str(data),str(cases),
                        str(table) if cfg else '',*cfg.keys()],cwd=HERE,check=True)
    if cfg:
        if not smoke:
            assert len(seen)==8
        print('Observed cells:',','.join(sorted(seen)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser()
    p.add_argument('--smoke',action='store_true')
    p.add_argument('--screen',type=Path)
    p.add_argument('--deploy',action='store_true')
    p.add_argument('--lock',type=Path,default=STUDY/'locked.json')
    p.add_argument('--table',type=Path,default=HERE/'policies.csv')
    args = p.parse_args()
    screen = args.screen or (STUDY/'screen.json' if args.deploy else None)
    check(screen,args.lock if args.deploy else None,args.table.resolve(),args.smoke)
