"""Re-optimize a common policy on the frozen Stage 5 partition."""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd
from data6 import load, digest, INDEX, LAWS, DOMAINS
from menu6 import NAMES, HERE, OLD
from fit import lp, oracle, save, dump, CODES, kl, TARGETS, codes

LEGACY = json.loads((OLD/'locked.json').read_text())
REF = LEGACY['dense_adaptive']
LEAVES = ['00','010','011','100','101','11']
BASE = NAMES[:12]
CLASSES = dict(old=BASE,plug=BASE+['plugin'],rate=BASE+['plugin','rate'],
               out=BASE+['plugin','out'],oldfixed=BASE,fixed=BASE+['plugin','out'])
assert all(REF['rows'][l+'0']==REF['rows'][l+'1'] for l in ('00','11'))


def datasets(cache,s):
    return [load(cache,s,h) for h in (1,2)]


def groups(x,family):
    if family.endswith('fixed'): return np.zeros(len(x['F']),int)
    lookup = [next(i for i,l in enumerate(LEAVES) if g.startswith(l)) for g in CODES]
    return np.take(lookup,codes(x,REF))


def weights(x,p):
    prob = np.array([[p['rows'][g].get(a,0.) for a in NAMES] for g in CODES])
    assert prob.min()>=0 and max(abs(prob.sum(1)-1))<1e-12
    return prob[codes(x,p)]


def avg(x,p,key):
    return (p*x[key]).sum(1)


def matrices(X,family):
    labels = CLASSES[family]
    leaves = [''] if family.endswith('fixed') else LEAVES
    gs = [groups(x,family) for x in X]
    def block(x,g,k):
        z = x[k][:,[INDEX[a] for a in labels]]
        return np.array([z[g==j].sum(0)/len(g) for j in range(len(leaves))])
    return leaves,labels,*[np.stack([block(x,g,k) for x,g in zip(X,gs)]) for k in ('J','W')]


def solve(X,family,r,maximum=False):
    leaves,labels,q,w = matrices(X,family)
    sol = lp(q,w,r,maximum)
    if sol is None: return None
    p,stats = sol
    rows = {g:dict(zip(labels,p[next(i for i,l in enumerate(leaves) if g.startswith(l))].tolist())) for g in CODES}
    z = dict(name=family+('_max' if maximum else f'_{r}'),price=REF['price'],leverage=REF['leverage'],rows=rows)
    for i,x in enumerate(X):
        wt = weights(x,z)
        for a,k in [(q,'J'),(w,'W')]:
            assert abs((p*a[i]).sum()-avg(x,wt,k).mean())<1e-9
    return z,stats


def screen(X,out):
    rows = []
    for key,x in zip(LAWS,X):
        for j,d in enumerate(DOMAINS):
            o = x['O'][:,j]
            rows.append(dict(law=key,domain=d,capacity=np.isfinite(o[:,1]).mean(),base=o[:,0].mean(),cost=oracle(o,.95)))
    save(rows,out/'screen.csv')
    print(pd.DataFrame(rows).to_string(index=False))
    variants = {}
    for family in CLASSES:
        p,stats = solve(X,family,.97)
        print(family,stats['value'])
        variants[family]=p
    for key,x in zip(LAWS,X):
        print(key)
        for j in (15,16,17):
            print(NAMES[j],x['J'][:,j].mean(),x['W'][:,j].mean(),(x['I'][:,j]!=x['I'][:,0]).any(1).mean())
        old = weights(x,variants['old'])
        new = weights(x,variants['out'])
        print('sd paired W/J',*(avg(x,new-old,k).std() for k in ['W','J']))
        print('outward', (new*(x['B']>x['B'][:,[0]])).sum(1).mean())
        print('out policy',[(l,{a:round(v,4) for a,v in variants['out']['rows'][l.ljust(3,'0')].items() if v}) for l in LEAVES])


if __name__=='__main__':
    screen(datasets(Path(sys.argv[1]),601), Path(sys.argv[2]))
