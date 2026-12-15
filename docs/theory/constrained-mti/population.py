import numpy as np
from scipy.stats import norm,expon,lognorm,gamma,beta
from scipy.special import ndtr,gammainc,betainc
from scipy.optimize import brentq,minimize_scalar
import csv
laws=[('normal',norm(),lambda y:-norm.pdf(y)),
      ('exponential',expon(),lambda y:1-(1+y)*np.exp(-y) if np.isfinite(y) else 1),
      ('gamma 2',gamma(2),lambda y:2*gammainc(3,y)),
      ('lognormal',lognorm(1),lambda y:np.exp(.5)*ndtr(np.log(y)-1) if y>0 else 0),
      ('beta 1 5',beta(1,5),lambda y:betainc(2,5,y)/6),
      ('beta 2 5',beta(2,5),lambda y:2*betainc(3,5,y)/7)]
with open('population.csv','w') as file:
 w=csv.writer(file)
 w.writerow('law c tilt_SH_SD width_MPI width_.05SD width_SH percent_saved_.05SD percent_saved_SH'.split())
 for name,F,H in laws:
    for c in [.8,.9,.95]:
        def ab(t):return F.ppf(t),F.ppf(min(1,t+c))
        def width(t):
            a,b=ab(t);return b-a
        def D(t):
            a,b=ab(t);return ((H(b)-H(a))/c-F.mean())/F.std()
        def root(d):return brentq(lambda t:D(t)-d,0,1-c,xtol=2e-15)
        sh=min([0,1-c,minimize_scalar(width,bounds=(0,1-c),method='bounded',options={'xatol':1e-15}).x],key=width)
        mpi=width(root(0));short=width(sh)
        limited=width(root(np.sign(D(sh))*.05)) if abs(D(sh))>.05 else short
        assert short<=limited+1e-7 and limited<=mpi+1e-7
        w.writerow([name,c,D(sh),mpi,limited,short,100*(1-limited/mpi),100*(1-short/mpi)])
