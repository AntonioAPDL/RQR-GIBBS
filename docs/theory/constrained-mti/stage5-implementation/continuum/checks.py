"""Independent discrete checks of the bin relaxations and minimum inversion."""
import numpy as np
from compare import G, Z, ACTIONS, POLICIES, row
from witness import bet_lower, TAIL, H
from continuum_rates import weakest
from loader import draw, weights

def test():
    rng=np.random.default_rng(8709)
    # Validate event and width columns and ensure every named grid action was covered
    # by at least an equally good repriced bin on the training stream.
    for i in range(25):
        sample=draw(501,2,i)
        a,_,w,y=row(501,2,i)
        assert np.array_equal(w[G:],sample['W'][:12])
        assert np.array_equal(np.isfinite(y[G:]),sample['J'][:12])
        sample['F']=sample['F'][None,:]
        for j,p in enumerate(POLICIES):
            r=weights(sample,Z[p])[0]
            assert abs(a[j]-r@sample['J'])<1e-11
            assert abs(a[2+j]-r@sample['W'])<1e-11
        for x in [0,10,21,28,30,60]:
            z=np.minimum(w,y-x)
            # At a rounded floating-point named action the intended rational
            # grid index lies between the two adjacent bins.
            for m in range(1,8):
                idx=m*(G//8)
                assert z[idx-1:idx+1].min()<=z[G+ACTIONS.index('grid'+str(m))]+1e-12
    for i in range(10):
        d=rng.normal(size=(2,300,20))*rng.uniform(2,110)
        price=i*3
        fast=weakest(d,price)[0]
        slow=min(bet_lower(np.maximum(v,-H[j]-price),H[j]+price,f,.01)-TAIL[j]
                 for j,f in enumerate([.20,.12]) for v in d[j].T)
        assert abs(fast-slow)<1e-7
    print('Matched 25 screen trials, named grid and 10 exhaustive minimum inversions')

if __name__=='__main__': test()
