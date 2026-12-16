"""Paired diagnostic of the lower active case. Run python diagnostic.py.
No fit is evaluated on empirical mass or observed conditional displacement.
"""
import sys
from math import comb, factorial
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtr, ndtri, gammainc
from scipy.stats import beta
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ('revision', 'stage1')]
from fractional import solve
from scan_limit import calibration, bvn, required

C = .90
REPS = 10000
BATCH = 100
SEED = 29183740
GRID = np.linspace(0, .9999, 101)
Z = calibration(C, 0.)[1]
T = np.array([brentq(lambda t: bvn(Z, t, r) - .95, 1., 3.) for r in GRID])


class Law:
    """Exp(1) if h=0, otherwise exp(h Z) conditional on Z<t, Z standard normal."""

    def __init__(self, h=0., t=np.inf):
        self.h, self.t = h, t
        m, m2, m3, m4 = ([np.exp((r*h)**2/2) * ndtr(t-r*h)/ndtr(t)
                            for r in range(1, 5)] if h else [1., 2., 6., 24.])
        self.mu, self.sd = m, np.sqrt(m2-m*m)
        self.skew = (m3-3*m*m2+2*m**3)/self.sd**3
        self.kurt = (m4-4*m*m3+6*m*m*m2-3*m**4)/self.sd**4
        self.e = .1*self.sd

    def q(self, u):
        if self.h:
            return np.exp(self.h * ndtri(u*ndtr(self.t)))
        return -np.log1p(-u)

    def cdf(self, y):
        if self.h:
            return ndtr(np.log(y)/self.h)/ndtr(self.t)
        return -np.expm1(-y)

    def m(self, y, r=1):
        if self.h:
            return np.exp((r*self.h)**2/2)*ndtr(np.minimum(np.log(y)/self.h, self.t)-r*self.h)/ndtr(self.t)
        if r == 1:
            return 1-(1+y)*np.exp(-y)
        if r == 2:
            return 2-(2+2*y+y*y)*np.exp(-y)
        return factorial(r)*gammainc(r+1, y)

    def score_moment(self, star, r):
        """Population raw moment of the standardized frozen displacement score."""
        a, b, s = star
        total = 0.
        for j in range(r+1):
            full = self.m(np.inf, j) if self.h or j > 2 else factorial(j)
            inside = self.m(b, j)-self.m(a, j)
            outside_coef = (-1)**j*self.mu**(r-j)
            inside_coef = (1/C-1)**j*(self.mu-(self.mu-self.e)/C)**(r-j)
            total += comb(r, j)*(outside_coef*(full-inside)+inside_coef*inside)
        return total/s**r

    def oracle(self, p):
        """At the lower constraint, verify width increases throughout feasibility."""
        def diff(u):
            return (self.m(self.q(u+p))-self.m(self.q(u)))/p-self.mu+self.e
        u = brentq(diff, 1e-12, 1-p-1e-12, xtol=1e-14)
        a, b = self.q(u), self.q(u+p)
        # W' = 1/f(b)-1/f(a). Lognormal width increases on all starts
        # above this u since log(a)+log(b)+2 h^2 is positive and increasing.
        assert not self.h or np.log(a)+np.log(b)+2*self.h**2 > 0
        assert abs(diff(u)) < 1e-9
        inside = (self.m(b, 2)-self.m(a, 2))/p-(self.mu-self.e)**2
        return a, b, np.sqrt(self.sd**2+(1/p-2)*inside)


class Blocks:
    """Rows of sorted distinct observations, integer k and nonnegative margins."""

    def __init__(self, x, k):
        self.x, self.k = x, k
        self.row = np.arange(len(x))
        self.prefix = np.c_[np.zeros(len(x)), x.cumsum(1)]
        self.center = self.prefix[:, -1]/x.shape[1]
        self.d = (self.prefix[:, k:]-self.prefix[:, :-k])/k-self.center[:, None]
        self.w = x[:, k-1:]-x[:, :x.shape[1]-k+1]

    def fit(self, e, first=False):
        ok = np.abs(self.d) <= np.broadcast_to(e, len(self.x))[:, None]
        first_idx = ok.argmax(1)
        idx = first_idx if first else np.where(ok, self.w, np.inf).argmin(1)
        frac = ~ok.any(1)
        j = np.where(frac, (self.d < 0).sum(1)-1, idx)
        end = j+self.k-1+frac
        assert (j >= 0).all() and (end < self.x.shape[1]).all()
        d = ((self.prefix[self.row, end+1]-self.prefix[self.row, j]) /
             (self.k+frac)-self.center)
        return self.x[self.row, j], self.x[self.row, end], d, frac, np.where(frac, 0, idx-first_idx)

    def pilot(self, e):
        a, b, d, _, _ = self.fit(e)
        j = (self.x >= a[:, None]) & (self.x <= b[:, None])
        res = self.x-self.center[:, None]
        score = j*(res-d[:, None])/j.mean(1, keepdims=True)-res
        return score.std(1), d


