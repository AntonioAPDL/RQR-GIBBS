"""Exercise policy deployment in R and Python, including cell and RNG boundaries."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
from export import BASE,STUDY,ACTIONS,export,POLICIES
sys.path.insert(0,str(STUDY))
from menu import Scan,make,select,code,NAMES
from loader import draw,LAWS,DISTS,weights

def check(locked,policy_csv):
    assert ACTIONS==NAMES[:12]
    cfg=json.loads(locked.read_text())
    seen=set()
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/'deploy.bin'
        fresh=Path(td)/'policy.csv'
        export(cfg,fresh)
        assert fresh.read_bytes()==policy_csv.read_bytes()
        cases=0
        with file.open('wb') as out:
            def write(vals): np.asarray(vals,dtype='<f8').tofile(out)
            for h,label in enumerate(LAWS,1):
                law=DISTS[label]
                n=500
                k=467
                e=.10*law.sd
                for i in range(32):
                    key=[31071963,501,h,n,i]
                    x=law.q(np.random.default_rng(key).random(n))
                    seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
                    u=np.random.default_rng(key+[2]).random()
                    source=draw(501,h,i)
                    assert source['U']==u
                    for scale,offset in [(1.,0.),(-1.,0.),(2.**250,0.),(2.**-250,0.),(2.,4.)]:
                        z=scale*x+offset
                        a=abs(scale)*e
                        s=Scan(z,k)
                        ij,b,f=make(s,a,seed)
                        np.testing.assert_allclose(f,source['F'],atol=1.e-11,rtol=0)
                        write([n,a,seed%2**31,seed//2**31,u])
                        write(z)
                        for name in POLICIES:
                            pol=cfg[name]
                            probs=weights({'F':source['F'][None,:]},pol)[0]
                            cell=code(pol,f)
                            seen.add((name,cell))
                            assert cell==code(pol,source['F'])
                            action,budget,l,r=select(z,k,a,seed,pol,u)
                            j=NAMES.index(action)
                            assert probs[j]>0 and budget==b[action]
                            pair=source['I'][j]
                            if scale<0: pair=n-1-pair[::-1]
                            assert tuple(pair)==ij[action]
                            assert (l,r)==tuple(s.x[pair])
                            write([int(cell,2),j,l,r,*probs[:12]])
                        cases+=1
        print('Visited',len(seen),'policy/cell combinations')
        subprocess.run(['Rscript','--vanilla','deploy.R',str(file),str(fresh),str(cases)],cwd=BASE,check=True)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',type=Path,default=STUDY/'locked.json')
    parser.add_argument('--csv',type=Path,default=BASE/'policies.csv')
    a=parser.parse_args()
    check(a.config.resolve(),a.csv.resolve())
