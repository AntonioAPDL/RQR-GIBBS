"""A fixed-target shortcut. Inputs A, B, c and eps must be declared before fitting."""
from fractions import Fraction
import numpy as np
from methods import select
from scan import required


def tolerance_interval(y, A, B, eps, c=.90, alpha=.05):
    """Return endpoints and the procedure used on one iid continuous sample.

    Numeric inputs defining the design are interpreted as decimal values.
    For a loose bound, spend all alpha on content. Otherwise use Nested.
    """
    x = np.sort(np.asarray(y, dtype=float), axis=None)
    if np.ndim(y) != 1 or len(x) < 2 or not np.isfinite(x).all() or np.any(np.diff(x) <= 0):
        raise ValueError("Supply one finite sample with distinct observations")
    if not np.isfinite([A, B, eps, c, alpha]).all() or not (
        A < B and A <= x[0] and x[-1] <= B and eps >= 0
        and .5 <= c < 1 and 1e-6 < alpha < 1
    ):
        raise ValueError("Invalid known support or design")
    a0, b0, e, target, risk = map(lambda z: Fraction(str(z)), (A, B, eps, c, alpha))
    if e >= (1 - target) * (b0 - a0):
        k = required(len(x), target, 1 - risk)
        if k is None:
            return A, B, 'support'
        widths = x[k-1:] - x[:len(x)-k+1]
        i = int(np.argmin(widths))
        return x[i], x[i+k-1], 'full-budget scan'
    lo, hi = select(x, A, B, eps, c, alpha, methods=('nested',))['nested']
    return lo.item(), hi.item(), 'nested' if (lo.item(), hi.item()) != (A, B) else 'support'


if __name__ == '__main__':
    from scan import confidence
    designs = [(50,90), (100,90), (100,95), (500,90), (500,95),
               (500,99), (1000,90), (1000,95), (1000,99)]
    rng = np.random.default_rng(607)
    print('n,c,full_count,half_count,full_confidence')
    for n, pct in designs:
        target = Fraction(pct, 100)
        k = required(n, target, '.95')
        half = required(n, target, '.975')
        assert confidence(n, k-1, target) < Fraction(95,100) <= confidence(n,k,target)
        x = np.sort(rng.beta(1,8,n))
        a,b,method = tolerance_interval(x,0,1,(100-pct)/100,pct/100)
        assert method == 'full-budget scan' and ((a<=x)&(x<=b)).sum()==k
        assert b-a == np.min(x[k-1:] - x[:n-k+1])
        print(f'{n},{pct/100:.2f},{k},{half or "infeasible"},{float(confidence(n,k,target)):.9f}')
    assert tolerance_interval(x[:100],0,1,.025)[2] != 'full-budget scan'
    assert tolerance_interval(x[:15],0,1,.10)[2] == 'support'
    assert tolerance_interval(3*x+2,2,5,.30)[2] == 'full-budget scan'
