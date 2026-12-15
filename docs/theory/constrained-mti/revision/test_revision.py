import numpy as np
from scipy.optimize import linprog
from fractional import solve
from finite import lower,proposed
from active import joint

def lp(y,k,delta):
    n=len(y);q=k/n
    # variable vector (s,p,t_i). t_i >= q*r_i and (q-1)*r_i.
    G=np.c_[-y,np.ones(n)]
    a=np.vstack([np.c_[g*G,-np.eye(n)] for g in [q,q-1]])
    b=np.concatenate([-g*y*y for g in [q,q-1]])
    fit=linprog(np.r_[-k*delta,0.,np.ones(n)],A_ub=a,b_ub=b,bounds=(None,None))
    assert fit.success
    return fit.fun

def exhaustive(y,k,e):
    n=len(y);best=np.inf
    for i in range(n-k+1):
        for j in range(i+k-1,n):
            # Fractional mass k exists in this hull iff its two extreme means bracket the band.
            if y[i:i+k].mean()<=y.mean()+e+1e-12 and y[j+1-k:j+1].mean()>=y.mean()-e-1e-12:
                best=min(best,y[j]-y[i])
    return best
def test():
    rng=np.random.default_rng(7751);cnt=0
    for n in (5,9,16):
        for k in range(2,n+1):
            for e in (0.,.025,.1,np.inf):
                for y in np.sort(rng.normal(size=(8,n))):
                    a,b,d,t,ok=[v.item() for v in solve(y[None,:],k,e)]
                    assert ok and np.isclose(b-a,exhaustive(y,k,e),atol=1.e-10,rtol=1.e-10)
                    r=(y-a)*(y-b)
                    obj=np.sum(np.maximum(r*k/n,r*(k/n-1)))-k*d*(a+b)
                    assert abs(lp(y,k,d)-obj)<1e-7
                    cnt+=1
    print(cnt,'LP and exhaustive comparisons passed')
    assert abs(joint(0,0,.45)-(.25+np.arcsin(.45)/(2*np.pi)))<1e-10
    for n in [100,500]:
        x=np.sort(rng.beta(1,8,size=(60,n)))
        a,b=proposed(x,.025);l,u=proposed(1-x[:,::-1],.025)
        assert np.allclose(a,1-u) and np.allclose(b,1-l)
        assert np.all(lower(x,.002)<x.mean(1,keepdims=True))
    print('Symmetric allocation reflection and analytic bivariate reference passed')
if __name__=='__main__':test()
