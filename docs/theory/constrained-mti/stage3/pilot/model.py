"""Independent exact integer comparisons for a fixed diagnostic protocol.

Statistical operations (moments, multiplier and budget) use floating point.
All endpoints are selected by integer comparisons at that supplied budget.
"""
from bisect import bisect_left, bisect_right
from hashlib import sha256
from itertools import accumulate
from math import isfinite, sqrt
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr, ndtri, owens_t
from scipy.optimize import brentq

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "stage2"))
import diagnostic as old
from scan_check import required
import local as contact

MASTER = 31071963
EXPERIMENT = 302
LAWS = {"LN": 1, "Matched": 2, "LNlight": 3, "EXP": 4, "Contact": 5}
FOCUS = tuple(LAWS)[:4]
METHODS = ("scan", "A", "B", "common_A", "common_B", "plugin_A", "oracle_A")
C = .90
Z = old.Z
T0 = ndtri(.95 / ndtr(Z))
SHAPE = brentq(lambda h: old.Law(h, 3.5).skew-old.Law(1.25).skew, 1.25, 2.)
DISTS = {"LN":old.Law(1.25), "Matched":old.Law(SHAPE,3.5),
         "LNlight":old.Law(.65), "EXP":old.Law()}
ORACLE = {key:law.oracle(C)[2] for key,law in DISTS.items()}

def draw(key, n, i):
    rng = np.random.Generator(np.random.PCG64([MASTER, EXPERIMENT, LAWS[key], n, i]))
    u = rng.random(n)
    assert np.all((u>0) & (u<1))
    x = contact.Q(u) if key=="Contact" else DISTS[key].q(u)
    return x, u

def studentized_t(r):
    # Bivariate orthant for positive z,t computed via Owen T.
    f = lambda t: ((ndtr(Z)+ndtr(t))/2 -
                   owens_t(Z,(t/Z-r)/sqrt(1-r*r)) -
                   owens_t(t,(Z/t-r)/sqrt(1-r*r))-.95)
    return brentq(f,.25,4,xtol=1e-13)

class Scan:
    def __init__(self,y,k):
        self.x = x = np.sort(y)
        self.k = k
        self.n = n = len(x)
        assert 1 < k < n and np.isfinite(x).all() and np.all(x[1:] > x[:-1])
        vals = [v.as_integer_ratio() for v in x.tolist()]
        self.den = den = max(b for a,b in vals)
        dlen = den.bit_length()
        self.z = z = [a << (dlen - b.bit_length()) for a,b in vals]
        self.p = prefix = list(accumulate(z,initial=0))
        self.res = [n*(prefix[i+k]-prefix[i])-k*prefix[-1] for i in range(n-k+1)]
        self.widths = [z[i+k-1] - z[i] for i in range(n-k+1)]

    def select(self,budget=None,ordinary=False):
        # Return inclusive zero-based endpoint ranks. Residual array is sorted.
        k,n = self.k,self.n
        if budget is None:
            i = self.widths.index(min(self.widths))
            return i, i+k-1
        assert isfinite(budget) and budget >= 0
        u,v = float(budget).as_integer_ratio()
        bound = n*k*self.den*u//v
        a,b = bisect_left(self.res,-bound),bisect_right(self.res,bound)
        if a<b:
            i = self.widths.index(min(self.widths[a:b]),a,b)
            return i,i+k-1
        assert 0 < a < len(self.res)
        if not ordinary:
            return a-1,a+k-1
        # A containing block must include the fractional optimum. Directly
        # enumerate supersets even at zero. There are at most (n-k+1)^2.
        z,p = self.z,self.p
        best = z[-1]-z[0],0,n-1
        unit = n*self.den*u
        for i in range(a):
            for j in range(a+k-1,n):
                m = j-i+1
                R = (p[j+1]-p[i])*n - m*p[-1]
                if abs(R)*v <= m*unit:
                    best = min(best,(z[j]-z[i],i,j))
                    break
        return best[1:]

    def shift(self,interval):
        i,j = interval
        p,n,m = self.p,self.n,j-i+1
        return (n*(p[j+1]-p[i])-m*p[-1])/(n*m*self.den)

    def balanced(self,interval,budget):
        i,j = interval
        p,n,m = self.p,self.n,j-i+1
        u,v = float(budget).as_integer_ratio()
        return abs(n*(p[j+1]-p[i])-m*p[-1])*v <= n*m*self.den*u

    def influence(self,interval):
        i,j = interval
        r = self.x-self.p[-1]/(self.n*self.den)
        psi = -r
        psi[i:j+1] += (r[i:j+1]-self.shift(interval))*(self.n/(j-i+1))
        return float(psi.std(ddof=0))

def fits(scan, e, c, t, oracle):
    k,n = scan.k,scan.n
    A = scan.select(e)
    B = scan.select(e,True)
    assert A==B or A[1]-A[0]+1==k+1
    vA = scan.influence(A)
    vB = vA if B==A else scan.influence(B)
    assert vA>0 and vB>0 and B[1]-B[0]+1<n
    r = min(1-1/n,c*abs(scan.shift(A))/(sqrt(c*(1-c))*vA))
    m = studentized_t(r) if c==C else old.calibration(c,r)[3]
    result = {"scan": (scan.select(),np.inf,0.,0.),
              "A": (A,e,0.,0.), "B": (B,e,0.,0.)}
    for meth,factor,v in (("common_A",t,vA),("common_B",t,vB),
                          ("plugin_A",m,vA),("oracle_A",t,oracle)):
        b = max(0.,e-factor*v/sqrt(n))
        result[meth] = scan.select(b,meth=="common_B"),b,factor,v
    return result

