"""Compressed Monte Carlo lower bounds on the seven individual capacities.

Only the two sufficient witness blocks are sampled. Independent data for each
law, no randomization of the fitted labels. See protocol.md for the proof.
"""
import argparse
import csv
import hashlib
import sys
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from scipy.special import betaincinv, betainc
from scipy.stats import binomtest
from classification import N,K,SHIFTS

HERE=Path(__file__).resolve().parent
P=.023
A=.073
V2=P+(1/9-P)*A*A
E=1.85*np.sqrt(V2/N)
ELO=.0006337369
EHI=.0006337371
H=.0000001
BRIDGE=1e-14
GUARD=1e-8
REPS=200_000
CHUNK=10_000
ALPHA=0.015/7


def contract():
    v2=Q(23,1000)+(Q(1,9)-Q(23,1000))*Q(73,1000)**2
    r=Q(37,20)
    assert Q(str(ELO))**2*N < r*r*(v2-Q(1,10**9))
    assert Q(str(EHI))**2*N > r*r*(v2+Q(1,10**9))
    assert Q('0.0012675')*(1-Q('1e-14'))>2*Q(str(EHI))
    assert Q(K+1,N)+Q('.014')==Q('.91574')
    assert Q('.073')*(Q('.977')*(1-Q('1e-14'))-Q('.91574'))/Q('.91574')-Q('1e-8')>3*Q('.0012675')+Q(str(EHI))
    # The centering constants avoid binary roundoff in the definition of e.
    assert ELO<E<EHI


def orders(rng,ranks,totals):
    # Two order statistics on each shoulder in one draw. Adjacent spacings
    # are aggregated in the Dirichlet representation of uniform order.
    g=np.stack((ranks[0],ranks[1]-ranks[0],totals+1-ranks[1]))
    valid=g.min(axis=0)>0
    z=rng.gamma(np.maximum(g,1))
    return z.cumsum(axis=0)[:2]/z.sum(axis=0),valid


def simulate(stream,j,chunk,count):
    params=[31071963,stream,j+3]
    if stream!=711: params.extend((N,chunk))
    rng=np.random.default_rng(params)
    shift=.0012675*j
    q=[(P-shift)/2,(1-P)/2,(1-P)/2,(P+shift)/2]
    tl,l,r,tr=rng.multinomial(N,q,size=count).T
    xbar=((tr-tl)+A*(r-l))/N
    threshold=E if stream==711 else ELO
    targets=np.stack((xbar-threshold+H,xbar-H))
    crossing=tl+l-K/2+K*targets/(2*A)
    i=np.array([np.ceil(crossing[0]),np.floor(crossing[1])],dtype=np.int64)
    lr=i-tl+1
    rr=i+K-tl-l
    ul,vl=orders(rng,lr,l)
    ur,vr=orders(rng,rr,r)
    ql=(1-ul)*(1-P)/2
    qr=ur*(1-P)/2
    prob=ql+qr
    first=A*(qr-ql)
    d=A*(1-2*(l+tl-i)/K)-xbar
    assert np.all(i[1]>i[0])
    assert np.all((-ELO+GUARD<d)&(d< -GUARD))
    assert np.all((tr+tl+l+r)==N) and np.isfinite(prob).all()
    assert np.all((0<ul)&(ul<1)&(0<ur)&(ur<1))
    assert np.all(ul[0]<ul[1]) and np.all(ur[0]<ur[1])
    valid=vl & vr & (l>=N-K+1) & (r>=N-K+1)
    eligible=(prob>=.90+GUARD)&(abs(first-shift*prob)<=ELO*prob-GUARD)
    success=valid & eligible
    union=success.any(axis=0)
    ambiguity=((abs(prob-.90)<=2*GUARD) | (abs(abs(first-shift*prob)-ELO*prob)<=2*GUARD)).any(axis=0)
    latent=hashlib.sha256()
    for array in (tl,l,r,tr,i,ul,ur,success):
        latent.update(np.ascontiguousarray(array).tobytes())
    return np.array([valid.sum(),success[0].sum(),success[1].sum(),union.sum(),ambiguity.sum()]),latent.digest()


def run(stream,dest):
    contract()
    rows=[]
    for j in SHIFTS:
        size=1000 if stream==711 else REPS
        tot=np.zeros(5,dtype=np.int64)
        sha=hashlib.sha256()
        for b in range((size+CHUNK-1)//CHUNK):
            stats,digest=simulate(stream,j,b,min(CHUNK,size-b*CHUNK))
            tot+=stats
            sha.update(digest)
        valid,outer,inner,hits,ties=map(int,tot)
        assert hits<=valid<=size
        row=dict(stream=stream,j=j,shift=f"{.0012675*j:.7f}",size=size,valid=valid,outer=outer,inner=inner,hits=hits,ambiguous=ties,
                 witness_rate=f"{hits/size:.9f}",digest=sha.hexdigest(),lower='')
        if stream==712:
            lo=betaincinv(hits,size-hits+1,ALPHA) if hits else 0.
            # Round down by a further 1e-8 for the bridge, the exceptional
            # right spacer and decimal reporting. Cross-check by inversion.
            if hits:
                assert abs(betainc(hits,size-hits+1,lo)-ALPHA)<1e-9
                assert abs(lo-binomtest(hits,size,alternative='greater').proportion_ci(1-ALPHA).low)<1e-9
            lower=max(0,int((lo-1e-8)*1e8)/1e8)
            row["lower"]=f"{lower:.8f}"
        rows.append(row)
        print(j,hits,size,row["lower"])
    with open(dest,'w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument('phase',choices=['pilot','test'])
    args.add_argument('dest',type=Path)
    a=args.parse_args()
    run(711 if a.phase=='pilot' else 712,a.dest)
