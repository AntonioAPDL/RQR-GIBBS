"""Stage 6 observable actions at c=.9, gamma=.95 on distinct continuous samples."""
import sys
from math import sqrt, isfinite
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "stage5-implementation" / "study"
sys.path.insert(0, str(OLD))
import menu
from menu import Scan, T0, path, trajectory, code, decide
from model import studentized_t
NAMES = menu.NAMES + ['plugin','rate','out']


def make(s,e,seed,a):
    if not (isfinite(a) and a>=0):
        raise ValueError("nonnegative finite rate constant required")
    pairs,b,f = menu.make(s,e,seed)
    raw = pairs["raw"]
    v = float(menu.score(s,raw).std())
    n = s.n
    rho = min(1.-1./n,.9*abs(s.shift(raw))/(.3*v))
    tau = min(T0,studentized_t(rho))
    def add(label,t):
        b[label] = min(e,max(b['common'],e-t*v/sqrt(n)))
        pairs[label] = s.select(b[label])
    def width(label):
        i,j = pairs[label]
        return s.x[j]-s.x[i]
    add('plugin',tau)
    R = 1.-width('raw')/width('plugin')
    assert 0<=R<=1
    add('rate',tau*(1-min(1.,a/sqrt(n))))
    add('out',tau*(1-R))
    assert list(b)==NAMES and b["plugin"]<=min(b["out"],b["rate"])
    return pairs,b,f,dict(rho=rho,tau=tau,R=R,v=v)


def select(x,k,e,seed,a,policy,u):
    """Independent policy uniform u. Do not silently discard invalid fits."""
    if not 0<=u<1:
        raise ValueError("u outside [0,1)")
    s = Scan(x,k)
    pairs,b,f,_ = make(s,e,seed,a)
    p = decide(policy,f)
    if min(p.values())<0 or abs(sum(p.values())-1)>1e-12 or set(p)-set(NAMES):
        raise ValueError("invalid policy")
    cumulative = 0.
    for label in NAMES:
        cumulative += p.get(label,0.)
        if cumulative>u:
            break
    else:
        label = next(j for j in reversed(NAMES) if p.get(j,0)>0)
    i,j = pairs[label]
    return label,b[label],s.x[i],s.x[j]
