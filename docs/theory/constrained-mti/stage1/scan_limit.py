"""Explicit limit for the simultaneous content gate and active joint calibration."""
from math import sqrt, exp, pi
from scipy.special import ndtr,ndtri
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import chi
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from scan import required
import pandas as pd

def scan_cdf(x,c):
    assert .5<=c<1
    a,b=sqrt((1-c)*(c-.5)),sqrt((1-c)/2)
    if a==0:return chi.cdf(x/b,3)
    return quad(lambda w:ndtr((x-b*w)/a)*sqrt(2/pi)*w*w*exp(-.5*w*w),
                0,14,epsabs=1e-12,epsrel=1e-10)[0]
def bvn(z,t,r):
    return quad(lambda u:ndtr((t-r*u)/sqrt(1-r*r))*exp(-u*u/2)/sqrt(2*pi),
                -12,z,epsabs=1.e-12)[0]
def calibration(c,rho,alpha=.05):
    kappa=brentq(lambda v:scan_cdf(v,c)-(1-alpha),0,6.)
    z=kappa/sqrt(c*(1-c))
    assert ndtr(z)>1-alpha
    t=brentq(lambda b:bvn(z,b,rho)-(1-alpha),0.,10.)
    return kappa,z,ndtr(z),t,bvn(z,t,rho)

if __name__=='__main__':
    rows=[]
    for c in [.5,.75,.9,.95,.99]:
        for r in [0.,.42741961003315554,.7]:
            a,z,p,t,j=calibration(c,r)
            rows.append([c,r,a,z,p,t,j])
    tab=pd.DataFrame(rows,columns='c rho kappa z limiting_mass_success t limiting_joint'.split())
    tab.to_csv('scan_limit.csv',index=False)
    print(tab.round(6).to_string(index=False))
    print('c=.9, count and normalized count')
    for n in [100,500,1000,2000]:
        k=required(n,'.9')
        print(n,k,(k-.9*n)/sqrt(n))
