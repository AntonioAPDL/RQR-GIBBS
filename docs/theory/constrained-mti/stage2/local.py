"""Exploratory positive-contact transition. Run 'python local.py' in stage2.

Known strictly increasing quantile. Exact k-block scans at positive budgets.
Unconditional results across all draws. No fitted parameters or tuning.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr, owens_t

c, center = .5, .4
g, slope, H = 1.75, 1.25, 12.
seed0, R = 68122, 3000


def Q(u):
    t = u - center
    return t * (1 + 4*t*t)


def primitive(u):
    t = u - center
    return t*t*(.5+t*t)


mu = primitive(1.)-primitive(0.)
# With c = .5 the conditional variance term cancels.
sd = np.sqrt(quad(lambda u: (Q(u)-mu)**2, 0., 1.)[0])
rho = mu/sd


def predict(d):
    """d=0 denotes contact, d=inf denotes a fixed active gap."""
    if d == 0.:
        return 1., .5
    if np.isinf(d):
        # Corr uses the fixed budget, not the contact value.
        return .5, .25 + np.arcsin((mu-.1)/sd)/(2*np.pi)
    drift = H*d / (slope*np.sqrt(2.)*g)

    def integrand(a):
        t = (a/drift)**2
        z = slope*t/sd
        # Brownian argmin on [0,infinity), a = drift * sqrt(time).
        density = 4*(np.exp(-.5*a*a)/np.sqrt(2*np.pi) - a*ndtr(-a))
        joint = ndtr(z)*.5 + owens_t(z, rho/np.sqrt(1-rho*rho))
        return density*np.array([ndtr(z), joint, 1.])

    from scipy.integrate import quad_vec
    out, err = quad_vec(integrand, 0., 12., epsabs=1e-10)
    assert abs(out[2]-1.)<1e-9 and err<1e-8
    return tuple(out[:2])


def diagnostic(n):
    seed = seed0+n
    rng = np.random.default_rng(seed)
    k = n//2
    ds = [0., .30, .60, .90, np.inf]
    results = {d: [] for d in ds}
    size = max(1, 700_000//n)
    for start in range(0, R, size):
        r = min(size, R-start)
        # The n+1 uniform spacings have the normalized exponential law.
        u = rng.exponential(size=(r, n+1)).cumsum(axis=1)
        u = u[:, :-1]/u[:, -1, None]
        x = Q(u)
        sums = np.column_stack([np.zeros(r), x.cumsum(axis=1)])
        shifts = (sums[:, k:]-sums[:, :-k])/k - sums[:, -1, None]/n
        widths = x[:, k-1:]-x[:, :n-k+1]
        rows = np.arange(r)
        for d in ds:
            e = mu-(.1 if np.isinf(d) else d*n**(-.25))
            # Block shifts bracket 0. Their increments are at most
            # (Q(1)-Q(0))/k, smaller than 2e at every tested size.
            assert 2*e > (Q(1.)-Q(0.))/k
            allowed = np.abs(shifts)<=e
            assert allowed.any(axis=1).all()
            j = np.where(allowed, widths, np.inf).argmin(axis=1)
            u0, u1 = u[rows, j], u[rows, j+k-1]
            p = u1-u0
            D = (primitive(u1)-primitive(u0))/p-mu
            passed = np.abs(D)<=e
            inside = p>=c
            slack = np.sqrt(n)*(shifts[rows, j]+e)
            results[d].append(np.stack([inside, passed, passed & inside, slack], axis=1))
    for d in ds:
        mass, mean, joint, slack = np.vstack(results[d]).T
        target_mean, target_joint = predict(d)
        yield dict(n=n, k=k, seed=seed, reps=R, d=d if np.isfinite(d) else 'fixed',
                   allowance=mu-(.1 if np.isinf(d) else d*n**(-.25)),
                   mass=mass.mean(), mean_pass=mean.mean(), limit_mean=target_mean,
                   mcse_mean=mean.std(ddof=1)/np.sqrt(R),
                   joint=joint.mean(), limit_joint=target_joint,
                   mcse_joint=joint.std(ddof=1)/np.sqrt(R),
                   slack_median=np.median(slack))


if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w', newline='') as stream:
        writer = None
        for n in (1024, 16384, 262144):
            for row in diagnostic(n):
                if writer is None:
                    writer = csv.DictWriter(stream, fieldnames=row.keys(), lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                print(n, row['d'], row['mean_pass'], row['limit_mean'], flush=True)
