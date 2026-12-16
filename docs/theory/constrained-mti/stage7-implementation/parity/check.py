"""Exact small-sample feasibility and independent R/GMP replay on stream 709."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import inf, nextafter, sqrt
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent/'study'), str(ROOT/'stage3/pilot')]
from model import Scan, DISTS, required
import core


def all_slices(x, k):
    """Every integral start and every open unit cell of fractional starts."""
    n = len(x)
    mean = sum(x)/n
    shift = [sum(x[j:j+k])/k-mean for j in range(n-k+1)]

    def winner(b):
        hulls = [(j,j+k-1) for j,d in enumerate(shift) if abs(d)<=b]
        # Interior piece spans the open interval of the two adjacent shifts.
        hulls += [(j,j+k) for j,(a,d) in enumerate(zip(shift,shift[1:]))
                  if a<b and d>-b]
        return min(hulls, key=lambda ij: (x[ij[1]]-x[ij[0]],ij[0]))

    knots = sorted({Q(0), *map(abs,shift)})
    expected = []
    for b in knots:
        ij = winner(b)
        if not expected or expected[-1][1]!=ij:
            expected.append((b,ij))
    return knots, winner, expected


def neighbors(q):
    """Exact q, nearest binary64 rounding, and floats on both sides of that rounding."""
    y = float(q)
    return {q, Q(nextafter(y,0.)), Q(y), Q(nextafter(y,inf))}


def exact_scores(a, b, triangular, scale, location):
    # x is the transformed Y, with Y in [0,8] uniform or density y/32.
    l,h = sorted(((a-location)/scale,(b-location)/scale))
    assert 0<=l<h<=8
    if triangular:
        p = (h*h-l*l)/64
        d = (h**3-l**3)/(96*p)-Q(16,3)
    else:
        p = (h-l)/8
        d = (h+l)/2-4
    return p, d*scale


def small_case(original,k,ct,scale=Q(1),location=Q(0)):
    x = sorted(Q(v)*scale+location for v in original)
    s = Scan(np.array(x,dtype=float),k)
    assert list(map(Q,s.x))==x
    knots,winner,reference = all_slices(x,k)
    path = list(core.profile(s))
    assert reference==path
    ct['paths']+=1
    ct['knots']+=len(knots)
    ct['fractional']+=int(path[0][1][1]-path[0][1][0]==k)
    for q in knots:
        for budget in neighbors(q):
            target = winner(budget)
            assert target==next(ij for a,ij in reversed(path) if a<=budget)
            if budget==Q(float(budget)):
                assert target==s.select(float(budget))
                ct['fits']+=1

    thresholds = []
    for triangle in (False, True):
        def scores(pair):
            i,j=pair
            return exact_scores(x[i],x[j],triangle,scale,location)

        p,d = zip(*(scores(ij) for _,ij in path))
        for c in [Q(1,2),Q(9,10)]:
            B = core.critical(path,p,d,c=c)
            assert B==inf or isinstance(B,Q)
            thresholds.append(B)
            ct['thresholds']+=1
            ct['infinite']+=int(B==inf)
            ct['zero']+=int(B==0)
            # Use the original combinatorial fit at each possible fitting
            # budget, including knots that fail to improve the incumbent.
            tests = set(knots)|{abs(v) for v in d}|{Q(2,7)*abs(scale)}
            if B!=inf:
                tests.update(neighbors(B))
            passed = False
            for e in sorted(tests):
                direct = False
                for b in [*knots,e]:
                    if b>e:
                        continue
                    mass,delta = scores(winner(b))
                    if mass>=c and abs(delta)<=e:
                        direct=True
                        break
                assert direct==(B<=e)
                assert not passed or direct
                passed=direct
                ct['tests']+=1
    return s,path,thresholds,scale,location


def exhaustive(ct):
    # All subsets of the nine-point integer grid, all admissible test counts.
    for n in range(3,10):
        for x in combinations(range(9),n):
            for k in range(2,n):
                result=small_case(x,k,ct)
                if ct['paths']%17==0:
                    yield result
    original = (0,1,4,5)
    pos = small_case(original,3,ct)
    neg = small_case(original,3,ct,Q(-1))
    assert pos[2][0]==Q(3,2) and neg[2][0]==Q(1)
    yield pos
    yield neg
    for x,k in [((0,1,2,6,8),3), ((0,1,3,4,5,8),4), ((0,2,4,6,8),2)]:
        ref=small_case(x,k,ct)
        yield ref
        for a,b in [(2**700,0),(Q(1,2**700),0),(Q(1,2**1070),0),
                    (1,2**50),(2,-14)]:
            transformed=small_case(x,k,ct,Q(a),Q(b))
            assert [(q*a,ij) for q,ij in ref[1]]==transformed[1]
            assert [inf if v==inf else v*a for v in ref[2]]==transformed[2]
            yield transformed
    assert all(ct[key]>0 for key in ['zero','infinite','fractional'])


def cutoff():
    # Evaluate in units where h = fitted allowance and r = scientific allowance.
    from scipy.special import ndtr
    threshold=core.R0
    def h(r):
        return core.adjusted(r,100,10.)
    assert h(0.)==h(nextafter(threshold,0.))==h(threshold)==0.
    assert 0<=h(nextafter(threshold,inf))<1e-6
    for r in [threshold+dt for dt in (1.e-10,1.e-8,1.e-6,.25,1.,100.)]:
        val=h(r)
        assert 0<val<=r
        assert abs(ndtr(r+val)+ndtr(r-val)-1-core.P0)<1.e-12
        if r-threshold<1.e-5:
            # A second-order Taylor expansion at (r0,0) gives this square-root law.
            assert abs(val/sqrt(2*(r-threshold)/threshold)-1)<1.e-4
    s=Scan(np.array([0.,1.,4.,5.]),3)
    assert set(core.budgets(s,0.).values())=={0.}
    assert set(core.budgets(s,.01).values())<={0.,.01}
    for e in (inf,np.nan,-1.):
        try:
            core.budgets(s,e)
        except ValueError:
            pass
        else:
            raise AssertionError(e)


def invalid():
    for x,k in [([1,2,3],0),([1,2,3],1),([1,2,3],3),([1,2,3],4),
                ([1,1,2],2),([1,2,np.nan],2),([1,2,inf],2)]:
        try:
            Scan(np.asarray(x,dtype=float),k)
        except (AssertionError,ValueError):
            pass
        else:
            raise AssertionError((x,k))


def scientific_cases():
    for h,key in enumerate(['EXP','LN','Matched','stretch','normal'],1):
        for n in [500,5000]:
            k=required(n,'.90')
            g=np.random.default_rng([31071963,709,h,n,0])
            if key=='normal':
                x=g.standard_normal(n)
            elif key=='stretch':
                ln=DISTS['LN']
                y=ln.q(g.random(n))
                x=y+2*np.maximum(0.,y-ln.q(.99))
            else:
                x=DISTS[key].q(g.random(n))
            for factor in (1.,-1.,2.**250,2.**-250):
                s=Scan(factor*x,k)
                path=list(core.profile(s))
                ranks=np.array([ij for _,ij in path])
                ends=np.sort(s.x[ranks]/factor,axis=1)
                prob,moment=core.score(key,ends.ravel())
                mass=np.diff(prob.reshape(-1,2),axis=1).ravel()
                disp=factor*np.diff(moment.reshape(-1,2),axis=1).ravel()/mass
                B=core.critical(path,mass,disp)
                if factor==1.:
                    ref=path,B
                else:
                    assert [(a*Q(abs(factor)),(i,j) if factor>0 else (n-1-j,n-1-i))
                            for a,(i,j) in ref[0]]==path
                    np.testing.assert_allclose(float(B)/abs(factor),float(ref[1]),
                                               rtol=1e-12,atol=1e-13)
                fits=[]
                for e0 in (1.e-6,.1,.5,2.):
                    e=e0*abs(factor)
                    budgets=core.budgets(s,e)
                    for label in ('zero','two','plugin'):
                        b=budgets[label]
                        assert 0<=b<=e
                        pair=s.select(b)
                        assert pair==next(ij for a,ij in reversed(path) if a<=b)
                        z=next(i for i,(_,ij) in enumerate(path) if ij==pair)
                        if mass[z]>=.9 and abs(disp[z])<=e:
                            assert B<=e
                        fits.append([e,b,*pair])
                yield h,s,path,factor,mass,disp,B,fits


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions for these checks')
    invalid()
    cutoff()
    ct=Counter()
    with tempfile.TemporaryDirectory() as tmp:
        data=Path(tmp)/'cases.bin'
        with data.open('wb') as f:
            def write(v):
                np.asarray(v,dtype='<f8').tofile(f)

            def rational(v):
                rep=str(v).encode('ascii')
                write([len(rep)])
                f.write(rep)

            def sample(s,path):
                write([s.n,s.k,len(path)])
                write(s.x)
                for q,(i,j) in path:
                    write([i,j])
                    rational(q)

            for s,path,values,a,b in exhaustive(ct):
                write([1])
                sample(s,path)
                rational(a)
                rational(b)
                for v in values:
                    rational(v)
            write([0])
            for key,s,path,scale,p,d,B,fits in scientific_cases():
                write([key])
                sample(s,path)
                write([scale,float(B),DISTS['Matched'].h])
                write(np.column_stack([p,d]))
                write(fits)
            write([0])
        print('Exhaustive and edge cases:',dict(ct),flush=True)
        subprocess.run(['Rscript','--vanilla','check.R',str(data)],cwd=HERE,check=True)


if __name__=='__main__':
    run()
