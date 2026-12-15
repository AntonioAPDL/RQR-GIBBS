from methods import *
from reserve import reserve
from joint import joint
from tail import transform,inverse
import csv
from scipy.stats import binom
from scipy.special import logsumexp
rng=np.random.default_rng(702)
for n in [100,200,500]:
    k,rem=design(n,.9,.05);K=n-k+1
    i=np.arange(1,K+1);hi=beta.isf(.015/(2*K),i,n+1-i)
    u=1-crossing(n,np.zeros(K),hi)
    err=reserve(n,k,.9,.05)[1]
    assert -1e-10<err-u<1e-6
    lo,hi=band(n,K,.44*rem)
    assert abs(crossing(n,lo,hi)-(1-.44*rem))<1e-8
    x=np.sort(rng.beta(2,5,(30,n)))
    choices=select(x,0,1,.025)
    for name,(l,r) in choices.items():
        assert (((x>=l[:,None])&(x<=r[:,None])).sum(axis=1)>=k).all()
        assert ((l<r)&(r<=1)&(l>=0)).all()
        for v,A,B,eps,sign in [(x*3-7,-7,-4,.075,1),(1-x,0,1,.025,-1)]:
            a,b=select(v,A,B,eps,methods=[name])[name]
            assert np.allclose(b-a,(B-A)*(r-l))
    l,r=joint(x,0,1,.025)[:2]
    assert (choices['nested'][1]-choices['nested'][0]<=r-l+1e-12).all()
    # independent continuous-anchor mixture: integrate over every constant segment.
    X=x[0];m=.18;eps=.025
    S=bet_side(X[None,:],K,np.array([[m]]),eps,'mix')[0]
    for h in range(10):
        i=rng.integers(0,K); j=rng.integers(1,K-i+1)
        a=0 if i==0 else X[i-1];b=X[-j]
        anchors=[(0.,.6)]
        for p,q in zip(np.r_[0.,X[:i]],X[:i]):
            anchors.append(((p+q)/2,.4*((1-p)**4-(1-q)**4)))
        terms=[]
        for anchor,mass in anchors:
            for lam,wt in [(1.,.57),(.8,.24),(.4,.14),(n**(-1/3),.05)]:
                inside=1+lam*eps/(1-m);outside=1+lam*(m-X)/(1-m)
                factors=np.where(X<anchor,outside,np.where(X>b,np.minimum(inside,outside),inside))
                terms.append(np.log(mass*wt)+np.log(factors).sum())
        assert abs(S[i,j]-logsumexp(terms))<1e-8
    # Check binomial/order-statistic duality for a one-sided count test.
    for i in range(1,K+1):
        assert abs(binom.cdf(i-1,n,beta.isf(.01,i,n+1-i))-.01)<1e-10
assert select(np.arange(20.),0,20,.1,methods=['nested'])['nested'][1].item()==20
y=np.linspace(0,20,50)
assert np.allclose(inverse(transform(y,3),3),y)
assert np.isinf(inverse(4.,3))
for bad in [[0,0,1],[0,2],[0,np.nan]]:
    try:select(bad,0,1,.025)
    except ValueError:pass
    else:raise AssertionError
print('Checks passed for budgets, rank crossing, integral mixture, binomial duality, counts, reflection, scale, nesting, input checks and inverse transformation.')
