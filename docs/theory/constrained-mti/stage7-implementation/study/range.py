"""Post-evaluation calculation. No simulation inputs or fitted policies."""
from run import *
from scipy.integrate import quad

def oracle(key,n,c,e):
    def centered(u):
        if u==0. or u==1.: return 0.
        x=trial(key,1,np.array([u]))
        return score(key,x)[1][0]
    def d(u): return (centered(u+c)-centered(u))/c
    a=0. if d(0)>=-e else brentq(lambda t:d(t)+e,0,1-c,xtol=1e-15)
    b=1-c if d(1-c)<=e else brentq(lambda t:d(t)-e,0,1-c,xtol=1e-15)
    assert a<=b
    def g(L): return L**n-n*L*c**(n-1)+(n-1)*c**n
    val=g(1)-g(c+a)-g(1-b)
    # Condition on the minimum and integrate its joint event with the maximum.
    def integrand(t):
        x=t/n
        return (1-x)**(n-1)-(c+max(0.,a-x))**(n-1)
    check=quad(integrand,0,min(64,n*b),points=[min(64,n*a)],epsabs=1e-12,epsrel=1e-12)[0]
    assert abs(val-check)<1.e-10
    return a,b,val

def main(dest):
    rows=[]
    for law,n,N in DESIGNS:
        key=law if law!='Normal' else 'normal'
        for label,e in target(law,n).items():
            a,b,val=oracle(key,n,.9,e)
            rows.append(dict(law=law,n=n,setting=label,e=e,u_min=a,u_max=b,range_capacity=val))
        for m in [5,50]:
            for p in [.5,.9]:
                for e in [0.,1.e-3,10.]: oracle(key,m,p,e)
    save(rows,dest/'range.csv')
if __name__=='__main__': main(Path(sys.argv[1]))
