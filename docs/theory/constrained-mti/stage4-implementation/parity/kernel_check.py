"""Slow separate bootstrap test. All PRNG operations use Python integers."""
from math import ceil
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'study'))
from kernel import roots, quantile

def indices(n, count, seed):
    mask=(1<<64)-1
    state=seed
    out=np.empty(count,dtype=np.int64)
    discarded=0
    for i in range(count):
        while True:
            state=(state+0x9e3779b97f4a7c15)&mask
            a=((state^(state>>30))*0xbf58476d1ce4e5b9)&mask
            a=((a^(a>>27))*0x94d049bb133111eb)&mask
            rand32=(a^(a>>31))>>32
            high,low=divmod(rand32*n,1<<32)
            if low>=(1<<32)%n:
                out[i]=high
                break
            discarded+=1
    return out,discarded

def test(phi, seed, B):
    n=len(phi)
    idx,discarded=indices(n,n*B,seed)
    x=np.asarray(phi,dtype=np.longdouble)
    resampled=(x-x.mean())[idx].reshape(B,n)
    num=np.sqrt(np.longdouble(n))*resampled.mean(axis=1)
    denom=resampled.std(axis=1,ddof=0)
    equal=np.ptp(resampled,axis=1)==0
    expected=np.full(B,np.inf,dtype=np.longdouble)
    np.divide(num,denom,where=~equal,out=expected)
    vals=roots(phi,seed,B)
    assert np.array_equal(vals,roots(phi,seed,B+17)[:B])
    assert np.array_equal(np.isposinf(vals),equal)
    np.testing.assert_allclose(vals,expected,atol=1e-10,rtol=1e-10)
    for prob in (.25,.5,.9546138,.999999):
        j=ceil((B+1)*prob)
        truth=np.sort(expected)[j-1] if j<=B else np.inf
        np.testing.assert_allclose(quantile(vals,prob),truth,atol=1e-10,rtol=1e-10)
    return discarded,int(equal.sum())

def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    # A large n makes rejections common enough to check the index stream.
    cases=[(np.array([-.25,.5]),0,399), (np.ones(4),2**62-1,8),
           (np.array([-7.,-7.,-2.,3.,9.]),1+2**31,1999),
           (np.linspace(-1,1,500)**3,91,399),
           (np.sin(np.arange(100000)),234,4)]
    rejected=degenerate=total=0
    for data,seed,B in cases:
        r,d=test(data,seed,B)
        rejected+=r
        degenerate+=d
        total+=B
    assert rejected>0 and degenerate>0
    print("Checked",total,"roots including",degenerate,"infinite, with",rejected,"rejected integer draws.")

if __name__=="__main__":
    main()
