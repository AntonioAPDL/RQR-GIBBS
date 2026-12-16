"""Stage 6 transfer from the locked study, with paired outward projection."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import log, sqrt
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import rel_entr

D = Path(__file__).resolve().parent
STUDY = D.parent / 'study'
sys.path.insert(0, str(STUDY))
from menu6 import Scan, make, code, decide, path, OLD
from model import required
sys.path.insert(0, str(OLD.parent / 'stress'))
import transfer_laws as L

POL = ['old', 'plug', 'rate', 'out', 'oldfixed', 'fixed', 'C', 'E']
SINGLE = ['common', 'plugin', 'rate', 'out']
METHODS = POL + ['single_' + a for a in SINGLE] + ['projection']
DOMAINS = ['common', 'plugin', 'rate', 'out', 'raw', 'full']
COVER = ['common', 'plugin', 'rate', 'out', 'common', 'out', 'common', 'common',
         *SINGLE, 'common']
N_CELL = 12
LEVEL = .05 / (2 * N_CELL * (len(METHODS) + len(DOMAINS)))
assert len(COVER) == len(METHODS) == 13 and LEVEL == .05 / 456
J_OUT = METHODS.index('out')
J_PROJ = METHODS.index('projection')
DESIGNS = [('LN', 500), ('Matched', 500), ('LN', 5000), ('Matched', 5000),
           ('middle', 500), ('stretch', 500), ('rare002', 500)]


def specs(law, n):
    sd = L.moments(law)[1]
    if law == 'rare002':
        return [('sd05', .05 * sd)]
    result = [('sd10', .10 * sd)]
    if law == 'stretch':
        result += [('abs050', .50)]
    if law in ('LN', 'Matched') and n == 500:
        result += [('sd05', .05 * sd), ('sd20', .20 * sd)]
    return result


def draw(law, n, i, stream):
    key = [31071963, stream, L.INDEX[law], n, i]
    rng = np.random.default_rng(key + [0])
    seed = int(np.random.default_rng(key + [1]).integers(1, 2**62))
    if law in L.BASE:
        x = L.BASE[law].q(rng.random(n))
    elif law == 'stretch':
        v = L.X.q(rng.random(n))
        x = v + 2 * np.maximum(0, v - L.Q)
    else:
        w, m = L.MIX[law]
        x = rng.standard_normal(n) + m * (rng.random(n) < w)
    return x, seed


def limits(mean, n):
    x = np.clip(mean, 0, 1)
    def f(y):
        return n * (rel_entr(x, y) + rel_entr(1 - x, 1 - y)) + log(LEVEL)
    lo = brentq(f, 0, x, xtol=1e-14) if x else 0.
    hi = brentq(f, x, 1, xtol=1e-14) if x < 1 else 1.
    return max(0., lo - 1e-12), min(1., hi + 1e-12)


def oracle(o, rate):
    x = np.sort(o[:, 1])
    m = np.isfinite(x).sum()
    z = rate * len(x)
    if z > m + 1e-8:
        return np.nan
    z = min(z, m)
    k = int(z)
    extra = x[:k].sum() + ((z - k) * x[k] if z > k else 0.)
    return o[:, 0].mean() + extra / len(x)


def evaluate(law, s, e, seed, a, pol, audit):
    pairs, b, f, info = make(s, e, seed, a)
    labels = list(pairs)
    common = labels.index('common')
    probs = [decide(pol[m], f) for m in POL] + [{t: 1.} for t in SINGLE]
    A = np.array([[u.get(t, 0.) for t in labels] for u in probs])
    assert np.all(A >= 0) and np.max(abs(A.sum(axis=1) - 1)) < 1e-12
    chosen = A[J_OUT]
    exceed = np.array([b[t] > b['common'] for t in labels])
    proj = chosen.copy()
    proj[exceed] = 0.
    proj[common] += chosen[exceed].sum()
    A = np.vstack([A, proj])
    # Only inherited or explicitly added labels can be used by the transfer.
    assert not A[:, [labels.index(t) for t in ('zero', 'raw', 'boot')]].any()
    full = path(s, 0., e)
    idx = {ij: j for j, ij in enumerate(full)}
    assert len(idx) == len(full)
    ix = np.array([idx[pairs[t]] for t in labels])
    i, j = np.array(full, dtype=int).T
    assert np.all((j - i + 1 >= s.k) & (j - i <= s.k))
    (p1, p2), (m1, m2) = L.score(law, s.x[np.vstack([i, j])])
    mass = p2 - p1
    sd = L.moments(law)[1]
    delta = (m2 - m1) / mass
    assert np.all((mass > 0) & (mass <= 1) & np.isfinite(delta))
    ok = (mass >= .90) & (abs(delta) <= e)
    width = (s.x[j] - s.x[i]) / sd
    assert min(width) > 0 and np.max(np.diff(width), initial=0) <= 1e-12
    changed = exceed & (ix != ix[common])
    positive = changed & ok[ix] & ~ok[ix[common]]
    negative = changed & ~ok[ix] & ok[ix[common]]
    metrics = np.column_stack([ok[ix], width[ix], mass[ix] >= .90,
                               delta[ix] < -e, delta[ix] > e, exceed, changed, positive, negative])
    obs = A @ metrics
    assert abs(obs[J_OUT, 0] - obs[J_PROJ, 0] - obs[J_OUT, 7] + obs[J_OUT, 8]) < 1e-11
    assert obs[J_OUT, 1] <= obs[J_PROJ, 1] + 1e-10
    # Restrict before assessing oracle success. Each closed subdomain spans the
    # contiguous subsequence from its lower winner to its upper winner.
    front = []
    for name in DOMAINS:
        lower = 'zero' if name == 'full' else 'lower'
        upper = 'raw' if name == 'full' else name
        start, last = idx[pairs[lower]], idx[pairs[upper]]
        assert start <= last
        if audit:
            assert path(s, b[lower], b[upper]) == full[start:last + 1]
        for j0 in [j0 for j0, bound in enumerate(COVER) if bound == name]:
            assert np.all((ix[A[j0] > 0] >= start) & (ix[A[j0] > 0] <= last))
        good = ok[start:last + 1]
        wmin = width[last]
        best = np.min(width[start:last + 1][good], initial=np.inf)
        front.append((wmin, best - wmin, good.any()))
    for j0, bound in enumerate(COVER):
        assert obs[j0, 0] <= front[DOMAINS.index(bound)][2] + 1e-11
    for h, k in [(0, 1), (1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]:
        assert front[h][2] <= front[k][2]
    return obs, np.array(front), int(code(pol['old'], f), 2), info['R']


def summaries(meta, records):
    obs, front, cells, ratio = map(np.asarray, zip(*records))
    n = len(records)
    domains, rows, groups = [], [], []
    for h, name in enumerate(DOMAINS):
        o = front[:, h]
        rate = o[:, 2].mean()
        lo, hi = limits(rate, n)
        domains.append(dict(**meta, domain=name, capacity=rate, lo=lo, hi=hi,
                            W0=o[:, 0].mean(), W95=oracle(o, .95)))
    for h, method in enumerate(METHODS):
        r, w, mass, below, above, exceed, change, gain, loss = obs[:, h].mean(axis=0)
        lo, hi = limits(r, n)
        dj, dw = (obs[:, h, :2] - obs[:, 0, :2]).T
        assert r <= mass + 1e-9 and r + below + above <= 1 + 1e-9
        for bound in [COVER[h], 'raw', 'full']:
            assert w + 1e-8 >= oracle(front[:, DOMAINS.index(bound)], r)
        rows.append(dict(**meta, method=method, joint=r, lo=lo, hi=hi, width=w,
                         dJ=dj.mean(), seJ=dj.std(ddof=1)/sqrt(n),
                         dW=dw.mean(), seW=dw.std(ddof=1)/sqrt(n),
                         mass=mass, below=below, above=above, exceed=exceed,
                         changed=change, gain=gain, loss=loss))
    for g in np.unique(cells):
        m = cells == g
        old, policy, proj = obs[m, 0], obs[m, J_OUT], obs[m, J_PROJ]
        direct = (policy[:, :2] - proj[:, :2]).mean(axis=0)
        indirect = (proj[:, :2] - old[:, :2]).mean(axis=0)
        groups.append(dict(**meta, group=format(g, '03b'), count=m.sum(), share=m.mean(),
                           R=ratio[m].mean(), changed=policy[:, 6].mean(),
                           direct_J=direct[0], direct_W=direct[1],
                           reassignment_J=indirect[0], reassignment_W=indirect[1]))
    return rows, domains, groups


def run(job):
    law, n, stream, pol, a = job
    k = required(n, '.90')
    N = 2000 if stream == 605 else 4
    budgets = specs(law, n)
    samples = {label: [] for label, _ in budgets}
    h = sha256()
    for i in range(N):
        try:
            x, seed = draw(law, n, i, stream)
            h.update(x.astype('<f8').tobytes())
            h.update(seed.to_bytes(8, 'little'))
            s = Scan(x, k)
            for label, e in budgets:
                samples[label].append(evaluate(law, s, e, seed, a, pol, i < 5))
        except Exception as exc:
            raise RuntimeError(f"failed transfer key {(stream, law, n, i)}") from exc
    meta = dict(law=law, n=n, k=k, N=N)
    records = [summaries(dict(**meta, setting=t, e=e), samples[t]) for t, e in budgets]
    return (*[sum(t, []) for t in zip(*records)], [dict(**meta, draws=h.hexdigest())])


def batch(pol, a, jobs, stream):
    tasks = [(*d, stream, pol, a) for d in DESIGNS]
    if jobs == 1:
        values = list(map(run, tasks))
    else:
        with ProcessPoolExecutor(jobs) as pool:
            values = list(pool.map(run, tasks))
    return [pd.DataFrame(sum(g, [])) for g in zip(*values)]


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--jobs', type=int, default=2)
    parser.add_argument('--out', type=Path, default=D)
    parser.add_argument('--locked', type=Path, default=STUDY/'locked.json')
    parser.add_argument('--screen', type=Path, default=STUDY/'screen.json')
    args = parser.parse_args()
    L.verify()
    historic = json.loads((OLD / 'locked.json').read_text())
    if args.test:
        pol = dict.fromkeys(POL, historic['dense_adaptive'])
        synth = {**historic['adaptive'], 'rows': {format(i, '03b'): {'out': .7, 'plugin': .3}
                                                for i in range(8)}}
        pol['out'] = synth
        for x, y in zip(batch(pol, 10., 1, 608), batch(pol, 10., 2, 608)):
            pd.testing.assert_frame_equal(x, y, check_exact=True)
        print("All transfer designs replayed in serial and parallel with software stream 608.")
        return
    pol = json.loads(args.locked.read_text())
    pol.update(C=historic['adaptive'], E=historic['dense_adaptive'])
    for t in POL:
        assert all(pol[t][x] == pol['C'][x] for x in ('price', 'leverage'))
    a = json.loads(args.screen.read_text())['a']
    args.out.mkdir(exist_ok=True, parents=True)
    tables = batch(pol, a, args.jobs, 605)
    for name, table in zip(['transfer', 'capacity', 'branches', 'seeds'], tables, strict=True):
        table.to_csv(args.out / (name + '.csv'), index=False, float_format='%.13g')
    print("Stage 6 transfer complete.", [len(d) for d in tables])


if __name__ == '__main__':
    main()
