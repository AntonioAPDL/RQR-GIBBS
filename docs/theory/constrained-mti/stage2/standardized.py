"""Stage 2 diagnostic for a population-SD target. Run with Python 3 in this folder.

Uses unmodified Stage 1 count routines and the vectorized, distinct-continuous
integer selector from revision. No exact boundary test is inferred from floats.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import lomax

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / d) for d in ("revision", "stage1")]
from laws import law
from fractional import solve
from scan_limit import calibration, required, bvn

C, ETA, LEVEL = 0.9, 0.1, 0.95
Z, COMMON = calibration(C, 0.0)[1::2]
PROB_SD = np.sqrt(C * (1 - C))


def distribution(key):
    if key != "LOMAX":
        return law(key)
    alpha = 3.2
    f = lomax(alpha)
    # Integral of the positive-part survival minus x * survival at x.
    def first(x):
        return (1 - (1+x)**(1-alpha))/(alpha-1) - x*(1+x)**(-alpha)
    return f, f.cdf, first, f.mean(), f.std()


def active_moments(key):
    """Check strict activity for three decreasing or unimodal densities.
    Evaluate the variance by analytic full moments and local quadrature.
    """
    f, _, first, mu, sd = distribution(key)
    def error(u):
        l, h = f.ppf([u, u+C])
        return (first(h)-first(l))/C - mu + ETA*sd
    lo, hi = 1.e-11, 1-C-1.e-11
    assert error(lo) < 0 < error(hi)
    u = brentq(error, lo, hi, xtol=1e-14)
    a, b = f.ppf([u, u+C])
    assert f.pdf(a) > f.pdf(b)  # positive derivative, d=-e
    if key == "LOMAX":
        print(key, "active", u, "infinite fourth moment")
        return
    from scipy.integrate import quad
    d = -ETA*sd
    m = mu + d
    vin = quad(lambda y: (y-m)**2*f.pdf(y), a, b, epsabs=1e-13)[0]/C
    var_d = sd**2 + (1/C-2)*vin
    skew, excess = f.stats(moments="sk")
    var_s = (excess+2)*sd**2/4
    in3 = quad(lambda y: (y-m)*(y-mu)**2*f.pdf(y), a, b, epsabs=1e-13)[0]/C
    cov_ds = (in3-skew*sd**3)/(2*sd)
    # s=+1 hence phi=psi_D + ETA psi_sigma
    sd_phi = np.sqrt(var_d + ETA**2*var_s + 2*ETA*cov_ds)
    rho = C*ETA*(sd**2 + vin + d*d)/(2*sd*PROB_SD*sd_phi)
    assert 0 < rho < 1
    joint = bvn(Z, COMMON*np.sqrt(var_d)/sd_phi, rho)
    # Independent cross-check by quadrature in latent normal coordinates
    # or directly in the beta/exponential response coordinate.
    if key == "LN":
        from scipy.stats import norm
        trans, density = lambda t: np.exp(1.25*t), norm.pdf
        cuts = [-17., np.log(a)/1.25, np.log(b)/1.25, 17.]
    else:
        trans, density = lambda t: t, f.pdf
        cuts = [0., a, b, f.support()[1]]

    def check(t, j, second):
        y = trans(t)
        score = j*(y-m)/C - (y-mu) + ETA*((y-mu)**2-sd**2)/(2*sd)
        return score*(score if second else j-C)*density(t)

    for second, expected in ((False, rho*PROB_SD*sd_phi), (True, sd_phi**2)):
        val = sum(quad(check, l, h, args=(j, second), epsabs=1e-12)[0]
                  for j, l, h in zip((0,1,0), cuts[:-1], cuts[1:]))
        np.testing.assert_allclose(val, expected, rtol=1e-7)
    print(key, "active", u, "sD/sigma, sPhi/sigma, rho, naive limit",
          np.sqrt(var_d)/sd, sd_phi/sd, rho, joint, flush=True)


def scores(x, h, k):
    """Clip h for scale only. Keep raw x for every interval and mean."""
    sd = h.std(axis=1)
    l, u, _, _, ok = solve(x, k, ETA*sd)
    assert ok.all()
    j = (x >= l[:, None]) & (x <= u[:, None])
    p = j.mean(1)
    avg = (x*j).sum(1)/j.sum(1)
    d = avg - x.mean(1)
    psi_d = j*(x-avg[:,None])/p[:,None] - (x-x.mean(1,keepdims=True))
    psi_s = ((h-h.mean(1,keepdims=True))**2 - sd[:,None]**2)/(2*sd[:,None])
    phi = ETA*psi_s - np.where(d >= 0, 1., -1.)[:,None]*psi_d
    scale = phi.std(1)
    r = (phi*(j-p[:,None])).mean(1)/(scale*np.sqrt(p*(1-p)))
    return sd, psi_d.std(1), scale, np.clip(r, 0., 0.999)


def experiment(key, n, k, reps, seed, grid, vals):
    rng = np.random.default_rng(seed)
    f, F, first, mu, sd = distribution(key)
    records = []
    for offset in range(0, reps, 64):
        x = np.sort(f.rvs(size=(min(64,reps-offset),n), random_state=rng), axis=1)
        q1, md, q3 = np.quantile(x, [.25, .5, .75], axis=1)
        radius = n**.25*(q3-q1)
        h = np.clip(x, (md-radius)[:,None], (md+radius)[:,None])
        s, dv, v, rho = scores(x, x, k)
        w, _, t, rh = scores(x, h, k)
        h4 = np.clip(x, (md-4*radius)[:,None], (md+4*radius)[:,None])
        w4, _, t4, _ = scores(x, h4, k)
        methods = [
            ("ignore_SD_error", s, dv, COMMON),
            ("raw_common", s, v, COMMON),
            ("raw_plugin", s, v, np.interp(rho, grid, vals)),
            ("cap_common", w, t, COMMON),
            ("cap4_common", w4, t4, COMMON),
            ("cap_plugin", w, t, np.interp(rh, grid, vals))]
        for method, estimate, se, mult in methods:
            budget = ETA*estimate - mult*se/np.sqrt(n)
            l, u, _, _, ok = solve(x, k, np.maximum(0, budget))
            assert ok.all()
            p = F(u)-F(l)
            d = (first(u)-first(l))/p - mu
            joint = ((p >= C) & (np.abs(d) <= ETA*sd)).astype(float)
            records.append(pd.DataFrame(dict(method=method, rep=offset+np.arange(len(x)),
                estimate=estimate/sd, influence=se/sd, clipped=budget<=0,
                mass=p>=C, meanpass=np.abs(d)<=ETA*sd, joint=joint, width=(u-l)/sd)))
    d = pd.concat(records, ignore_index=True)
    ref = d[d.method == "raw_common"].set_index("rep")
    d["VsRaw"] = d.joint - d.rep.map(ref.joint)
    d["widthVsRaw"] = d.width - d.rep.map(ref.width)
    for label, v in d.groupby("method"):
        yield dict(law=key, n=n, k=k, reps=reps, seed=seed, method=label,
                   median_estimate=v.estimate.median(), median_influence=v.influence.median(),
                   clipped=v.clipped.mean(), mass=v.mass.mean(), meanpass=v.meanpass.mean(),
                   joint=v.joint.mean(), se=v.joint.sem(), width=v.width.mean(),
                   delta_joint=v.VsRaw.mean(), se_delta=v.VsRaw.sem(),
                   delta_width=v.widthVsRaw.mean(), se_delta_w=v.widthVsRaw.sem())


if __name__ == "__main__":
    keys = ["B18", "EXP", "LN", "LOMAX"]
    for key in keys:
        active_moments(key)
    grid = np.linspace(0, .999, 201)
    vals = [brentq(lambda t: bvn(Z,t,r)-LEVEL, 1., 3.) for r in grid]
    rows = []
    for n in (500, 5000):
        k = required(n, ".9")
        for i,key in enumerate(keys):
            rows.extend(experiment(key, n, k, 4096, 23030479 + 10000*i + n, grid, vals))
            print(key,n,flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(Path(__file__).with_suffix(".csv"), index=False, float_format="%.10g")
    print(df.round(5).to_string(index=False))
