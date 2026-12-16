"""Compare independently chosen R hulls and all recorded path endpoints."""
from pathlib import Path
import subprocess,sys,tempfile
import numpy as np
BASE=Path(__file__).resolve().parent
STUDY=BASE.parent/'study'
sys.path.insert(0,str(STUDY))
from menu import Scan, make, path, NAMES
from model import DISTS, required
EXPECTED=['common','midC','project','midL','lower']+[f'grid{i}' for i in range(1,8)]+['raw','boot','zero']
assert list(NAMES)==EXPECTED

def run(smoke=False):
    if not __debug__: raise RuntimeError('Enable assertions')
    with tempfile.TemporaryDirectory() as td:
        data=Path(td)/'cases.bin'
        cases=0
        with data.open('wb') as f:
            def write(values): np.asarray(values,dtype='<f8').tofile(f)
            for h,law in enumerate(DISTS.values(),1):
                for n in ([500] if smoke else [500,5000]):
                    k=required(n,'.90')
                    for i in range(2 if smoke else 16):
                        key=[31071963,501,h,n,i]
                        x=law.q(np.random.default_rng(key).random(n))
                        seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
                        e=law.sd*.1
                        for sign in (1,-1):
                            s=Scan(sign*x,k)
                            pairs,b,feat=make(s,e,seed)
                            if sign==1:
                                keep,observed=pairs,feat
                            else:
                                assert all(pairs[m]==(n-1-j,n-1-l) for m,(l,j) in keep.items())
                                np.testing.assert_allclose(observed,feat,atol=1e-10,rtol=0)
                            write([n,k,e,law.sd,seed%2**31,seed//2**31,*feat,law.h,law.t,law.mu,sign])
                            write(sign*x)
                            for m in EXPECTED:
                                l,r=s.x[list(pairs[m])]
                                if sign<0: l,r=-r,-l
                                p=law.cdf(r)-law.cdf(l)
                                d=sign*((law.m(r)-law.m(l))/p-law.mu)
                                write([*pairs[m],b[m],p,d,p>=.90,d< -e,d>e])
                            for lo,hi in [(0.,e),(b['lower'],b['common'])]:
                                members=path(s,lo,hi)
                                write([lo,hi,len(members)])
                                write(members)
                            cases+=1
        subprocess.run(['Rscript','--vanilla','check.R',str(data),str(cases)],cwd=BASE,check=True)

if __name__=='__main__':
    run('--smoke' in sys.argv)
