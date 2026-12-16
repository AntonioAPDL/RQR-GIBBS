"""Fixed-input endpoint shifts. All schemes share the sample within a replicate."""
from pathlib import Path
import argparse
import csv
import io
import math
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'stage7-implementation' / 'theory'))
from scales import analytic, qprime, quant

SIZES = [(500,4000), (2000,2500), (8000,1500), (32000,1000), (128000,600)]
LAWS = ['Normal','EXP','LN']
TAU = .125
LD = np.longdouble


def fits(n):
    # name, precision / learning rate, prior center, original (uncompensated) mass
    return [('G',.25,0.,True),('weak',.25*math.sqrt(500/n),0.,False),
            ('M',.25,0.,False),('root',TAU*math.sqrt(n),0.,False),
            ('shift',TAU*math.sqrt(n),1.,False)]


class Blocks:
    """Integer k and effective mass k−f, 0≤f<1, nominal tilt zero."""
    def __init__(self, x, k):
        n = len(x)
        assert 2 <= k < n and np.all(x[1:] > x[:-1])
        self.x, self.k, self.m = x, k, n-k
        self.mu = x.mean(dtype=LD)
        # Sum of k consecutive observations, omitting a total of m tails.
        left = np.r_[LD(0), np.cumsum(x[:n-k],dtype=LD)]
        right = np.r_[LD(0), np.cumsum(x[:k-1:-1],dtype=LD)]
        self.mom = n*self.mu - (left + right[::-1])
        self.bridge = x[:n-k].astype(LD) + x[k:]
        self.aminus = self.mom - LD(.25)*x[k-1:]
        self.bplus = self.mom - LD(.25)*x[:n-k+1]

    def mode(self,t=0.,a=0.,original=False):
        """Find the first rightward crossing between successive k-blocks."""
        x,k = self.x,self.k
        f = LD(t if original else 0.)
        assert f in (0,.25) and 0 <= t < self.m
        t = LD(t)
        A,B = (self.aminus,self.bplus) if f else (self.mom,self.mom)
        R = (k-f+t)*self.mu+t*a
        j = int(np.searchsorted(B[:-1]+t*self.bridge,R))
        if j and R < A[j]+t*self.bridge[j-1]:
            # Crossing inside a bridge with k-1 unit interior weights.
            l,u = LD(x[j-1]), LD(x[j+k-1])
            rwt = (R-B[j-1]-t*(l+u))/(u-l)
            assert 0 <= rwt <= 1-f
            return l,u,'bridge'
        l,u = LD(x[j]),LD(x[j+k-1])
        target = R-t*(l+u)
        if target < A[j]:
            assert t
            l += (target-A[j])/t
            assert not j or l >= x[j-1]
            return l,u,'left'
        if target > B[j]:
            assert t
            u += (target-B[j])/t
            assert j == self.m or u <= x[j+k]
            return l,u,'right'
        return l,u,'tight'


def check(x,k,mode,t=0.,a=0.,original=False):
    """Independent interior/endpoint certificate using the returned roots only."""
    l,u,_ = mode
    assert np.isfinite(l+u) and l < u
    il,iu = np.searchsorted(x,[l,u])
    count = iu-il+int(iu < len(x) and x[iu]==u)
    assert k <= count <= k+2
    interior = x[(x>l)&(x<u)]
    m = k-t if original else k
    moment = (m+t)*np.mean(x,dtype=LD)-t*(l+u-a)
    free = m-len(interior)
    right = (moment-interior.sum(dtype=LD)-free*l)/(u-l)
    left = free-right
    err = max(0.,-left,-right,left-int(np.any(x==l)),right-int(np.any(x==u)))
    assert err < 5.e-10, (mode,err,left,right,t,a,m)
    return float(err)


