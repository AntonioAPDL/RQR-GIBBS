"""Post-hoc decomposition of transfer costs on the original n=500 and 5000 draws."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import json

import numpy as np
import pandas as pd

from transfer import L, STUDY, D, Scan, make, required
from menu import code, decide

def sample(job):
    law,n,start,policy=job
    k=required(n,'.90')
    sd=L.moments(law)[1]
    out=[]
    for i in range(start,start+100):
        x,seed=L.draw(law,n,i)
        s=Scan(x,k)
        a,b,f=make(s,.1*sd,seed)
        w={name:(s.x[j]-s.x[h])/sd for name,(h,j) in a.items()}
        A,B=[decide(policy[m],f) for m in ['adaptive','fixed']]
        delta=sum(w[name]*(A[name]-B[name]) for name in policy['menu'])
        out.append((law,n,code(policy['adaptive'],f),delta,A['lower']))
    return out

def main(out,jobs):
    policy=json.loads((STUDY/'locked.json').read_text())
    tasks=[(key,n,start,policy) for key in ('LN','Matched')
           for n in [500,5000] for start in range(0,2000,100)]
    with ProcessPoolExecutor(jobs) as pool:
        rows=[r for batch in pool.map(sample,tasks) for r in batch]
    frame=pd.DataFrame(rows,columns=['law','n','cell','delta','lower_probability'])
    costs=frame.groupby(['law','n','cell'],as_index=False).agg(
        N=('delta','size'),dW_within=('delta','mean'),total=('delta','sum'),
        lower=('lower_probability','mean'))
    costs['fraction']=costs.N/2000
    costs['contribution']=costs.pop('total')/2000
    sums=costs.groupby(['law','n']).sum(numeric_only=True)
    ref=pd.read_csv(out/'transfer.csv')
    ref=ref[ref.method.eq('adaptive') & ref.setting.eq('sd10')].set_index(['law','n'])
    assert sums.N.eq(2000).all()
    np.testing.assert_allclose(sums.contribution,ref.loc[sums.index].dW,atol=1e-8)
    print(costs.round(5).to_string(index=False))
    costs.to_csv(out/'branches.csv',index=False,float_format='%.10g')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]) if len(sys.argv)>1 else D,int(sys.argv[2]) if len(sys.argv)>2 else 4)
