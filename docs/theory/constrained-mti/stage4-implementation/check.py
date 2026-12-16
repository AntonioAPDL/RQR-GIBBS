"""Consistency checks for Stage 4 denominators and cross-module conclusions."""
import pandas as pd
import numpy as np
from pathlib import Path
from hashlib import sha256

d=Path(__file__).resolve().parent
def read(path):
    return pd.read_csv(d/path)
if not __debug__: raise RuntimeError("Assertions required")

s=read('study/cells.csv')
r=read('study/runs.csv')
assert len(s)==672 and s.groupby('stream').attempts.sum().tolist()==[84800,496800]
assert (s.attempts==s.returned).all() and s.errors.sum()==0
assert not s.duplicated(['stream','law','n','eta','method']).any()
assert ((s.joint<=s.mass)&(s.joint<=s.meanpass)).all()
assert r.draws.is_unique and r.chunks.is_unique and r.decisions.sum()==s.attempts.sum()
fixed=s.query("stream==412 and eta==.1")
p=fixed.pivot(index=['law','n'],columns='method',values='joint')
assert p.shape==(8,22)
boot=fixed[fixed.method=='boot'].set_index(['law','n']).sort_index()
c=read('study/clipping.csv').groupby(['law','n']).sum(numeric_only=True)
assert c.N.eq(2000).all()
assert (boot.gain==c.gains).all() and (boot.loss==c.losses).all()
np.testing.assert_allclose(c.width_contribution,boot.dW,atol=1e-9)
a=read('audit/estimates.csv')
for old,new in [('true','oracle'),('fit','common'),('known','anchor'),('independent','ref_same')]:
    x=a[a.method==old].set_index(['law','n']).sort_index()
    np.testing.assert_allclose(x.joint,p[new])
assert a.identity_error.max()<1e-10
b=read('feasibility/bounds.csv')
assert len(b)==324
assert b[b.classification=='excluded'].groupby('e_pct').size().tolist()==[39,27,3]
assert (b.upper_k.lt(.95)|b.observed_lower.ge(.95)).all()
assert read('stress/cells.csv').attempts.sum()==195000 and read('stress/pair.csv').attempts.sum()==96000
t=read('study/switch.csv')
assert t.reps.sum()==32000 and (t.w_modified<=t.w_boot+1e-9).all()
np.testing.assert_allclose(t.dJ,(t.gain-t.loss)/t.reps,atol=1e-10)
assert read('study/hidden.csv').attempts.sum()==32000
assert read('study/one_bump.csv').N.sum()==8000
u=read('study/floor.csv')
v=read('study/raw_cost.csv')
assert u.active.ge(u.switched).all() and u.dW.ge(0).all()
assert u.N.sum()==28000 and v.N.sum()==s.attempts.sum()
indexes=['stream','law','n','eta','method']
z=s.set_index(indexes).sort_index()
v=v.set_index(indexes).sort_index()
assert v.index.equals(z.index)
for change in ['dW','dJ']:
    # Only shared full samples. largeB uses the matched first 100.
    base=z.xs('raw',level='method')[change]
    f=z[z.index.get_level_values('method')!='largeB']
    np.testing.assert_allclose((f[change]-base).sort_index(),v.loc[f.index,change],atol=1e-8)
print('Stage 4 counts, pairings, floor, raw costs, slack and feasibility checks passed.')
