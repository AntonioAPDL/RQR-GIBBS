"""Recreate Stage 4 screening in Python and compare with R at shared and computed budgets."""
from pathlib import Path
import sys
import subprocess
import tempfile
import numpy as np
P = Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'study'))
from run import K, sample
from main import fit, Scan, DISTS, ORACLE, required, variance_fit, refit

METHODS = ('raw','zero','common','ordinary','plugin','boot','anchor','empirical',
           'oracle','range','scan','upper','low','high','drift','ref_half','ref_same',
           'ref_four','pool_half','pool_same','pool_four')
def record(name,x,y,k,e,seed,fid,rep,mirror,out):
    law=DISTS[name]
    n=len(x)
    s=Scan(x,k)
    nested=rep<2
    details={}
    fits=fit(s,e,seed,variance=law.sd**2,details=details,nested=nested)
    fits['oracle']=refit(s,e,ORACLE[name])
    fits['range']=((0,n-1),np.inf,0.,0.)
    fits['scan']=(s.select(),np.inf,0.,0.)
    fits['upper']=refit(s,e,law.sd)
    pooled={}
    for tag,m in [('half',n//2),('same',n),('four',4*n)]:
        a=Scan(np.concatenate([x,y[:m]]),K[n+m])
        pooled['pool_'+tag]=a
        fits['pool_'+tag]=refit(a,e,a.influence(a.select(e)))
        fits['ref_'+tag]=variance_fit(s,e,details['inside'],np.var(y[:m]))[0]
    for tag,var in [('low',(.9*law.sd)**2),('high',(1.1*law.sd)**2),
                    ('drift',np.var(np.minimum(mirror*y[:n],law.q(.99))))]:
        fits[tag]=variance_fit(s,e,details['inside'],var)[0]
    # Compare against the actual study rows as well as the diagnostic calls.
    study={r['method']:r for r in sample((411,fid,n,0,0),rep)} if mirror==1 else {}
    fields=[fid,n,rep,mirror,k,e,law.h,law.t,law.mu,law.sd,seed%2**31,seed//2**31,
            details['raw_t'],details['floor'],details['inf_count'],nested,ORACLE[name]]
    np.asarray(fields,dtype='<f8').tofile(out)
    np.asarray(x,dtype='<f8').tofile(out)
    np.asarray(y,dtype='<f8').tofile(out)
    names=METHODS+('largeB',) if nested else METHODS
    summary={}
    for method in names:
        pair,b,t,v=fits[method]
        i,j=pair
        chosen=pooled.get(method,s)
        l,r=chosen.x[i],chosen.x[j]
        left,right=(l,r) if mirror==1 else (-r,-l)
        p=law.cdf(right)-law.cdf(left)
        d=mirror*((law.m(right)-law.m(left))/p-law.mu)
        flags=(p>=.90,d< -e,d>e)
        if mirror==1:
            row=study[method]
            assert pair==(row['first'],row['last'])
            assert flags==(row['mass'],row['low'],row['high'])
            assert (not np.isfinite(b) and np.isnan(row['b'])) or row['b']==b/law.sd
        shift=chosen.shift(pair)
        fields=[l,r,j-i+1,shift,p,d,*flags,b,t,v,not np.isfinite(b) or chosen.balanced(pair,b)]
        np.asarray(fields,dtype='<f8').tofile(out)
        summary[method]=(l,r,flags,t)
    return summary

def run():
    if not __debug__:
        raise ValueError("Enable Python assertions")
    total=0
    with tempfile.TemporaryDirectory() as td:
        data=Path(td)/'cases.bin'
        with data.open('wb') as out:
            for fid,name in enumerate(('LN','Matched','LNlight','EXP'),1):
                law=DISTS[name]
                for n in (500,5000):
                    k=required(n,'.90')
                    for i in range(32):
                        key=[31071963,411,fid,n,i]
                        x=law.q(np.random.default_rng(key).random(n))
                        seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
                        y=law.q(np.random.default_rng(key+[2]).random(4*n))
                        pos=record(name,x,y,k,law.e,seed,fid,i,1,out)
                        neg=record(name,-x,-y,k,law.e,seed,fid,i,-1,out)
                        for method,(l,r,(mass,low,high),t) in pos.items():
                            L,R,flags,T=neg[method]
                            assert (L,R,flags)==(-r,-l,(mass,high,low))
                            assert np.isclose(t,T,atol=1e-10,rtol=0)
                        total+=2*len(pos)
        subprocess.run(['Rscript','--vanilla',str(P/'check.R'),str(data),str(total)],
                       cwd=P.parent, check=True)

if __name__=='__main__':
    run()