def batch(x, law, k, star, sq, check, independent):
    n = x.shape[1]
    v = Blocks(x, k)
    imp, d = v.pilot(law.e)
    pilot_c = Blocks(x, round(C*n)).pilot(law.e)[0]
    r = np.clip(C*abs(d)/(np.sqrt(C*(1-C))*imp), 0., 1-1/n)
    a0, b0, s = star
    inside = (x >= a0) & (x <= b0)
    psi = inside*(x-law.mu+law.e)/C-(x-law.mu)
    frozen = psi.std(1)
    zpsi = psi.sum(1)/np.sqrt(n)
    zs = (inside.sum(1)-n*C)/np.sqrt(n*C*(1-C))
    target_z = (k-n*C)/np.sqrt(n*C*(1-C))
    # These are interventions within one replication, not independent designs.
    options = {'raw': 0., 'common': T[0]*imp, 'plugin': np.interp(r, GRID, T)*imp,
               'first': T[0]*imp, 'pilot_c': T[0]*pilot_c,
               'frozen': T[0]*frozen, 'oracle_c': T[0]*s, 'oracle_q': T[0]*sq,
               'sample_sd': T[0]*x.std(1), 'independent': T[0]*independent}
    info = dict(scale=imp/s, frac_fixed=frozen/s, frac_c=pilot_c/s,
                lower_z=zpsi/s, studentized=zpsi/frozen, maxcdf=law.cdf(x[:, -1])**n,
                lmass=zs <= target_z,
                loracle=(zpsi <= T[0]*s) & (zs <= target_z),
                lstudent=(zpsi <= T[0]*frozen) & (zs <= target_z),
                lplug=(zpsi <= T[0]*imp) & (zs <= target_z))
    for name, adjustment in options.items():
        budget = law.e-adjustment/np.sqrt(n)
        e = np.maximum(budget, 0.)
        a, b, _, frac, gap = v.fit(e, first=name == 'first')
        if check and name != 'first':
            x1, x2, _, _, valid = solve(x, k, e)
            assert valid.all() and np.array_equal(a, x1) and np.array_equal(b, x2)
        p = law.cdf(b)-law.cdf(a)
        D = (law.m(b)-law.m(a))/p-law.mu
        assert (p > 0).all()
        info[name+'_p'] = p >= C
        info[name+'_lo'] = D < -law.e
        info[name+'_hi'] = D > law.e
        info[name+'_j'] = (abs(D) <= law.e) & (p >= C)
        info[name+'_w'] = (b-a)/law.sd
        info[name+'_clip'] = budget <= 0
        info[name+'_frac'] = frac
        info[name+'_different'] = gap > 0
        info[name+'_gap'] = gap
    return pd.DataFrame(info), list(options)


