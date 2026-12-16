"""Fresh simulation. Existence on the entire fractional frontier is an oracle diagnostic."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'stage3/pilot'))
from model import Scan,DISTS,T0,ORACLE,required

def one(law,n,k,seed,true_scale):
    u=np.sort(np.random.default_rng(seed).random(n))
    s=Scan(law.q(u),k)
    x=s.x
    p=law.cdf(x)
    assert max(abs(p-u))<1e-12
    M=law.m(x)
    def passes(l,h):
        mass=u[h]-u[l]
        return (mass>=.9)&(abs(M[h]-M[l]-mass*law.mu)<=mass*law.e)
    pilot=s.select(law.e)
    v=s.influence(pilot)
    def refit(scale):
        return s.select(max(0.,law.e-T0*scale/np.sqrt(n)))
    common=refit(v)
    oracle=refit(true_scale)
    i,j=pilot
    inside=np.var(x[i:j+1])
    def anchored(sd):
        return refit(np.sqrt(max(0.,sd**2-(2-1/.9)*inside)))
    anchor=anchored(law.sd)
    zero=s.select(0.)
    # Every distinct change is at zero or the absolute shift of a whole k-block.
    num,den=float(law.e).as_integer_ratio()
    bound=num*n*k*s.den//den
    ranks=[i for i,r in enumerate(s.res) if abs(r)<=bound]
    ranks.sort(key=lambda i:abs(s.res[i]))
    def key(pair):
        i,j=pair
        return s.z[j]-s.z[i],i
    path=[zero]
    for h,i in enumerate(ranks):
        cand=(i,i+k-1)
        if key(cand)<key(path[-1]):
            path.append(cand)
        if h+1<len(ranks):
            assert abs(s.res[i])!=abs(s.res[ranks[h+1]]), "group exact ties before use"
    assert path[-1]==pilot and common in path and oracle in path
    lo,hi=np.array(path).T
    ok=passes(lo,hi)
    # Compare zero and fitted on identical replicates. At small n no adjustment
    # is applied when the count forces the range (not part of this experiment).
    out={name:int(passes(*pair)) for name,pair in
         [('raw',pilot),('common',common),('scale',oracle),('zero',zero),('range',(0,n-1)),('anchor',anchor),
         ('minus10',anchored(.9*law.sd)),('plus10',anchored(1.1*law.sd)),
         ('external_upper',refit(law.sd))]}
    out['any']=int(ok.any())
    out['rescue']=int(ok.any() and not out['common'])
    out['lost_zero']=int(out['common'] and not out['zero'])
    out['nonmonotone']=int(np.any(np.diff(ok.astype(int))>0))
    for name,(i,j) in [('anchor',anchor),('scale',oracle),('zero',zero),('common',common),('range',(0,n-1))]:
        out['width_'+name]=(x[j]-x[i])/law.sd
    return out

def run():
    rows=[]
    for h,(label,law) in enumerate(DISTS.items(),1):
        for n in (500,5000):
            k=required(n,'.90')
            f=pd.DataFrame(one(law,n,k,[31071963,402,h,n,i],ORACLE[label]) for i in range(1000))
            delta=f.zero-f.common
            gain=f.anchor-f.common
            dw=f.width_anchor-f.width_common
            rows.append(dict(law=label,n=n,k=k,reps=len(f),**f.mean().to_dict(),
                             gain=gain.mean(),gain_se=gain.sem(),dw=dw.mean(),dw_se=dw.sem(),diff=delta.mean(),se=delta.sem(),width_median_ratio=(f.width_zero/f.width_common).median()))
    df=pd.DataFrame(rows)
    df.to_csv(D/'frontier.csv',index=False,float_format='%.10g')
    print(df.to_string(index=False))
if __name__=='__main__':
    run()
