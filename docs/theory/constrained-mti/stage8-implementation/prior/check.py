"""Independent deterministic checks of the chart, prior-volume and TV formulas."""
import math
import numpy as np
from numpy.testing import assert_allclose


def geometry():
    # Smooth exponential density in endpoint neighborhoods. The interval
    # [log(10/9),log(10)] cuts out the lower and upper 10 percent.
    a, b = math.log(10/9), math.log(10)
    s, v, q = a+b, a*b, .8
    h = lambda k, x: math.exp(-x) * sum(
        math.factorial(k) / math.factorial(j) * x**j for j in range(k+1))
    i0, i1, i2 = [h(j,a)-h(j,b) for j in range(3)]
    d = i1/q - 1
    assert_allclose(i0, q)

    def risk(s0, v0):
        w = math.sqrt(s0*s0-4*v0)
        m, M = (s0-w)/2, (s0+w)/2
        p, t, u = [h(j,m)-h(j,M) for j in range(3)]
        return q * (v0-(1+d)*s0) - u + s0*t - v0*p

    ex, ey = np.eye(2)*1e-4
    H_numeric = np.empty((2,2))
    for i, u in enumerate((ex,ey)):
        for j, z in enumerate((ex,ey)):
            H_numeric[i,j] = sum(
                r*t*risk(*(np.array([s,v])+r*u+t*z))
                for r in (-1,1) for t in (-1,1)) / 4e-8
    Z = np.array([[a,b],[-1.,-1.]])
    H = (Z @ np.diag([.9,.1]) @ Z.T)/(b-a)
    assert_allclose(H_numeric,H,rtol=1e-6,atol=1e-7)
    assert_allclose(np.linalg.det(H),.09)
    y = np.array([i0,i1,i2])
    G = np.zeros(2)
    J = np.zeros((2,2))
    for j, m in [(1,y),(0,np.array([1.,1.,2.])-y)]:
        M = np.array([[m[0],m[1]],[m[1],m[2]]])
        A = np.array([[-q*d,j-q],[q-j,0.]])
        G += A @ M[:,0]
        J += A @ M @ A.T
    var_i = i2/q-(i1/q)**2
    var_o = (2-i2)/(1-q)-((1-i1)/(1-q))**2
    assert_allclose(G,[0,0],atol=1e-14)
    assert_allclose(np.linalg.det(J),(q*(1-q))**2*((1-q)*var_i+q*var_o))
    assert_allclose(J[0,1],-q*(1-q)-q*(1-2*q)*d)

    # U[-1,1] perturbation epsilon*g'' with g=(1-4x^2)^4 on |x|<=1/2.
    # Compact C1 density change, first two raw moments of g'' for orders 0,1 vanish.
    from numpy.polynomial import Polynomial as Poly
    g = Poly([1,0,-4])**4
    shift = .01*g.deriv(2)
    extrema = [-.5,.5]+[z for z in shift.deriv().roots() if abs(z)<.5]
    assert min(.5 + shift(np.asarray(extrema))) > .17
    def integrate(poly):
        f = poly.integ()
        return f(.5)-f(-.5)
    changes = [integrate(shift*Poly([0,1])**j) for j in range(3)]
    assert_allclose(changes, [0.,0.,.02*integrate(g)], atol=1e-14)
    assert changes[2]>0
    # H unchanged, J11 changes by (1-q)^2 times the interior second-moment change.
    assert_allclose((1/3 + changes[2])/(1/3),1+3*changes[2])
    print("EXP geometry ok, uniform Godambe volume ratio %.8f" %
          math.sqrt(1/(1+3*changes[2])))


def posterior(n, radius, order):
    """Gauss quadrature on knot cells around the population endpoints."""
    x = (2*np.arange(n)+1-n)/n
    p, r = [np.r_[0.,np.cumsum(x**j)] for j in (1,2)]
    def nodes(center):
        left, right = center-radius/math.sqrt(n), center+radius/math.sqrt(n)
        knots = np.r_[left,x[(x>left)&(x<right)],right]
        m, h = (knots[:-1]+knots[1:])/2,np.diff(knots)/2
        z, w = np.polynomial.legendre.leggauss(order)
        y = (m[:,None]+h[:,None]*z).ravel()
        return y, (h[:,None]*w).ravel(), np.searchsorted(x,y)
    L, u, i = nodes(-.5)
    U, z, j = nodes(.5)
    assert L.max()<U.min()
    # Adjacent knot cells have different retained sums but a common F at their boundary.
    # An arbitrary deterministic constant stabilizes the quadrature.
    base = -np.sum(x[np.abs(x)<.5]**2)
    t = .25
    def blocks():
        for start in range(0,len(L),128):
            sl = slice(start,start+128)
            l, idx = L[sl,None], i[sl,None]
            s, v = l+U, l*U
            loss = (n/2-j+idx)*v + (p[j]-p[idx])*s - (r[j]-r[idx])
            if start == 0:
                ext = (.5*np.abs((x-l[0,0])*(x-U[0]))).sum() - .5*r[-1]
                assert_allclose(loss[0,0],ext,atol=1e-11)
            w = np.exp(base-loss)*u[sl,None]*z
            yield w, np.exp(-t*s**2/2), np.exp(-t*(s*s/2-v))
    m = np.zeros(3)
    for w, ar, ag in blocks():
        m += [w.sum(),(w*ar).sum(),(w*ag).sum()]
    tv = np.zeros(2)
    for w, ar, ag in blocks():
        tv += [(w*np.abs(ar/m[1]-1/m[0])).sum(), (w*np.abs(ag/m[2]-1/m[0])).sum()]
    return tv*np.array([n,math.sqrt(n)])/2


if __name__ == '__main__':
    geometry()
    limit = np.array([math.exp(-.5),.25])/math.sqrt(2*math.pi)
    print("n      n*TV(R,flat)  sqrt(n)*TV(G,flat)")
    errors = []
    for n in (1024,4096):
        small = posterior(n,7,3)
        full = posterior(n,8,5)
        print("%4d    %.8f    %.8f" % (n,*full))
        assert_allclose(small,full,rtol=2e-4)
        errors.append(abs(full-limit))
    print("limit   %.8f    %.8f" % tuple(limit))
    assert np.all(errors[-1]<errors[0])
    assert_allclose(full,limit,rtol=.004)
