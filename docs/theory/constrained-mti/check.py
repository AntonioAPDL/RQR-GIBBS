import numpy as np
from joint import joint
from scan import confidence,required
from fractions import Fraction
from scipy.stats import beta
import csv
rng=np.random.default_rng(937)
for n in [100,200,500]:
    k=required(n,'.90','.975')
    assert confidence(n,k-1,'.90')<Fraction(975,1000)<=confidence(n,k,'.90')
    x=rng.beta(2,5,(50,n))
    a,b,d,s,h,_=joint(x,0,1,.05)
    l,u,D,S,H,_=joint(3*x-4,-4,-1,.15)
    assert np.allclose([3*a-4,3*b-4,3*d],[l,u,D])
    l,u,D,S,H,_=joint(1-x,0,1,.05)
    assert np.allclose([1-b,1-a,d],[l,u,D])
    assert (s>=k).all() and (d<=.05).all()
    l,u,D,S,H,_=joint(x,0,1,.05,anchors=False)
    assert (u-l>=b-a-1e-12).all()
    l,u,D,S,H,_=joint(x,0,1,0)
    assert H.all()
    l,u,D,S,H,_=joint(x,0,1,.025)
    assert (u-l>=b-a-1e-12).all()
assert joint(np.arange(10.),0,10,.1)[-1] is None
# Compare sensitivity to rank vs support starts on matching seeds.
for f in ['joint.csv','blocks.csv']:
    assert len(list(csv.DictReader(open(f))))==36
for r,t in zip(csv.DictReader(open('joint.csv')),csv.DictReader(open('blocks.csv'))):
    assert float(r['mean_width'])<=float(t['mean_width'])+1e-12
    if r['method']=='content':assert r==t
print('Checks passed for thresholds, fixed support, affine scaling, reflection, nested budgets, menu expansion, and output alignment.')