def evaluate(law, scan, result, sorted_u, c=C, check=False):
    e,sd = law.e,law.sd
    values = []
    for name,((i,j),b,t,v) in result.items():
        l,h = scan.x[i],scan.x[j]
        N = j-i+1
        assert N>=scan.k
        p = law.cdf(h)-law.cdf(l)
        d = (law.m(h)-law.m(l))/p-law.mu
        assert abs(p-(sorted_u[j]-sorted_u[i])) < 5.e-14
        if check:
            # Fixed-rank integration independently of partial moments.
            a0,a1 = sorted_u[i],sorted_u[j]
            qavg,err = quad(law.q,a0,a1,epsabs=1e-11,epsrel=1e-11)
            assert abs(qavg/p-law.mu-d)<1.e-8*sd and err<1.e-8*sd
        isfrac = name.endswith("A") and N>scan.k
        bad = isfinite(b) and not scan.balanced((i,j),b)
        assert not bad or isfrac
        fail_lo,fail_hi = d < -e, d > e
        shift = scan.shift((i,j))/sd
        vals = dict(method=name,i=i,j=j,count=N,empirical=shift,
                    tilt=0. if isfrac else shift,
                    width=(h-l)/sd, influence=v/sd, multiplier=t,
                    budget=b/sd, clip=b==0, fractional=isfrac,
                    full=N==scan.n, observed_miss=bad,
                    original_miss=not scan.balanced((i,j),e),p=p,D=d/sd,
                    left=sorted_u[i],right=1-sorted_u[j],mass=p>=c,
                    low=fail_lo, high=fail_hi,meanpass=not(fail_lo or fail_hi),
                    joint=p>=c and abs(d)<=e)
        values.append(vals)
    assert values[1]['width']<=values[2]['width']
    assert values[3]['width']<=values[4]['width'] or values[1]['fractional']
    return values

def replay():
    # Exact Stage 2 stream, including auxiliary batch for an independent SD.
    reports = []
    for key in FOCUS:
        law = DISTS[key]
        for n in (500,5000):
            seed = old.SEED+n
            shape = (old.BATCH,n)
            rng = np.random.default_rng(seed)
            aux = np.random.default_rng(seed+1000000)
            x = law.q(np.sort(rng.random(shape),axis=1))
            y = law.q(np.sort(aux.random(shape),axis=1))
            source_sha = sha256(x.astype("<f8").tobytes()+y.astype("<f8").tobytes()).hexdigest()
            k = required(n,".90")
            ext = old.Blocks(y,k).pilot(law.e)[0]
            stage2,_ = old.batch(x,law,k,law.oracle(C),law.oracle(k/n)[2],True,ext)
            oldv = old.Blocks(x,k)
            vv,dd = oldv.pilot(law.e)
            rr = np.minimum(1-1/n,C*abs(dd)/(sqrt(C*(1-C))*vv))
            amounts = dict(raw=0.,common=old.T[0]*vv,plugin=vv*np.interp(rr,old.GRID,old.T),
                           oracle_c=ORACLE[key]*old.T[0],independent=old.T[0]*ext)
            ends = {name:oldv.fit(np.maximum(0.,law.e-amt/sqrt(n)))[:2]
                    for name,amt in amounts.items()}
            diff = []
            for j,row in enumerate(x):
                s = Scan(row,k)
                A = s.select(law.e)
                v = s.influence(A)
                yscan = Scan(y[j],k)
                alt = yscan.influence(yscan.select(law.e))
                assert abs(alt-ext[j]) < 1e-10
                rho = min(1-1/n,C*abs(s.shift(A))/(sqrt(C*(1-C))*v))
                interp = np.interp(rho,old.GRID,old.T)
                for name,amt in [('raw',0.),('common',v*T0),
                                 ('plugin',v*interp),('oracle_c',ORACLE[key]*T0),
                                 ('independent',alt*T0)]:
                    b = max(0.,law.e-amt/sqrt(n))
                    lo,hi = s.select(b)
                    l,h = s.x[lo],s.x[hi]
                    w = (h-l)/law.sd
                    assert (l,h)==(ends[name][0][j],ends[name][1][j])
                    assert w==stage2[name+'_w'][j]
                    assert (b==0)==stage2[name+'_clip'][j]
                    p = law.cdf(h)-law.cdf(l)
                    d = (law.m(h)-law.m(l))/p-law.mu
                    assert (p>=C)==stage2[name+'_p'][j]
                    assert (d>law.e)==stage2[name+'_hi'][j]
                    assert (d< -law.e)==stage2[name+'_lo'][j]
                diff.append(s.select(max(0.,law.e-studentized_t(rho)*v/sqrt(n))) !=
                            s.select(max(0.,law.e-interp*v/sqrt(n))))
            reports.append(dict(law=key,n=n,k=k,seed=seed,first_batch=old.BATCH,
                                checks=5*old.BATCH,changed_plugin=sum(diff),sha256=source_sha))
    return reports