def sanity():
    assert np.finfo(LD).eps <= 2e-19
    x = np.arange(10.,14.)
    fit = Blocks(x,2)
    assert fit.mode()[:2] == (11,12)
    for original in [True,False]:
        out = fit.mode(.25,0.,original)
        assert out[:2] != (11,12)
        check(x,2,out,.25,0.,original)
    # Integer and fractional knots, both one-sided extensions and reflections.
    for x in [np.arange(7.),np.array([-3.,-2.5,-2.,-.1,1.,4.,10.,21.])]:
        for k in range(2,len(x)):
            fit = Blocks(x,k)
            for t,a,orig in [(0.,0.,False)]+[(.25,a,b) for a in (-100.,0.,.25,7.,200.) for b in (True,False)]:
                out = fit.mode(t,a,orig)
                check(x,k,out,t,a,orig)
                reflected = Blocks(-x[::-1],k).mode(t,-a,orig)
                assert max(abs(out[j]+reflected[1-j]) for j in (0,1))<1e-12


def draw(key,law,n):
    u = np.random.Generator(np.random.PCG64(key)).random(n)
    x = quant(law,u)
    x.sort()
    return x


def summarize(law,li,n,N,stream):
    cfg = fits(n)
    k = 9*n//10
    out = np.empty((N,len(cfg),4))
    maxerr = 0.
    checks = 0
    for i in range(N):
        x = draw([31071963,stream,li,n,i],law,n)
        fit = Blocks(x,k)
        base = fit.mode()
        # Independent reconstruction is unnecessary for every large sample.
        if i < 200:
            maxerr = max(maxerr,check(x,k,base))
            checks += 1
        for j,(_,t,a,orig) in enumerate(cfg):
            mode = fit.mode(t,a,orig)
            if i < 200:
                maxerr = max(maxerr,check(x,k,mode,t,a,orig))
                checks += 1
            out[i,j] = (mode[0]-base[0],mode[1]-base[1],mode[2]!='bridge',
                        (mode[0]<x[0] or mode[1]>x[-1]))
    pop = analytic(law)
    dens = 1./np.array([qprime(law,pop['u']+p) for p in (0.,.90)])
    for j,(name,t,a,orig) in enumerate(cfg):
        delta = math.sqrt(n)*out[:,j,:2]
        tau = TAU if name in ('root','shift') else 0.
        limit = tau*(pop['mu']+a-pop['lo']-pop['hi'])/pop['width']
        z = delta*dens
        err = abs(z-limit).max(axis=1)
        same = (delta==0).all(axis=1)
        row = dict(law=law,n=n,N=N,arm=name,t=t,a=a,
                   same=np.mean(same),k_block=out[:,j,2].mean(),outside=out[:,j,3].mean(),
                   root_max_mean=abs(delta).max(axis=1).mean(),
                   root_max_q90=np.quantile(abs(delta).max(axis=1),.90),
                   root_max_mean_se=abs(delta).max(axis=1).std(ddof=1)/math.sqrt(N),
                   f_limit=limit,f_err_q50=np.median(err),f_err_q90=np.quantile(err,.90))
        for m,side in enumerate(('L','U')):
            row.update({side+'_root_limit':limit/dens[m],side+'_root_mean':delta[:,m].mean(),
                        side+'_root_se':delta[:,m].std(ddof=1)/math.sqrt(N),
                        side+'_f_mean':z[:,m].mean(), side+'_f_se':z[:,m].std(ddof=1)/math.sqrt(N)})
        row.update(checks=checks,weight_error_max=maxerr)
        yield row


def run(stream):
    sanity()
    buf = io.StringIO()
    writer = None
    for li,law in enumerate(LAWS,1):
        for n,N in SIZES:
            for row in summarize(law,li,n,20 if stream==803 else N,stream):
                if writer is None:
                    writer = csv.DictWriter(buf,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in row.items()})
            print(law,n,flush=True)
    return buf.getvalue()


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--smoke',action='store_true')
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    report = run(803 if args.smoke else 804)
    if not args.smoke:
        file = HERE/'shifts.csv'
        if args.verify:
            assert file.read_text()==report
        else:
            file.write_text(report)
