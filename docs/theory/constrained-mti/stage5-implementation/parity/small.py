"""Exhaust the fractional start cells, using rational arithmetic throughout."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, combinations
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'study'))
from menu import Scan,trajectory
import numpy as np


def cells(x,k):
    """Each open cell (j,j+1) has one positive-support hull.
    Intersect an affine displacement range with a band, excluding both
    endpoints unless the cell is flat. Singleton integer starts are explicit.
    """
    n=len(x)
    d=[Q(sum(x[a:a+k]),k)-Q(sum(x),n) for a in range(n-k+1)]
    def pick(b):
        possible=[]
        for a,t in enumerate(d):
            if -b<=t<=b:
                possible.append((x[a+k-1]-x[a],x[a]))
            if a<n-k and ((t==d[a+1] and abs(t)<=b)
                          or (t<b and d[a+1]>-b)):
                possible.append((x[a+k]-x[a],x[a]))
        length,l=min(possible)
        h=l+length
        return (l,h,sum(l<=v<=h for v in x))
    return set(map(abs,d))|{Q(0)},pick


def run():
    if not __debug__: raise RuntimeError('Need assertions')
    cases=checks=pychecks=ties=paths=0
    with TemporaryDirectory() as tmp:
        file=Path(tmp)/'small.tsv'
        with file.open('w') as out:
            for n in range(3,8):
                samples=set(combinations_with_replacement(range(4),n))
                samples.update(combinations(range(8),n))
                samples.update(tuple(-v for v in x[::-1]) for x in list(samples))
                for x in sorted(samples):
                    distinct=len(set(x))==n
                    for k in range(2,n+1):
                        cuts,pick=cells(x,k)
                        cases+=1
                        ties+=int(not distinct)
                        bset=set(cuts)
                        for b in cuts:
                            if b:
                                bset.update(Q(math.nextafter(float(b),side))
                                            for side in (0,math.inf))
                        s=Scan(np.asarray(x,float),k) if distinct and k<n else None
                        if s:
                            # A band start can be a knot, or one binary64 step either side.
                            # Enumerate the continuous cells by their rational transition values.
                            r=sorted(set(map(float,bset)))
                            for lo in r:
                                for hi in set([lo,r[-1],r[(r.index(lo)+len(r))//2]]):
                                    curve=list(trajectory(s,lo,hi))
                                    truth=[]
                                    for a in [Q(lo)]+[b for b in sorted(cuts) if lo<b<=hi]:
                                        l,h,m=pick(a)
                                        ij=(x.index(l),x.index(h))
                                        if not truth or truth[-1][1]!=ij: truth.append((a,ij))
                                    assert curve==truth,(x,k,lo,hi,curve,truth)
                                    paths+=1
                        for b in sorted(bset):
                            l,h,m=pick(b)
                            if s:
                                i,j=s.select(float(b))
                                assert (x[i],x[j],j-i+1)==pick(Q(float(b)))
                                pychecks+=1
                            print(','.join(map(str,x)),k,b,l,h,m,sep='\t',file=out)
                            checks+=1
        subprocess.run(['Rscript','--vanilla',str(BASE/'small.R'),str(file)],
                       cwd=BASE,check=True)
    print(cases,'sample-count cases,',ties,'with ties,',checks,
          'R/GMP checks and',pychecks,'Python Scan checks and',paths,'budget-restricted paths')

if __name__=='__main__':
    run()
