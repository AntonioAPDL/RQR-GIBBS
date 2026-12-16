"""Additional exploratory coupling control, separate from the original stream 413 panel."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import beta
from run import D, Scan, design, phi, fit, METHODS

def check(n,j,w,m,eta,R=3000):
    c = .90
    k = design(n,c)[0]
    sd = np.sqrt(1+w*(1-w)*m*m)
    e = eta*sd
    laws = (*METHODS, "known_sign", "detected_sign")
    results = {sign:[] for sign in (-1,1)}
    paired = []
    digest = sha256()
    for i in range(R):
        seed = [31071963,413,41,n,i]
        rng = np.random.default_rng([*seed,0])
        bs = int(np.random.default_rng([*seed,1]).integers(2**62))
        base = rng.standard_normal(n)
        high = rng.random(n)<w
        digest.update(base.astype("<f8").tobytes()+high.tobytes())
        event = (not high.any()) and (np.abs(base).max()<=6)
        blocks = []
        for sign in (-1,1):
            x = base+sign*m*high
            z = Scan(x,k)
            fits = fit(z,c,e,bs,sd)[1]
            def ranks(direction):
                return (j-1,n-1) if direction>0 else (0,n-j)
            fits.extend((ranks(sign),ranks(np.sign(x[np.argmax(np.abs(x))]))))
            l,u = z.x[np.array(fits)].T
            def pieces(t):
                centered = -(1-w)*phi(t)-w*phi(t-sign*m)+w*(1-w)*sign*m*(ndtr(t-sign*m)-ndtr(t))
                return (1-w)*ndtr(t)+w*ndtr(t-sign*m),(1-w)*ndtr(-t)+w*ndtr(sign*m-t),centered
            left,_,ml = pieces(l)
            _,right,mu = pieces(u)
            p = 1-left-right
            passed = (p>=c)&(abs(mu-ml)<=e*p)
            results[sign].append((passed,(u-l)/sd))
            if event:
                blocks.append((np.array(fits),passed))
        if event:
            mask = np.array([a!="known_sign" for a in laws])
            assert np.array_equal(blocks[0][0][mask],blocks[1][0][mask])
            assert not (blocks[0][1][mask]&blocks[1][1][mask]).any()
        paired.append(event)
    arr = np.array(paired)
    out = []
    for sign in (-1,1):
        a,b = (np.stack(x) for x in zip(*results[sign]))
        for i,method in enumerate(laws):
            J = int(a[:,i].sum())
            d = a[:,i].astype(int)-a[:,1].astype(int)
            dw = b[:,i]-b[:,1]
            out.append(dict(n=n,k=k,w=w,m=sign*m,eta=eta,method=method,attempts=R,returned=R,
                            joint=J,rate=J/R,lo=beta.ppf(.025,J,R+1-J) if J else 0.,
                            hi=beta.ppf(.975,J+1,R-J) if J<R else 1.,width=b[:,i].mean(),
                            d=d.mean(),se=d.std(ddof=1)/np.sqrt(R),dw=dw.mean(),se_dw=dw.std(ddof=1)/np.sqrt(R),
                            shared=int(arr.sum()),shared_success=int(a[arr,i].sum())))
    print(n,"sha256 for coupled normal draws and contamination flags", digest.hexdigest())
    return out

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    out = check(200,8,.011,29,.10)+check(500,11,.004,24,.05)
    frame = pd.DataFrame(out)
    frame.to_csv((Path(sys.argv[1]) if len(sys.argv)>1 else D)/"pair.csv",index=False,float_format="%.10g")
    print(frame.groupby(["n","method"]).rate.mean())
