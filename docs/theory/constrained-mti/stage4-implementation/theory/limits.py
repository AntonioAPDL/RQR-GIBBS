"""Evaluate the Stage 4 pointwise limits and no-component stress bounds.

Run python limits.py to check both small tables. Use --write to regenerate them.
No artificial randomness enters this calculation.
"""
import argparse
from math import ceil, exp, log, pi, sqrt
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import betainc, betaincc, ndtr, ndtri, owens_t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "stage3/pilot"))
from model import C, DISTS, T0, Z, old

GAMMA = .95
P_STAR = GAMMA / ndtr(Z)
BS = (399, 1999)


def phi(x):
    return exp(-x*x/2) / sqrt(2*pi)


def integrate(f, a, b):
    value, err = quad(f, a, b, epsabs=2e-12, epsrel=2e-12, limit=150)
    assert err < 1e-9
    return value


def orthant(t, r):
    """Conditional Gaussian integral valid for both positive and negative t."""
    h = sqrt(1-r*r)
    return integrate(lambda x: phi(x)*ndtr((t-r*x)/h), -13, Z)


def order(B):
    rank = ceil((B+1)*P_STAR)
    assert 1 <= rank <= B
    return rank, B+1-rank


def finite_B_delta(B, r, shift=0.):
    """Survival integral for the improvement in the limiting joint probability."""
    j, b = order(B)
    def integrand(t):
        return phi(t-shift)*ndtr((Z-r*(t-shift))/sqrt(1-r*r))*betaincc(j,b,ndtr(t))
    return integrate(integrand, T0, 10.)


def mean_excess(B):
    j, b = order(B)
    return integrate(lambda t: betaincc(j,b,ndtr(t)), T0, 10.)


def slope(law, y):
    # dQ/dp evaluated at p=F(y)
    if not law.h:
        return exp(y)
    return law.h*y*ndtr(law.t)/phi(log(y)/law.h)


def scale(law):
    a, b, v = law.oracle(C)
    # Check strict lower activity and variance by direct conditional integration.
    assert 0 < law.cdf(a) < law.cdf(b) < 1
    assert abs(law.cdf(b)-law.cdf(a)-C) < 1e-12
    m = law.mu-law.e
    var = integrate(lambda y: (y-m)**2/slope(law, y), a,b)/C
    assert abs(v*v - (law.sd**2-(2-1/C)*var)) < 2e-10*law.sd**2
    Wd = C*(slope(law,b)-slope(law,a))/(b-a)
    assert Wd > 0
    r = C*law.e / (sqrt(C*(1-C))*v)
    return v, r, Wd


def limits():
    rows = []
    for key,law in DISTS.items():
        v, r, wd = scale(law)
        h = v/law.sd
        common = orthant(T0, r)
        t_exact = brentq(lambda t: orthant(t,r)-GAMMA, 0., T0)
        sd_ratio = sqrt(1-h*h*(1-(t_exact/T0)**2))
        def perturbed(ratio):
            return orthant(T0*sqrt(max(0., 1+(ratio**2-1)/h**2)), r)
        assert abs(perturbed(sd_ratio)-GAMMA) < 2e-12
        assert perturbed(.90) < GAMMA < common < perturbed(1.1)
        row = dict(law=key, v_over_sd=h, rho=r, strict_width_derivative=wd,
                   common=common, min_external_sd_ratio=sd_ratio,
                   external_090=perturbed(.9), external_110=perturbed(1.1),
                   sd_as_upper=orthant(T0/h,r))
        for B in BS:
            # Compare survival calculation with independent beta integration in u.
            j,b = order(B)
            def beta_average(t):
                u = ndtr(t)
                f = ((ndtr(Z)+ndtr(t))/2
                     -owens_t(Z, (t/Z-r)/sqrt(1-r*r))
                     -owens_t(t, (Z/t-r)/sqrt(1-r*r)))
                # log beta density avoids overflow at B=1999
                from scipy.special import betaln
                return f*exp((j-1)*log(u)+(b-1)*log(ndtr(-t))-betaln(j,b))*phi(t)
            alt = common*betainc(j,b,P_STAR)+integrate(beta_average, T0, 8.)
            value = common + finite_B_delta(B,r)
            assert common < value < ndtr(Z) and abs(alt-value) < 2e-10
            row[f"floor_{B}"] = betainc(j,b,P_STAR)
            row[f"joint_{B}"] = value
            row[f"width_coefficient_{B}"] = wd*h*mean_excess(B)
        rows.append(row)
    return pd.DataFrame(rows)


