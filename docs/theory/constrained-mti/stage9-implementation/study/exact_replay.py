"""Additional check on stream 903. No re-estimation or new sample draws."""
import sys
import hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import main9 as m
from apply9 import Direct,apply
from analysis9 import pairs
original=m.generate
P={**m.initial(),**m.readpol(m.D)}
ii,jj=np.array([(list(P).index(i),list(P).index(j)) for i,j in pairs]).T
def verify(stream,j,i):
    sd,X,c,b,y=original(stream,j,i)
    e=.10*sd
    for a,(x,bb,tt) in enumerate(zip(X,b,y['T'])):
        d=Direct(m.s.Scan(x,467))
        pts=x[np.array([d.ranks(v,e) for v in bb])]
        if not np.array_equal(pts,tt):raise ArithmeticError((stream,j,i,a))
    if i%5000==0:
        seeds=np.random.default_rng([31071963,stream,j,500,i,1]).integers(1,2**62,len(X))
        for a in range(4):
            res=apply(X[a],e,seeds[a],.5)
            assert res['status']=='ok'
            weights=P['fit_T']['T'][c[a]]
            assert len(res['options'])==np.count_nonzero(weights)
            for r in res['options']:
                g=m.labels.index(r['action'])
                assert r['prob']==weights[g] and r['b']==b[a,g]
                assert np.array_equal(y['T'][a,g],r['interval'])
    return sd,X,c,b,y
m.generate=verify
def run(arg):
    j,i=arg
    x,_,_,key=m.task((903,j,i,P))
    X=x[:,ii,0]-x[:,jj,0]
    return np.array([np.maximum(X,0.).sum(0),np.maximum(-X,0.).sum(0)]),key
if __name__=='__main__':
    assert __debug__
    N=500000
    rows=[]
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for j,law in enumerate(['Matched','LN']):
            a,keys=zip(*pool.map(run,[(j,i) for i in range(0,N,200)]))
            assert hashlib.sha256(''.join(keys).encode()).hexdigest()==pd.read_csv(m.D/(law+'_diag.csv')).key.iloc[0]
            for (u,v),(p,q) in zip(pairs,(sum(a)/N).T):
                rows.append(dict(law=law,left=u,right=v,positive=p,negative=q))
            print(law,N,'all T ranks checked, 400 trained decisions checked',flush=True)
    f=m.D/'parts.csv'
    data=pd.DataFrame(rows).to_csv(index=False,float_format='%.14g')
    if '--write' in sys.argv:f.write_text(data)
    else:assert f.read_text()==data