def summarize(data, methods, law, star, sq, meta):
    assert len(data) == REPS
    rows = []
    for name in methods:
        cols = {key: data[name+'_'+key] for key in
                ('p', 'lo', 'hi', 'j', 'w', 'clip', 'frac', 'different', 'gap')}
        l, h, j, w = [cols[key] for key in ('lo', 'hi', 'j', 'w')]
        dj, dw = j.astype(int)-data.common_j.astype(int), w-data.common_w
        lo = beta.ppf(.025, j.sum(), (~j).sum()+1) if j.any() else 0.
        hi = beta.ppf(.975, j.sum()+1, (~j).sum()) if (~j).any() else 1.
        rows.append(dict(**meta, method=name, joint=j.mean(), lo95=lo, hi95=hi,
                         mass=cols['p'].mean(), mean_pass=1-l.mean()-h.mean(),
                         too_low=l.mean(), too_high=h.mean(), width=w.mean(),
                         width_se=w.sem(), med_width=w.median(), width99=w.quantile(.99),
                         clipped=cols['clip'].mean(), fractional=cols['frac'].mean(),
                         gap_rate=cols['different'].mean(), mean_gap=cols['gap'].mean(),
                         d_joint=dj.mean(), se_d_joint=dj.sem(), d_width=dw.mean(), se_d_width=dw.sem(),
                         gain=(dj > 0).mean(), loss=(dj < 0).mean()))
    a, b, s = star
    d = data
    summary = dict(**meta, logsd=law.h, trunc_z=law.t, skew=law.skew, kurtosis=law.kurt,
                   a=a, b=b, true_scale=s/law.sd, scale_q=sq/law.sd,
                   score_skew=law.score_moment(star, 3), score_kurtosis=law.score_moment(star, 4),
                   avg_scale_ratio=d.scale.mean(), med_scale_ratio=d.scale.median(),
                   frozen_ratio=d.frac_fixed.mean(), pilot_c_ratio=d.frac_c.mean(),
                   mass_linear=d.lmass.mean(), oracle_linear=d.loracle.mean(),
                   frozen_linear=d.lstudent.mean(), fitted_linear=d.lplug.mean(),
                   z95=d.lower_z.quantile(.95), studentized95=d.studentized.quantile(.95),
                   scale_score_corr=d.scale.corr(d.lower_z))
    groups = []
    for key, mask in [('clipped', d.common_clip), ('positive', ~d.common_clip),
                      ('bottom10', d.maxcdf < .1), ('middle80', d.maxcdf.between(.1, .9)),
                      ('top10', d.maxcdf > .9), ('below', d.common_lo), ('above', d.common_hi)]:
        g = d[mask]
        groups.append(dict(**meta, group=key, size=len(g), med_scale_ratio=g.scale.median(),
                           mean_scale_ratio=g.scale.mean(), mean_score=g.lower_z.mean(),
                           clipped=g.common_clip.mean(), joint=g.common_j.mean(), too_low=g.common_lo.mean(),
                           too_high=g.common_hi.mean(), oracle=g.oracle_c_j.mean(),
                           width=g.common_w.mean()))
    return rows, summary, groups


def run():
    ln = Law(1.25)
    h = brentq(lambda v: Law(v, 3.5).skew-ln.skew, 1.25, 2.)
    laws = {'LN': ln, 'Matched': Law(h, 3.5), 'LNlight': Law(.65), 'EXP': Law()}
    rows, summary, groups = [], [], []
    assert REPS % BATCH == 0
    for n in [500, 2000, 5000]:
        k = required(n, C)
        for key, law in laws.items():
            star = law.oracle(C)
            assert abs(law.score_moment(star, 1)) < 1.e-9
            assert abs(law.score_moment(star, 2)-1) < 1.e-9
            sq = law.oracle(k/n)[2]
            seed = SEED+n
            rng = np.random.default_rng(seed)  # common uniforms within n
            aux = np.random.default_rng(seed+1000000)
            frames = []
            for rep in range(0, REPS, BATCH):
                x = law.q(np.sort(rng.random((BATCH, n)), axis=1))
                assert (np.diff(x) > 0).all()
                # Independent pilot of the same size as a diagnostic only.
                x_aux = law.q(np.sort(aux.random((BATCH, n)), axis=1))
                independent = Blocks(x_aux, k).pilot(law.e)[0]
                frame, methods = batch(x, law, k, star, sq, rep == 0, independent)
                frames.append(frame)
            ans, line, parts = summarize(pd.concat(frames), methods, law, star, sq,
                                         dict(law=key, n=n, k=k, seed=seed, reps=REPS))
            print(n, k, key, [(r['method'], float(r['joint'])) for r in ans], flush=True)
            rows.extend(ans)
            summary.append(line)
            groups.extend(parts)
    for tag, record in [('results', rows), ('linear', summary), ('groups', groups)]:
        pd.DataFrame(record).to_csv(HERE/('diagnostic_'+tag+'.csv'), index=False, float_format='%.10g')


if __name__ == '__main__':
    run()
