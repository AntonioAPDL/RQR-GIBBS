"""Stage 6 Gaussian shift decision checks. No Monte Carlo or fitted models."""
from argparse import ArgumentParser
from math import exp, log1p, sqrt
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from numpy.polynomial.legendre import leggauss
from scipy.optimize import linprog, brentq
from scipy.special import ndtr
from scipy.sparse import csr_matrix, eye, kron, vstack, hstack

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "stage4-implementation/theory"))
from limits import GAMMA, Z, T0, phi, scale, DISTS, orthant, integrate


def cdf(x, y, rho, nodes=18):
    """Plackett integration between independence and correlation rho."""
    x, y = np.broadcast_arrays(x, y)
    a, b = np.clip(x, -12., 12.), np.clip(y, -12., 12.)
    out = ndtr(x)*ndtr(y)
    knots, weights = leggauss(nodes)
    for r, weight in zip((1+knots)*rho/2, weights*rho/2):
        den = 1-r*r
        out += weight/(2*np.pi*sqrt(den))*np.exp(-(a*a-2*r*a*b+b*b)/(2*den))
    return out


def verify_cdf(rho):
    for x in (-4., -.1, .2, Z, 8.):
        for y in (-3., .05, 1., T0, 7.):
            u = integrate(lambda z: phi(z)*ndtr((y-rho*z)/sqrt(1-rho*rho)), -13., x)
            assert abs(cdf(x,y,rho)-u) < 5e-13


def law_grid(h, x, y, t, rho):
    """Return shift by cell by action matrices of success mass and cost."""
    a = x[None, :, None, None]-h[:, 0, None, None, None]
    b = y[None, None, :, None]-h[:, 1, None, None, None]
    a = np.minimum(a, np.r_[np.full(len(t), Z), np.inf])
    b = np.minimum(b, np.r_[t, np.inf])
    d = np.diff(np.diff(cdf(a,b,rho),axis=1),axis=2)
    assert d.min()>-1e-13
    d = np.maximum(0., d.reshape(len(h), -1, len(t)+1))
    p, mass = d[:, :, :-1], d[:, :, -1:]
    assert np.allclose(mass.sum(axis=1), 1., rtol=0., atol=1e-12)
    assert np.max(p-mass) < 1e-12
    assert np.max(np.abs(p.sum(axis=1)-cdf(Z,t,rho))) < 2e-12
    return p, mass*t


def solve(q, w):
    """Solve primal and separately specified dual, test primal and dual witnesses."""
    n, k, m = q.shape
    q, w = (csr_matrix(z.reshape(n,k*m)) for z in (q,w))
    groups = kron(eye(k),np.ones((1,m)),format="csr")
    zero, one = np.zeros((n,1)), np.ones((n,1))
    opts = dict(primal_feasibility_tolerance=1e-9, dual_feasibility_tolerance=1e-9)
    p = linprog(np.r_[np.zeros(k*m),1.],
                A_ub=vstack((hstack((-q,zero)),hstack((w,-one)))),
                b_ub=np.repeat([-GAMMA,0.],n),
                A_eq=hstack((groups,np.zeros((k,1)))), b_eq=np.ones(k),
                method="highs-ds", options=opts)
    # The dual maximizes gamma*sum(lambda)+sum(u) over alpha,lambda,u.
    d = linprog(-np.repeat([0.,GAMMA,1.], [n,n,k]),
                A_ub=hstack((-w.T,q.T,groups.T)), b_ub=np.zeros(k*m),
                A_eq=np.r_[np.ones(n),np.zeros(n+k)][None,:], b_eq=[1.],
                bounds=[(0,None)]*(2*n)+[(None,None)]*k,
                method="highs-ipm", options=opts)
    assert p.success and d.success, (p.message,d.message)
    pi = p.x[:-1]
    alpha, lam, u = d.x[:n], d.x[n:2*n], d.x[2*n:]
    adj = w.T@alpha - q.T@lam
    lower = float(GAMMA*lam.sum()+adj.reshape(k,m).min(axis=1).sum())
    J, W = q@pi, w@pi
    err = max(abs(p.fun+d.fun), abs(p.fun-lower), abs(alpha.sum()-1.),
              GAMMA-J.min(), abs(p.fun-W.max()), np.max(abs(groups@pi-1.)),
              -pi.min(), -alpha.min(), -lam.min(), np.max(groups.T@u-adj))
    assert err < 2e-7, err
    return pi.reshape(k,m),p.fun,err