def rare():
    rows=[]
    for label,lam,M,divisor in [('unit_variance',1.,2.,sqrt(5)),('large_variance',2.92,100.,1.)]:
        law = old.Law()
        law.e = .1*divisor
        v,r,_ = scale(law)
        sigma = sqrt(1+lam*M*M)
        shift = lam*M/v
        no_bump = exp(-lam)
        threshold = T0*sqrt(v*v+lam*M*M)/v-shift
        low = T0*sigma/v-shift
        common = orthant(T0-shift,r)
        row = dict(law=label,lam=lam,M=M,divisor=divisor,sd=sigma/divisor,
                   base_v=v,rho=r,no_bump=no_bump,shift=shift,
                   common_conditional=common, common_failure_bound=no_bump*(1-common),
                   anchor_threshold=threshold,anchor_conditional=orthant(threshold,r),
                   anchor_failure_bound=no_bump*(1-orthant(threshold,r)),
                   upper_threshold=low,upper_failure_bound=no_bump*(1-orthant(low,r)))
        for B in BS:
            value = common + finite_B_delta(B,r,shift)
            row[f"conditional_{B}"] = value
            row[f"failure_bound_{B}"] = no_bump*(1-value)
            assert row[f"failure_bound_{B}"] > .05
        if label=='large_variance':
            assert row['anchor_failure_bound'] >= row['upper_failure_bound'] > .0538
        rows.append(row)
    return pd.DataFrame(rows)


def lower_bump():
    # A=Exp(rate 1) - Exp(rate 9). X0 is A standardized.
    mu, sd = 8/9,sqrt(82)/9
    h = sqrt(1.9)
    def moments(u):
        if u < .1:
            x = log(10*u)/9
            return u*(x-1/9), u*((x-1/9)**2+1/81)
        x = -log((1-u)/.9)
        return mu-(1-u)*(x+1),mu*mu+sd*sd-(1-u)*((x+1)**2+1)
    def displacement(u):
        return ((moments(u+C)[0]-moments(u)[0])/C-mu)/sd
    assert displacement(.01)<-.1*h<displacement(.0999)
    u=brentq(lambda x: displacement(x)+.1*h,.01,.0999)
    a,a2=moments(u)
    b,b2=moments(u+C)
    S2=((b2-a2)/C-((b-a)/C)**2)/sd**2
    v=sqrt(1-(2-1/C)*S2)
    rho=.3*h/v
    return u,v,rho


def mixtures():
    # Conditional on j marks, then sum over Poisson weights.
    star=old.Law()
    star.e=.1*sqrt(5.)
    v,r,_=scale(star)
    u,v2,r2=lower_bump()
    print("Lower bump base rank, influence SD, correlation",u,v2,r2)
    rows=[]
    for label,lam,M,sign,v,r,j0 in [('high',1.,2.,1,v,r,0),('low',.1,3.,-1,v2,r2,1)]:
        for rule in ('common','anchor','upper'):
            weight=exp(-lam)
            total=0.
            prob=0.
            row=dict(law=label,rule=rule,lam=lam,M=M,v=v,rho=r,marks=j0)
            for j in range(32):
                if rule=='common':
                    scale_used=sqrt(v*v+j*M*M)
                elif rule=='anchor':
                    scale_used=sqrt(v*v+lam*M*M)
                else:
                    scale_used=sqrt(1+lam*M*M)
                t=(T0*scale_used+sign*(j-lam)*M)/v
                conditional=orthant(t,r)
                total+=weight*conditional
                prob+=weight
                if j==j0:
                    row.update(weight=weight,threshold=t,conditional=conditional,
                               failure_bound=weight*(1-conditional))
                weight*=lam/(j+1)
            assert abs(prob-1)<1e-13 and 0<total<1
            assert 1-total>=row['failure_bound']-1e-12
            if label=='low' and rule!='common':
                assert row['failure_bound']>.058
            row['joint_limit']=total
            rows.append(row)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    print("z, t0, percentile", Z, T0, P_STAR)
    for B in BS:
        print("B, rank, limiting multiplier mean excess", B, order(B)[0], mean_excess(B))
    for name, frame in [('limits',limits()),('rare',rare()),('mixtures',mixtures())]:
        path = HERE/f"{name}.csv"
        if args.write:
            frame.to_csv(path,float_format="%.12g",index=False)
        pd.testing.assert_frame_equal(frame, pd.read_csv(path), check_dtype=False,
                                      check_exact=False,rtol=1e-9,atol=1e-11)
        print(frame.to_string(index=False))


if __name__=="__main__":
    main()
