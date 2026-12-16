"""Descriptive serial elapsed time. No disk I/O, scoring, or simulation inside timers."""
from run import *
import resource

def measure(n,count=32):
    law=DISTS['LN']
    e=.10*law.sd
    names=['raw','common','boot','largeB','anchor','ref_half','pool_half',
           'ref_same','pool_same','ref_four','pool_four']
    times={name:[] for name in names}
    for i in range(count+1):
        key=[31071963,411,1,n,i]
        x=law.q(np.random.default_rng(key).random(n))
        y=law.q(np.random.default_rng(key+[2]).random(4*n))
        seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
        for name in names[i%len(names):]+names[:i%len(names)]:
            t=time.perf_counter()
            z=x
            m={'half':n//2,'same':n,'four':4*n}.get(name.split('_')[-1])
            if name.startswith('pool'): z=np.concatenate((x,y[:m]))
            s=Scan(z,K[len(z)])
            A=s.select(e)
            if name=='raw': ij=A
            elif name in ('boot','largeB'):
                phi=score(s,A)
                u=quantile(roots(phi,seed,399 if name=='boot' else 1999),PROB)
                ij=refit(s,e,float(np.std(phi)),max(T0,u))[0]
            elif name=='anchor' or name.startswith('ref'):
                variance=law.sd**2 if name=='anchor' else float(np.var(y[:m]))
                ij=variance_fit(s,e,float(np.var(s.x[A[0]:A[1]+1])),variance)[0][0]
            else: ij=refit(s,e,s.influence(A))[0]
            dt=time.perf_counter()-t
            assert ij[1]-ij[0]+1>=s.k
            if i: times[name].append(1e3*dt)
    print('n',n,'median elapsed time in ms over',count,'samples')
    for name,values in times.items(): print(name,round(np.median(values),3))

if __name__=='__main__':
    for n in [500,5000]: measure(n)
    print('Peak process RSS, KiB on Linux',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