def shifts(rho, tau, label):
    # Fixed observation partition throughout. Cuts at zero-shift success boundaries.
    t = np.sort(np.r_[np.arange(0.,3.01,.25),tau])
    x = np.r_[-np.inf,-2.,0.,1.,2.,Z,3.,4.,np.inf]
    y = np.unique(np.r_[-np.inf,np.arange(-4.,5.,.5),t,np.inf])
    levels = np.arange(-2.,2.01,.5)
    h = np.array([(a,b) for a in levels for b in levels])
    p,w = law_grid(h,x,y,t,rho)
    between = np.array([(0.,b) for b in np.arange(-1.75,2.,.5)])
    off_success,_ = law_grid(between,x,y,t,rho)
    # One cell reduces the LP to deciding independently of the data.
    _,fixed,err = solve(p.sum(1,keepdims=True),w.sum(1,keepdims=True))
    assert abs(fixed-tau)<1e-8
    out=[]
    previous = 0.
    for name, keep in [
        ("origin", [0]), ("unit", [-1,0,1]), ("wide", [-2,-1,0,1,2]),
        ("dense", levels)
    ]:
        key=np.isin(h,keep).all(1)
        pi, val, err = solve(p[key],w[key])
        rates = np.einsum("hka,ka->h", p,pi)
        checks = np.einsum("hka,ka->h", off_success,pi)
        costs = np.einsum("hka,ka->h", w,pi)
        assert previous-2e-7 <= val <= tau+2e-7
        assert abs(costs[key].max()-val)<2e-7
        if name=="origin":
            # Exact cell labels for h=0. Round each positive oracle price up.
            paid=t[t<=tau]
            exact = np.diff(cdf(Z,paid,rho)) @ paid[1:]
            assert abs(exact-val)<1e-8
        out.append(dict(law=label,grid=name,points=int(key.sum()),cells=len(pi),
                        actions=len(t),minimum_max_cost=val,constant=tau,
                        min_in_grid=rates[key].min(),min_all_81=rates.min(),
                        min_between=checks.min(),primal_dual_check=err))
        previous=val
    return out


def diffuse(tau, rho, label):
    # TV of dependence from independence after averaging the Gaussian shifts.
    res=[]
    earlier=0.
    for a in (.5,1.,2.,5.,10.,50.,100.,1000.,10000.):
        r=1/sqrt(1+a*a)
        ell=-log1p(-r*r)
        tv=r/(2*(1-r))*exp(-ell/r)
        # Independently evaluate P(log L<=0) and Q(log L<=0) by quadrature.
        def prob(b,c):
            return integrate(lambda u:exp(-u-(ell+b*u)/c),0,np.inf)
        direct=prob(r/(1+r),r/(1-r))-prob(r,r)
        assert abs(direct-tv)<5e-13
        assert 0<tv<sqrt(ell/2)
        required=GAMMA-tv
        low=0. if required<=orthant(0.,rho) else brentq(
            lambda t:orthant(t,rho)-required,0.,tau)
        assert earlier<=low<tau
        earlier=low
        res.append(dict(law=label,prior_sd=a,tv=tv,lower_cost=low,upper_cost=tau))
    return res


def control(rho,tau,label):
    # The sign in Z is oriented so larger values require larger cost.
    # h_z shifts the observable second coordinate. h_x is fixed at zero.
    g=lambda t:orthant(t,rho)
    slope=lambda t:phi(t)*ndtr((Z-rho*t)/sqrt(1-rho*rho))
    exact=integrate(lambda t:t*slope(t),0,tau)
    assert abs(exact-(tau*GAMMA-integrate(g,0,tau)))<1e-10
    pad=.125
    rows=[]
    for b in (-.25,0.,.25):
        # T=(Y_z+pad)1{-pad<Y_z<=tau}. The gap to Z on that interval is b+pad.
        lo,hi=-pad-b,tau-b
        c=phi(lo)-phi(hi)+(pad+b)*(ndtr(hi)-ndtr(lo))
        assert abs(c-integrate(lambda u:(u+pad+b)*phi(u),lo,hi))<1e-12
        good=g(0.) if b+pad<0 else g(max(0.,hi))
        if b==0.:
            assert abs(good-GAMMA)<1e-11 and exact<c<tau
        else:
            assert good<GAMMA
        rows.append(dict(law=label,shift_Z=b,constant_cost=tau,
                         constant_success=g(tau),oracle_cost=exact,oracle_success=g(tau),
                         anchored_cost=c,anchored_success=good))
    return rows


def run(write):
    if not __debug__:
        raise RuntimeError('Run without -O')
    data=dict(shifts=[],diffuse=[],controls=[])
    for label in ('LN','Matched'):
        _,rho,_=scale(DISTS[label])
        verify_cdf(rho)
        tau=brentq(lambda t:orthant(t,rho)-GAMMA,0,T0)
        assert tau<Z
        data['controls'].extend(control(rho,tau,label))
        data['diffuse'].extend(diffuse(tau,rho,label))
        data['shifts'].extend(shifts(rho,tau,label))
    for tab,rows in data.items():
        df=pd.DataFrame(rows)
        path=HERE/(tab+'.csv')
        if write:
            df.to_csv(path,index=False,float_format='%.11g')
        # Different optimal primal witnesses may behave differently under
        # unused shifts. Only compare their on-constraint properties.
        out_of_grid = ["min_all_81","min_between"] if tab == "shifts" else []
        pd.testing.assert_frame_equal(df.drop(columns=out_of_grid),
                                      pd.read_csv(path).drop(columns=out_of_grid),
                                      check_exact=False,
                                      rtol=1e-8,atol=2e-7)
    print('Gaussian controls, diffuse-prior lower bounds and 10 paired LPs verified.')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--write',action='store_true')
    run(parser.parse_args().write)
