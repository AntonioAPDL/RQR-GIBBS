"""Independent checks on the serialized transfer summaries. No random draws."""
from pathlib import Path
from math import log
import sys
import numpy as np
import pandas as pd
from scipy.special import kl_div


def compare(a, b):
    np.testing.assert_allclose(a, b, atol=2e-10, rtol=1e-12)


def interval(x, lo, hi):
    assert ((0 <= lo) & (lo <= x) & (x <= hi) & (hi <= 1)).all()
    for endpoint, side in [(lo, -1), (hi, 1)]:
        keep = (endpoint > 0) & (endpoint < 1)
        def test(d):
            p = np.clip(x[keep] - side*d, 0., 1.)
            q = np.clip(endpoint[keep] + side*d, 0., 1.)
            return 2000 * (kl_div(p, q) + kl_div(1-p, 1-q)) - log(456/.05)
        # Outward inversion padding and possible rounding at 13 significant digits.
        assert np.all(test(-2e-12) <= 0.) and np.all(test(2e-12) >= 0.)


def check(folder):
    key = ['law', 'n', 'setting']
    table = pd.read_csv(folder / 'transfer.csv')
    cap = pd.read_csv(folder / 'capacity.csv')
    groups = pd.read_csv(folder / 'branches.csv')
    runs = pd.read_csv(folder / 'seeds.csv')
    assert len(runs) == 7 and runs.draws.is_unique and runs.N.sum() == 14000
    assert set(runs.k) == {4555, 467} and len(table) == 156 and len(cap) == 72
    for dat, column, size in [(table, 'method', 13), (cap, 'domain', 6)]:
        assert not dat.duplicated(key + [column]).any()
        assert dat.groupby(key).size().eq(size).all()
        assert (dat.N == 2000).all()
    interval(table.joint, table.lo, table.hi)
    interval(cap.capacity, cap.lo, cap.hi)
    assert cap.W95.notna().eq(cap.capacity >= .95).all()
    assert (cap.W0 > 0.).all() and (cap.W0 <= cap.W95.fillna(np.inf) + 1e-10).all()
    C = {t: a.set_index(key).sort_index() for t, a in cap.groupby('domain')}
    M = {t: a.set_index(key).sort_index() for t, a in table.groupby('method')}
    for lo, hi in [('common','plugin'), ('plugin','rate'), ('plugin','out'),
                   ('rate','raw'), ('out','raw'), ('raw','full')]:
        assert (C[lo].capacity <= C[hi].capacity).all()
        assert (C[lo].W95.fillna(np.inf) + 1e-10 >= C[hi].W95.fillna(np.inf)).all()
    assert (table.joint <= table.mass + 1e-10).all()
    assert (table.joint + table.above + table.below <= 1 + 1e-10).all()
    assert (table.changed <= table.exceed + 1e-10).all()
    assert (table.gain + table.loss <= table.changed + 1e-10).all()
    assert not table[table.method.isin(['old', 'oldfixed', 'E', 'C', 'projection'])].exceed.any()
    for label, x in M.items():
        compare(x.dW, x.width - M['old'].width)
        compare(x.dJ, x.joint - M['old'].joint)
        cover = {'plug':'plugin', 'rate':'rate', 'out':'out', 'fixed':'out'}.get(label, 'common')
        if label.startswith('single_'):
            cover = label[7:]
            compare(x.width, C[cover].W0)
        assert (x.joint <= C[cover].capacity + 1e-10).all()
    proj = M['projection']
    out = M['out']
    compare(out.joint - proj.joint, out.gain - out.loss)
    assert (out.width <= proj.width + 1e-10).all()
    assert not groups.duplicated(key + ['group']).any()
    compare(groups.share, groups['count'] / 2000)
    def avg(v):
        return (groups.share * v).groupby([groups[k] for k in key]).sum().sort_index()
    compare(avg(1), 1)
    compare(avg(groups.changed), out.changed)
    for k, col in [('J', 'dJ'), ('W', 'dW')]:
        compare(avg(groups['direct_' + k]), out[col] - proj[col])
        compare(avg(groups['reassignment_' + k]), proj[col])
    print("Transfer checks passed for 228 intervals, six domains and all paired decompositions.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
