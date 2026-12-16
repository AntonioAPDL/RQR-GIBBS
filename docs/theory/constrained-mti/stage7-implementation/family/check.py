"""Independent checks of the smooth witness study. No stream-712 sampling."""
import csv
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.stats import binom

from classification import SHIFTS, N, K, certificate, failure
from witness import contract, orders, A, ELO, P, V2, ALPHA, REPS

D=Path(__file__).resolve().parent


def overlaps():
    """Compare adjacent overlap with direct row maximum. Check binning."""
    e_tot=0.
    tmax=0.
    theta=np.array([.5*(1+j*.0012675/.023) for j in SHIFTS])
    for t in range(1,50):
        p=binom.pmf(np.arange(t+1)[:,None],t,theta)
        assert abs(float(failure(t))-(1-p.max(axis=1).sum()/len(SHIFTS)))<1e-13
    for t in range(4020,5201,20):
        p=binom.pmf(np.arange(t+1)[:,None],t,theta)
        e=1-p.max(axis=1).sum()/len(SHIFTS)
        weight=binom.cdf(t,N,.023)-binom.cdf(t-20,N,.023)
        e_tot+=e*weight
        tmax+=weight
    assert 1-1e-13<tmax<1+1e-13
    assert abs(e_tot-.05160725569454068)<1e-12


def components():
    """Independent checks of bump normalization and displacement constants."""
    f=lambda x: np.exp(-1/(1-x*x)) if abs(x)<1 else 0.
    norm=quad(f,-1,1,epsabs=1e-14)[0]
    assert f(0)/norm<1.5
    second=quad(lambda x:x*x*f(x),-1,1)[0]/norm
    assert 0<second<1
    assert abs(V2-.023469544111111112)<1e-15
    # The following masses match the centered-component computation.
    for j in SHIFTS:
        w=np.array([(P-j*.0012675)/2,(1-P)/2,(1-P)/2,(P+j*.0012675)/2])
        assert abs(w.sum()-1)<1e-15
        assert abs(w@np.array([-1,-A,A,1])-j*.0012675)<1e-15
    assert Q(6*N)*Q('.977')/2*Q('1e-14')+Q(N)*Q('1e-14')<Q('1e-8')


def ranks():
    """All candidate widths and displacements, on synthetic rational grids.

    Tiny physical widths are preserved by representing each response as an
    integer in units 10^-36. These deterministic within-component grids test
    optimizer comparisons, they are not Monte Carlo replicates of the law.
    """
    unit=10**36
    a=unit*73//1000
    exact_shift=Q('0.0012675')
    for j in SHIFTS:
        rng=np.random.default_rng([31071963,713,j+3,0])
        delta=float(j*exact_shift)
        counts=rng.multinomial(N,[(P-delta)/2,(1-P)/2,(1-P)/2,(P+delta)/2]).tolist()
        tl,l,r,tr=counts
        x=[]
        for center,radius,m in zip((-unit,-a,a,unit),(10**26,10**12,10**26,10**26),counts):
            x.extend(center-radius+((2*t+1)*radius)//m for t in range(m))
        prefix=[0]
        for z in x:
            prefix.append(prefix[-1]+z)
        disp=[(prefix[i+K]-prefix[i])*N-prefix[-1]*K for i in range(N-K+1)]
        widths=[x[i+K-1]-x[i] for i in range(N-K+1)]
        xbar=Q((tr-tl)*unit+a*(r-l),unit*N)
        for target,ceil in [(xbar-Q(str(ELO))+Q('1e-7'),True),(xbar-Q('1e-7'),False)]:
            cross=l+tl-Q(K,2)+K*target/(2*Q('.073'))
            i=-(-cross//1) if ceil else cross//1
            assert tl<=i<tl+l and tl+l<=i+K-1<N-tr
            assert -Q(str(ELO))<Q(disp[i],unit*K*N)<0
            best=min((widths[u],u) for u in range(N-K+1) if abs(disp[u])<=abs(disp[i]))
            assert best==(widths[i],i)


def order_check():
    """Check first two moments of the joint order-statistic generator."""
    rng=np.random.default_rng([31071963,713,7,1])
    m,r,s=30,4,25
    u,valid=orders(rng,np.tile(np.array([r,s])[:,None],(1,100000)),np.full(100000,m))
    assert valid.all() and np.all(u[0]<u[1])
    assert np.max(abs(u.mean(axis=1)-np.array([r,s])/(m+1)))<.001
    exact=r*(s+1)/(m+1)/(m+2)
    assert abs(np.mean(u[0]*u[1])-exact)<.001


def results():
    rows=list(csv.DictReader((D/'verification.csv').open()))
    assert [int(v['j']) for v in rows]==list(SHIFTS)
    for row in rows:
        assert int(row['size'])==REPS
        m=int(row['hits'])
        assert max(int(row['outer']),int(row['inner']))<=m<=int(row['valid'])<=REPS
        lo=float(row['lower'])
        assert lo>.95
        assert binom.sf(m-1,REPS,lo+1e-8)<=ALPHA
        assert binom.sf(m-1,REPS,lo+2e-8)>=ALPHA


if __name__=='__main__':
    contract()
    components()
    ranks()
    order_check()
    certificate(False)
    overlaps()
    results()
    print('Seven exact-grid witness checks, moments, likelihood overlaps and all limits verified.')
