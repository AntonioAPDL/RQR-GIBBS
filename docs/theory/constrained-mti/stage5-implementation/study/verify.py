"""Check results via independent arithmetic and explicit vertex enumeration."""
import itertools as it, json
from pathlib import Path
import numpy as np
import pandas as pd
from math import log
from menu import NAMES

D=Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(D/(name+'.csv'))
def vertices(q,w,r):
    # At a vertex of the minimax LP with s positive weights and free t
    # we need s active inequalities in addition to the simplex equation.
    # At least one cost inequality must bind.
    m=len(q.T)
    A=np.block([[-q,np.zeros((2,1))],[w,-np.ones((2,1))]])
    b=np.r_[-np.asarray(r),0.,0.]
    best=np.inf
    for k in range(1,5):
        for ids in it.combinations(range(m),k):
            V=A[:,list(ids)+[m]]
            for eq in it.combinations(range(4),k):
                if eq[-1]<2: continue
                rows=list(eq)
                try: s=np.linalg.solve(np.vstack([V[rows],np.r_[np.ones(k),0]]),np.r_[b[rows],1])
                except np.linalg.LinAlgError: continue
                if min(s[:-1])>=-1e-9 and max(V@s-b)<=1e-9 and abs(sum(s[:-1])-1)<1e-8:
                    best=min(best,s[-1])
    return best

if __name__=='__main__':
    v=read('validation')
    z=json.loads((D/'locked.json').read_text())
    assert len(v)==30 and v[['gap','residual','complement']].max().max()<1e-7
    result=read('results')
    assert len(result)==40 and result.returned.sum()==800000 and result.errors.sum()==0
    x=result.set_index(['law','method'])
    for r in result.dropna(subset=['lower']).itertuples():
        p,q=r.joint,r.lower
        assert q<p and abs(r.N*(p*log(p/q)+(1-p)*log((1-p)/(1-q)))-log(1/.001))<2.e-6
        assert r.selected==z[r.method]['name']
    for r in read('contrasts').itertuples():
        a=x.loc[r.law,r.first]; b=x.loc[r.law,r.second]
        assert max(abs(r.dW-a.width+b.width),abs(r.dJ-r.gain+r.loss),abs(r.dJ-a.joint+b.joint))<1.e-8
    M={'five':NAMES[:5],'dense':NAMES[:12],'controls':['raw','common','boot','zero']}
    for r in read('envelope').itertuples():
        q,w=[np.array([[x.loc[(l,a),k] for a in M[r.family]] for l in ['LN','Matched']]) for k in ['joint','width']]
        obj=vertices(q,w,[r.r1,r.r2])
        assert abs(obj-r.value)<1e-7
    for law,d in read('frontier').groupby('law'):
        for k in d.columns[2:]:
            assert np.all(np.diff(d[k].dropna())>=-1e-9)
        assert (d.full<=d.guard+1e-9).fillna(False)[d.guard.notna()].all()
    assert set(read('seeds').N)=={1000,10000,5000,20000}
    print('Six two-law envelopes reproduced from printed tables by vertex enumeration.')
